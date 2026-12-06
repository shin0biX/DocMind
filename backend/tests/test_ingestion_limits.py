"""Ingestion resource bounds: archive bombs, grid bombs, parser timeouts, cleanup."""

from __future__ import annotations

import io
import uuid
import zipfile
from pathlib import Path

import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from app import worker
from app.config import settings
from app.db import get_db
from app.main import app
from app.models import Chunk, DocPage, Document
from app.security import decode_token
from app.services import ingest, sandbox
from app.services.sandbox import DocumentRejected
from app.services.storage import get_storage
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

BACKEND_DIR = Path(__file__).resolve().parents[1]


def _ensure_db_ready() -> None:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    try:
        command.upgrade(cfg, "head")
    except Exception as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"Postgres unavailable for API integration tests: {exc}")


@pytest.fixture(scope="module", autouse=True)
def _migrated_db():
    _ensure_db_ready()
    yield


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(settings.database_url, poolclass=NullPool)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def _override_db():
        async with maker() as session:
            yield session

    app.dependency_overrides[get_db] = _override_db
    try:
        async with maker() as session:
            yield session
    finally:
        app.dependency_overrides.pop(get_db, None)
        await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


def _zip(entries: dict[str, bytes], *, compresslevel: int = 9) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=compresslevel) as zf:
        for name, payload in entries.items():
            zf.writestr(name, payload)
    return buffer.getvalue()


def _docx_like(**extra: bytes) -> bytes:
    entries = {"[Content_Types].xml": b"<Types/>", "word/document.xml": b"<w:document/>"}
    entries.update(extra)
    return _zip(entries)


def _xlsx(path: Path, sheets: int = 1, rows: int = 3) -> Path:
    from openpyxl import Workbook

    wb = Workbook()
    first = wb.active
    for index in range(sheets):
        sheet = first if index == 0 else wb.create_sheet()
        for row in range(1, rows + 1):
            sheet.cell(row=row, column=1, value=f"r{row}")
    wb.save(path)
    return path


# --- archive validation -------------------------------------------------------


def test_docx_under_limits_is_accepted():
    data = _docx_like()
    assert ingest.validate_upload(data, "ok.docx") == sandbox.DOCX_MIME


def test_entry_count_limit(monkeypatch):
    monkeypatch.setattr(settings, "max_archive_entries", 5)
    data = _docx_like(**{f"word/part{i}.xml": b"<x/>" for i in range(10)})
    with pytest.raises(DocumentRejected) as excinfo:
        ingest.validate_upload(data, "many.docx")
    assert excinfo.value.code == "archive_entries"


def test_declared_uncompressed_size_limit(monkeypatch):
    monkeypatch.setattr(settings, "max_archive_uncompressed_mb", 1)
    data = _docx_like(**{"word/media/big.bin": b"0" * (2 * 1024 * 1024)})
    with pytest.raises(DocumentRejected) as excinfo:
        ingest.validate_upload(data, "big.docx")
    assert excinfo.value.code == "archive_uncompressed_size"


def test_single_entry_limit(monkeypatch):
    monkeypatch.setattr(settings, "max_archive_entry_mb", 1)
    monkeypatch.setattr(settings, "max_archive_uncompressed_mb", 50)
    data = _docx_like(**{"word/media/big.bin": b"0" * (2 * 1024 * 1024)})
    with pytest.raises(DocumentRejected) as excinfo:
        ingest.validate_upload(data, "bigentry.docx")
    assert excinfo.value.code == "archive_entry_size"


def test_actual_expansion_is_measured_when_declared_sizes_lie(monkeypatch):
    """A forged central directory must not get a bomb past validation."""
    monkeypatch.setattr(settings, "max_archive_uncompressed_mb", 1)
    data = _docx_like(**{"word/media/bomb.bin": b"0" * (2 * 1024 * 1024)})

    original_infolist = zipfile.ZipFile.infolist

    def lying_infolist(self):
        infos = original_infolist(self)
        for info in infos:
            info.file_size = 10
            info.compress_size = 10
        return infos

    monkeypatch.setattr(zipfile.ZipFile, "infolist", lying_infolist)
    with pytest.raises(DocumentRejected) as excinfo:
        ingest.validate_upload(data, "liar.docx")
    # Forged sizes fail the integrity check (archive_corrupt) or the streamed
    # budget (size codes); either way the bomb never reaches a parser.
    assert excinfo.value.code in {
        "archive_uncompressed_size",
        "archive_entry_size",
        "archive_corrupt",
    }


def test_malformed_archive_is_rejected_before_parsing():
    with pytest.raises(ValueError):
        ingest.validate_upload(b"PK\x03\x04not really a zip", "broken.docx")


def test_nested_archive_is_never_expanded(monkeypatch):
    """A nested archive is counted as bytes, not recursively unpacked.

    Our parsers (python-docx/pptx/openpyxl) never open embedded archives, so the
    safe behaviour is to leave them compressed. This test pins that: a nested
    bomb of 2 MB stays a few KB inside the streamed budget and is not expanded.
    """
    monkeypatch.setattr(settings, "max_archive_uncompressed_mb", 1)
    inner = _zip({"nested.bin": b"0" * (2 * 1024 * 1024)})
    outer = _docx_like(**{"word/embeddings/inner.zip": inner})
    assert len(inner) < 1024 * 1024
    sandbox.validate_archive_bytes(outer)  # does not raise


def test_nested_archive_inside_the_budget_is_accepted():
    inner = _zip({"nested.txt": b"hello"})
    outer = _docx_like(**{"word/embeddings/inner.zip": inner})
    assert ingest.validate_upload(outer, "nested-small.docx") == sandbox.DOCX_MIME


@pytest.mark.asyncio
async def test_upload_endpoint_returns_stable_code_for_archive_bomb(
    client: AsyncClient, monkeypatch
):
    monkeypatch.setattr(settings, "max_archive_entries", 5)
    data = _docx_like(**{f"word/part{i}.xml": b"<x/>" for i in range(10)})
    guest = await client.post("/api/v1/auth/guest")
    token = guest.json()["access_token"]
    res = await client.post(
        "/api/v1/documents",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "files": (
                "bomb.docx",
                data,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert res.status_code == 413
    body = res.json()["error"]
    assert body["code"] == "archive_entries"
    assert "limit is" in body["message"]


# --- spreadsheet bounds -------------------------------------------------------


def test_xlsx_sheet_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "max_xlsx_sheets", 1)
    path = _xlsx(tmp_path / "two.xlsx", sheets=2)
    from app.services.parsers import parse_xlsx

    with pytest.raises(DocumentRejected) as excinfo:
        parse_xlsx(str(path))
    assert excinfo.value.code == "xlsx_sheets"


def test_xlsx_row_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "max_xlsx_rows_per_sheet", 2)
    path = _xlsx(tmp_path / "rows.xlsx", rows=5)
    from app.services.parsers import parse_xlsx

    with pytest.raises(DocumentRejected) as excinfo:
        parse_xlsx(str(path))
    assert excinfo.value.code == "xlsx_rows"


def test_xlsx_cell_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "max_xlsx_cells", 4)
    path = _xlsx(tmp_path / "cells.xlsx", rows=10)
    from app.services.parsers import parse_xlsx

    with pytest.raises(DocumentRejected) as excinfo:
        parse_xlsx(str(path))
    assert excinfo.value.code == "xlsx_cells"


def test_normal_xlsx_still_parses(tmp_path):
    path = _xlsx(tmp_path / "ok.xlsx", sheets=2, rows=3)
    from app.services.parsers import parse_xlsx

    pages = parse_xlsx(str(path))
    assert pages and "r1" in pages[0].text


# --- parser isolation ---------------------------------------------------------


def test_page_limit_after_parse(monkeypatch):
    with pytest.raises(DocumentRejected) as excinfo:
        sandbox.check_page_limit([object()] * 5, limit=2)
    assert excinfo.value.code == "page_limit"


@pytest.mark.asyncio
async def test_parse_timeout_kills_the_child_process(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "parse_timeout_seconds", 0.001)
    source = tmp_path / "note.txt"
    source.write_text("hello world")
    with pytest.raises(DocumentRejected) as excinfo:
        await ingest.parse_bounded(str(source), "text/plain")
    assert excinfo.value.code == "parse_timeout"


@pytest.mark.asyncio
async def test_parse_bounded_returns_pages_for_a_normal_text_file(tmp_path):
    source = tmp_path / "note.txt"
    source.write_text("First paragraph about invoices.\n\nSecond paragraph about due dates.")
    pages = await ingest.parse_bounded(str(source), "text/plain")
    assert pages and "invoices" in pages[0].text


@pytest.mark.asyncio
async def test_parse_bounded_rejects_a_document_over_the_page_cap(tmp_path):
    source = tmp_path / "long.txt"
    source.write_text("\n\n".join(f"paragraph {i} " + "x" * 2400 for i in range(12)))
    with pytest.raises(DocumentRejected) as excinfo:
        await ingest.parse_bounded(str(source), "text/plain", max_pages=2)
    assert excinfo.value.code == "page_limit"


# --- worker cleanup -----------------------------------------------------------


@pytest.mark.asyncio
async def test_worker_marks_bomb_failed_and_leaves_no_pages_or_chunks(
    client: AsyncClient, db_session: AsyncSession, monkeypatch
):
    monkeypatch.setattr(settings, "max_archive_entries", 5)
    monkeypatch.setattr(settings, "embedding_provider", "fake")
    guest = await client.post("/api/v1/auth/guest")
    user_id = decode_token(guest.json()["access_token"])["sub"]

    doc_id = str(uuid.uuid4())
    key = f"{user_id}/{uuid.uuid4()}.docx"
    data = _docx_like(**{f"word/part{i}.xml": b"<x/>" for i in range(10)})
    await get_storage().put(key, data)
    db_session.add(Document(
        id=doc_id, user_id=user_id, name="bomb.docx", mime_type=sandbox.DOCX_MIME,
        size_bytes=len(data), file_hash=uuid.uuid4().hex, storage_key=key,
        status="uploaded", is_demo=False,
    ))
    await db_session.commit()

    async def _no_publish(*args, **kwargs):
        return None

    monkeypatch.setattr(worker, "_publish", _no_publish)
    monkeypatch.setattr(worker, "SessionLocal", async_sessionmaker(
        db_session.bind, class_=AsyncSession, expire_on_commit=False
    ))
    try:
        await worker.process_document(None, doc_id)
        db_session.expire_all()
        doc = await db_session.get(Document, doc_id)
        assert doc is not None
        assert doc.status == "failed"
        assert "archive_entries" in (doc.error or "")
        pages = (await db_session.execute(select(DocPage).where(DocPage.document_id == doc_id))).scalars().all()
        chunks = (await db_session.execute(select(Chunk).where(Chunk.document_id == doc_id))).scalars().all()
        assert pages == [] and chunks == []
        assert await get_storage().get(key) == data
    finally:
        await db_session.execute(text("DELETE FROM documents WHERE user_id = :u"), {"u": user_id})
        await db_session.execute(text("DELETE FROM users WHERE id = :u"), {"u": user_id})
        await db_session.commit()
