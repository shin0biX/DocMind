#!/usr/bin/env python3
"""Off-host backup transport for Recto, using any S3-compatible endpoint.

Deliberately dependency-light: boto3 is already a backend dependency, no CLI or
rclone install is required on the host.

Commands
--------
    backup_s3.py upload  <backup-dir> --uri s3://bucket/prefix
    backup_s3.py verify  <backup-dir> --uri s3://bucket/prefix   # download + sha256
    backup_s3.py list                --uri s3://bucket/prefix
    backup_s3.py prune               --uri s3://bucket/prefix --keep 7
    backup_s3.py status              --uri s3://bucket/prefix

Credentials come from the environment only (never argv, never logs):
    BACKUP_S3_ENDPOINT_URL   optional for AWS, required for R2/B2/MinIO/Storj
    BACKUP_S3_ACCESS_KEY / BACKUP_S3_SECRET_KEY
    BACKUP_S3_REGION         default us-east-1
    BACKUP_S3_OBJECT_LOCK    "1" to *require* object lock support (immutability)

`upload` turns on bucket versioning (best effort; reported) and checks object
lock support. A backup that cannot be made immutable on a provider that supports
it is a configuration error worth surfacing, not a silent downgrade.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_FAILED = 1
EXIT_UNAVAILABLE = 3

ARTIFACTS = ("db.dump.enc", "storage.tgz.enc", "manifest.json")


def log(message: str) -> None:
    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"{stamp} {message}", flush=True)


def parse_uri(uri: str) -> tuple[str, str]:
    parsed = urlparse(uri)
    if parsed.scheme != "s3" or not parsed.netloc:
        raise SystemExit("--uri must look like s3://bucket/prefix")
    return parsed.netloc, parsed.path.strip("/")


def client():
    try:
        import boto3
        from botocore.config import Config
    except ImportError:  # pragma: no cover - dependency guard
        log("FAILED: boto3 is not installed (run inside the project venv)")
        raise SystemExit(EXIT_UNAVAILABLE) from None
    access = os.environ.get("BACKUP_S3_ACCESS_KEY")
    secret = os.environ.get("BACKUP_S3_SECRET_KEY")
    if not access or not secret:
        log("FAILED: BACKUP_S3_ACCESS_KEY / BACKUP_S3_SECRET_KEY are not set")
        raise SystemExit(EXIT_UNAVAILABLE)
    return boto3.client(
        "s3",
        endpoint_url=os.environ.get("BACKUP_S3_ENDPOINT_URL") or None,
        aws_access_key_id=access,
        aws_secret_access_key=secret,
        region_name=os.environ.get("BACKUP_S3_REGION", "us-east-1"),
        config=Config(
            retries={"max_attempts": 5, "mode": "standard"},
            connect_timeout=10,
            read_timeout=120,
            signature_version="s3v4",
            s3={"addressing_style": "path"},
        ),
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def manifest_artifacts(backup_dir: Path) -> dict[str, str]:
    manifest = json.loads((backup_dir / "manifest.json").read_text())
    return {item["name"]: item["sha256"] for item in manifest["artifacts"]}


def _unreachable(exc: Exception) -> bool:
    """True when the failure is transport-level, not a feature the bucket lacks."""
    if isinstance(exc, (ConnectionError, TimeoutError)):
        return True
    try:
        from botocore.exceptions import (
            ConnectionClosedError,
            ConnectTimeoutError,
            EndpointConnectionError,
            ReadTimeoutError,
        )
    except ImportError:  # pragma: no cover
        return False
    return isinstance(
        exc,
        (
            ConnectionClosedError,
            ConnectTimeoutError,
            EndpointConnectionError,
            ReadTimeoutError,
        ),
    )


def ensure_protection(bucket: str, require_lock: bool) -> dict[str, object]:
    """Report (and request, where possible) versioning and object lock."""
    s3 = client()
    state: dict[str, object] = {"versioning": None, "object_lock": None}
    try:
        versioning = s3.get_bucket_versioning(Bucket=bucket).get("Status")
        state["versioning"] = versioning
        if versioning != "Enabled":
            s3.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={"Status": "Enabled"})
            state["versioning"] = "Enabled (requested)"
            log("bucket versioning enabled")
    except Exception as exc:  # provider may not implement it
        if _unreachable(exc):
            log(f"FAILED: cannot reach the off-host endpoint ({type(exc).__name__})")
            raise SystemExit(EXIT_UNAVAILABLE) from None
        state["versioning"] = f"unavailable: {type(exc).__name__}"
        log(f"WARNING: bucket versioning unavailable ({type(exc).__name__})")
    try:
        s3.get_object_lock_configuration(Bucket=bucket)
        state["object_lock"] = "enabled"
    except Exception as exc:
        state["object_lock"] = f"unavailable: {type(exc).__name__}"
        if require_lock:
            log("FAILED: BACKUP_S3_OBJECT_LOCK=1 but the bucket has no object lock")
            raise SystemExit(EXIT_FAILED) from None
        log("note: bucket has no object lock (immutability not enforced)")
    return state


def upload(backup_dir: Path, uri: str, keep: int) -> int:
    bucket, prefix = parse_uri(uri)
    stamp = backup_dir.name
    remote_prefix = f"{prefix}/{stamp}".lstrip("/") if prefix else stamp
    s3 = client()
    protection = ensure_protection(bucket, os.environ.get("BACKUP_S3_OBJECT_LOCK") == "1")
    expected = manifest_artifacts(backup_dir)
    names = [*expected, "manifest.json"]
    for name in names:
        path = backup_dir / name
        if not path.is_file():
            log(f"FAILED: {name} missing from {backup_dir}")
            return EXIT_FAILED
        s3.upload_file(
            str(path),
            bucket,
            f"{remote_prefix}/{name}",
            ExtraArgs={"ChecksumAlgorithm": "SHA256"},
        )
        log(f"uploaded {name} ({path.stat().st_size} bytes)")
    # Read back sizes; a successful upload call is not proof of a usable object.
    listed = s3.list_objects_v2(Bucket=bucket, Prefix=f"{remote_prefix}/")
    sizes = {item["Key"].rsplit("/", 1)[-1]: item["Size"] for item in listed.get("Contents", [])}
    for name in names:
        local = (backup_dir / name).stat().st_size
        if sizes.get(name) != local:
            log(f"FAILED: remote size mismatch for {name} ({sizes.get(name)} != {local})")
            return EXIT_FAILED
    marker = {
        "stamp": stamp,
        "uploaded_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "uri": f"s3://{bucket}/{remote_prefix}",
        "protection": protection,
        "artifacts": expected,
    }
    body = json.dumps(marker, indent=2).encode()
    s3.put_object(Bucket=bucket, Key=f"{prefix}/latest.json".lstrip("/"), Body=body)
    s3.put_object(
        Bucket=bucket,
        Key=f"{remote_prefix}/offsite.json".lstrip("/"),
        Body=body,
        ContentType="application/json",
    )
    log(f"off-host copy verified: s3://{bucket}/{remote_prefix}")
    if keep >= 0:
        prune(bucket, prefix, keep, quiet=True)
    print("OFFSITE_URI=" + f"s3://{bucket}/{remote_prefix}")
    print("OFFSITE_PROTECTION=" + json.dumps(protection))
    return EXIT_OK


def verify(backup_dir: Path, uri: str) -> int:
    """Download every artifact and compare sha256 with the local manifest."""
    bucket, prefix = parse_uri(uri)
    stamp = backup_dir.name
    remote_prefix = f"{prefix}/{stamp}".lstrip("/") if prefix else stamp
    s3 = client()
    expected = manifest_artifacts(backup_dir)
    for name, want in expected.items():
        tmp = backup_dir / f".verify-{name}"
        try:
            s3.download_file(bucket, f"{remote_prefix}/{name}", str(tmp))
        except Exception as exc:
            log(f"FAILED: could not download {name} ({type(exc).__name__})")
            return EXIT_UNAVAILABLE
        got = sha256_file(tmp)
        tmp.unlink(missing_ok=True)
        if got != want:
            log(f"FAILED: checksum mismatch for {name} (remote {got[:12]} != {want[:12]})")
            return EXIT_FAILED
        log(f"verified {name} sha256={got[:16]}")
    return EXIT_OK


def download(stamp: str, uri: str, dest: Path) -> int:
    """Pull one remote backup into a local directory (for restore on another host)."""
    bucket, prefix = parse_uri(uri)
    remote_prefix = f"{prefix}/{stamp}".lstrip("/") if prefix else stamp
    s3 = client()
    dest.mkdir(parents=True, exist_ok=True)
    listing = s3.list_objects_v2(Bucket=bucket, Prefix=f"{remote_prefix}/")
    contents = listing.get("Contents", [])
    if not contents:
        log(f"FAILED: no objects under s3://{bucket}/{remote_prefix}")
        return EXIT_UNAVAILABLE
    for item in contents:
        name = item["Key"].rsplit("/", 1)[-1]
        s3.download_file(bucket, item["Key"], str(dest / name))
    log(f"downloaded {len(contents)} object(s) into {dest}")
    return EXIT_OK


def prune(bucket: str, prefix: str, keep: int, *, quiet: bool = False) -> int:
    s3 = client()
    pages = s3.get_paginator("list_objects_v2").paginate(
        Bucket=bucket, Prefix=f"{prefix}/recto-", Delimiter="/"
    )
    stamps: list[str] = []
    for page in pages:
        for common in page.get("CommonPrefixes", []):
            stamps.append(common["Prefix"].rstrip("/").rsplit("/", 1)[-1])
    stamps.sort(reverse=True)
    removed = 0
    for stamp in stamps[keep:]:
        listing = s3.list_objects_v2(Bucket=bucket, Prefix=f"{prefix}/{stamp}/")
        keys = [{"Key": item["Key"]} for item in listing.get("Contents", [])]
        if keys:
            s3.delete_objects(Bucket=bucket, Delete={"Objects": keys})
            removed += 1
            if not quiet:
                log(f"pruned {stamp} ({len(keys)} object(s))")
    if not quiet:
        log(f"{len(stamps)} backup(s) present, {removed} pruned, keep={keep}")
    return removed


def status(uri: str) -> int:
    bucket, prefix = parse_uri(uri)
    s3 = client()
    try:
        head = s3.head_bucket(Bucket=bucket)
    except Exception as exc:
        log(f"FAILED: bucket unavailable ({type(exc).__name__})")
        return EXIT_UNAVAILABLE
    try:
        marker = json.loads(
            s3.get_object(Bucket=bucket, Key=f"{prefix}/latest.json".lstrip("/"))["Body"].read()
        )
    except Exception as exc:
        log(f"FAILED: latest.json unreadable ({type(exc).__name__})")
        return EXIT_FAILED
    log(f"bucket ok: {head['ResponseMetadata']['HTTPHeaders'].get('x-amz-bucket-region', '?')}")
    print(json.dumps(marker, indent=2))
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=["upload", "verify", "download", "list", "prune", "status"]
    )
    parser.add_argument(
        "path", nargs="?", help="local backup directory (upload/verify) or stamp (download)"
    )
    parser.add_argument("--uri", required=True)
    parser.add_argument("--keep", type=int, default=7)
    args = parser.parse_args(argv)
    if args.command == "download":
        if not args.path:
            parser.error("stamp is required for download")
        return download(
            args.path, args.uri, Path(os.environ.get("BACKUP_PULL_DIR", f"backups/{args.path}"))
        )
    if args.command in {"upload", "verify"}:
        if not args.path:
            parser.error("path is required for upload/verify")
        backup_dir = Path(args.path).resolve()
        if not (backup_dir / "manifest.json").is_file():
            log(f"FAILED: {backup_dir} has no manifest.json")
            return EXIT_FAILED
        if args.command == "upload":
            return upload(backup_dir, args.uri, args.keep)
        return verify(backup_dir, args.uri)
    bucket, prefix = parse_uri(args.uri)
    if args.command == "prune":
        return 0 if prune(bucket, prefix, args.keep) >= 0 else EXIT_FAILED
    if args.command == "list":
        s3 = client()
        for stamp in sorted(
            {
                item["Key"].rstrip("/").rsplit("/", 1)[-1]
                for item in s3.list_objects_v2(Bucket=bucket, Prefix=f"{prefix}/recto-").get(
                    "Contents", []
                )
                if "/recto-" in item["Key"]
            }
        ):
            print(stamp)
        return EXIT_OK
    return status(args.uri)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except SystemExit:
        raise
    except Exception as exc:  # transport or provider failure: no traceback dump
        if _unreachable(exc):
            log(f"FAILED: off-host storage unavailable ({type(exc).__name__})")
            sys.exit(EXIT_UNAVAILABLE)
        log(f"FAILED: off-host operation failed ({type(exc).__name__}: {exc})")
        sys.exit(EXIT_FAILED)
