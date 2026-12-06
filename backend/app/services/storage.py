from __future__ import annotations

import asyncio
import os
from pathlib import Path

from app.config import settings


class Storage:
    async def put(self, key: str, data: bytes) -> str:
        raise NotImplementedError

    async def get(self, key: str) -> bytes:
        raise NotImplementedError

    async def delete(self, key: str) -> None:
        raise NotImplementedError

    async def list(self, prefix: str = "") -> list[str]:
        """Every stored key, for reconciliation. Read-only."""
        raise NotImplementedError

    async def age_seconds(self, key: str) -> float | None:
        """Age of an object, or None when it does not exist."""
        raise NotImplementedError

    async def check(self) -> None:
        raise NotImplementedError


class LocalStorage(Storage):
    def __init__(self, root: str):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self.root / key

    async def put(self, key: str, data: bytes) -> str:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)
        return key

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread(self._path(key).read_bytes)

    async def delete(self, key: str) -> None:
        try:
            await asyncio.to_thread(self._path(key).unlink)
        except FileNotFoundError:
            pass

    async def list(self, prefix: str = "") -> list[str]:
        def _list() -> list[str]:
            base = self.root / prefix if prefix else self.root
            if not base.exists():
                return []
            return sorted(
                path.relative_to(self.root).as_posix()
                for path in base.rglob("*")
                if path.is_file()
            )

        return await asyncio.to_thread(_list)

    async def age_seconds(self, key: str) -> float | None:
        import time

        def _age() -> float | None:
            try:
                return max(0.0, time.time() - self._path(key).stat().st_mtime)
            except FileNotFoundError:
                return None

        return await asyncio.to_thread(_age)

    async def check(self) -> None:
        def _probe() -> None:
            self.root.mkdir(parents=True, exist_ok=True)
            if not os.access(self.root, os.R_OK | os.W_OK):
                raise PermissionError(f"Storage directory not writable: {self.root}")

        await asyncio.to_thread(_probe)


class S3Storage(Storage):
    """S3-compatible object storage (AWS S3, MinIO, R2 via the S3 API)."""

    def __init__(
        self,
        *,
        bucket: str,
        endpoint_url: str | None = None,
        access_key: str | None = None,
        secret_key: str | None = None,
        region: str = "us-east-1",
    ) -> None:
        import boto3

        self.bucket = bucket
        self._client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
        )

    async def _ensure_bucket(self) -> None:
        def ensure() -> None:
            try:
                self._client.head_bucket(Bucket=self.bucket)
            except Exception:
                self._client.create_bucket(Bucket=self.bucket)

        await asyncio.to_thread(ensure)

    async def put(self, key: str, data: bytes) -> str:
        await self._ensure_bucket()
        await asyncio.to_thread(
            self._client.put_object, Bucket=self.bucket, Key=key, Body=data
        )
        return key

    async def get(self, key: str) -> bytes:
        def read() -> bytes:
            response = self._client.get_object(Bucket=self.bucket, Key=key)
            return response["Body"].read()

        return await asyncio.to_thread(read)

    async def delete(self, key: str) -> None:
        await asyncio.to_thread(
            self._client.delete_object, Bucket=self.bucket, Key=key
        )

    async def list(self, prefix: str = "") -> list[str]:
        def _list() -> list[str]:
            keys: list[str] = []
            paginator = self._client.get_paginator("list_objects_v2")
            for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
                keys.extend(item["Key"] for item in page.get("Contents", []))
            return keys

        return await asyncio.to_thread(_list)

    async def age_seconds(self, key: str) -> float | None:
        from datetime import UTC, datetime

        def _age() -> float | None:
            try:
                head = self._client.head_object(Bucket=self.bucket, Key=key)
            except Exception:
                return None
            modified = head.get("LastModified")
            if modified is None:
                return None
            return max(0.0, (datetime.now(UTC) - modified).total_seconds())

        return await asyncio.to_thread(_age)

    async def check(self) -> None:
        await asyncio.to_thread(self._client.list_buckets)


def get_storage() -> Storage:
    if settings.storage_backend == "s3":
        if not settings.s3_bucket:
            raise RuntimeError("S3_BUCKET is required when STORAGE_BACKEND=s3")
        return S3Storage(
            bucket=settings.s3_bucket,
            endpoint_url=settings.s3_endpoint_url,
            access_key=settings.s3_access_key,
            secret_key=settings.s3_secret_key,
            region=settings.s3_region,
        )
    return LocalStorage(settings.storage_local_path)
