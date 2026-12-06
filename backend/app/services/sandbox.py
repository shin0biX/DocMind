"""Resource bounds for untrusted documents.

Uploads are attacker-controlled files. A 40 KB OOXML file can declare a member
that expands to gigabytes ("zip bomb"), a workbook can advertise a million rows,
and a parser can spin on malformed input forever. These helpers put hard,
configurable ceilings on what one document may cost, and failures carry stable
codes so the UI and tests can distinguish a rejected file from a broken one.

Declared archive sizes are only used as a cheap pre-check: the real check streams
every member and counts the bytes actually produced, so a forged header cannot
sneak a bomb past validation.
"""

from __future__ import annotations

import io
import zipfile
from collections.abc import Sequence
from pathlib import Path

from app.config import settings

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
PPTX_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
ZIP_MIMES = {DOCX_MIME, PPTX_MIME, XLSX_MIME}

_BLOCK = 1024 * 1024


class DocumentRejected(ValueError):
    """A permanent, user-actionable ingestion rejection.

    Never retried: retrying a resource-exhaustion failure only repeats the damage.
    """

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"{message} (code: {code})")


def _mb(value: int) -> str:
    return f"{value / (1024 * 1024):.1f} MB"


def _inspect(zf: zipfile.ZipFile) -> None:
    infos = zf.infolist()
    if len(infos) > settings.max_archive_entries:
        raise DocumentRejected(
            "archive_entries",
            f"Archive contains {len(infos)} entries; the limit is {settings.max_archive_entries}",
        )
    uncompressed_cap = settings.max_archive_uncompressed_mb * 1024 * 1024
    entry_cap = settings.max_archive_entry_mb * 1024 * 1024
    declared = sum(max(info.file_size, 0) for info in infos)
    if declared > uncompressed_cap:
        raise DocumentRejected(
            "archive_uncompressed_size",
            f"Archive declares {_mb(declared)} uncompressed; the limit is {settings.max_archive_uncompressed_mb} MB",
        )
    for info in infos:
        if info.file_size > entry_cap:
            raise DocumentRejected(
                "archive_entry_size",
                f"Archive entry '{info.filename}' is {_mb(info.file_size)}; the limit is {settings.max_archive_entry_mb} MB",
            )
        if info.flag_bits & 0x1:
            raise DocumentRejected(
                "archive_encrypted", f"Archive entry '{info.filename}' is encrypted"
            )

    # Do not trust the declared sizes: stream every member and count what it
    # actually yields, aborting the moment either budget is crossed.
    total = 0
    for info in infos:
        if info.is_dir():
            continue
        produced = 0
        try:
            with zf.open(info) as member:
                while True:
                    block = member.read(_BLOCK)
                    if not block:
                        break
                    produced += len(block)
                    total += len(block)
                    if produced > entry_cap:
                        raise DocumentRejected(
                            "archive_entry_size",
                            f"Archive entry '{info.filename}' expands beyond {settings.max_archive_entry_mb} MB",
                        )
                    if total > uncompressed_cap:
                        raise DocumentRejected(
                            "archive_uncompressed_size",
                            f"Archive expands beyond {settings.max_archive_uncompressed_mb} MB",
                        )
        except DocumentRejected:
            raise
        except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError) as exc:
            raise DocumentRejected(
                "archive_corrupt", f"Archive entry '{info.filename}' could not be read ({type(exc).__name__})"
            ) from exc


def validate_archive_bytes(data: bytes) -> None:
    """Validate a ZIP-based upload before anything is stored or parsed."""
    if not data or data[:2] != b"PK":
        return
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            _inspect(zf)
    except DocumentRejected:
        raise
    except zipfile.BadZipFile as exc:
        raise DocumentRejected("archive_corrupt", "Archive is malformed") from exc


def validate_archive_path(path: str | Path) -> None:
    """Validate a stored ZIP-based document before the parser opens it."""
    try:
        with zipfile.ZipFile(path) as zf:
            _inspect(zf)
    except DocumentRejected:
        raise
    except zipfile.BadZipFile as exc:
        raise DocumentRejected("archive_corrupt", "Archive is malformed") from exc


def check_page_limit(pages: Sequence, limit: int | None = None) -> None:
    """Reject documents whose page count exceeds the configured maximum."""
    cap = limit or settings.max_pages
    if len(pages) > cap:
        raise DocumentRejected(
            "page_limit", f"Document has {len(pages)} pages; the limit is {cap}"
        )


def check_text_size(total_chars: int, limit_mb: int | None = None) -> None:
    """Reject extracted text that is far larger than its upload (bomb via markup)."""
    cap = (limit_mb or settings.max_archive_uncompressed_mb) * 1024 * 1024
    if total_chars > cap:
        raise DocumentRejected(
            "extracted_text_size",
            f"Extracted text is {_mb(total_chars)}; the limit is {settings.max_archive_uncompressed_mb} MB",
        )
