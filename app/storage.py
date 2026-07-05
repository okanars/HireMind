from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import UploadFile

from app.core.config import Settings


async def save_upload_to_temp(upload: UploadFile, settings: Settings) -> Path:
    suffix = Path(upload.filename or "resume").suffix.lower()
    temp_dir = settings.temp_path
    temp_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir=temp_dir) as handle:
        size = 0
        while True:
            chunk = await upload.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > settings.max_upload_mb * 1024 * 1024:
                handle.close()
                Path(handle.name).unlink(missing_ok=True)
                raise ValueError(f"File exceeds {settings.max_upload_mb} MB limit.")
            handle.write(chunk)
        return Path(handle.name)


def cleanup_temp_file(path: Path) -> None:
    path.unlink(missing_ok=True)

