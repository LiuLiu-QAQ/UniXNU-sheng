"""Restore the installation's original Data seed before running UniXNU release."""

import hashlib
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen


MAX_BYTES = 64 * 1024 * 1024


def main():
    path = Path(os.environ["WORK_DIR"]) / "runtime/data.dbr"
    url = os.getenv("DATA_SEED_URL", "").strip()
    digest = os.getenv("DATA_SEED_SHA256", "").strip().lower()
    if url and os.getenv("GITHUB_ACTIONS"):
        print("::add-mask::" + url, flush=True)
    if (url or digest) and not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise SystemExit("Supply the SHA-256 of the original data.dbr")

    if path.is_file():
        data = path.read_bytes()
    elif url:
        if not url.startswith("https://"):
            raise SystemExit("The seed URL must use HTTPS")
        try:
            with urlopen(url, timeout=120) as source:
                data = source.read(MAX_BYTES + 1)
        except (URLError, OSError, ValueError) as error:
            raise SystemExit(f"Seed download failed ({type(error).__name__})") from None
    elif os.getenv("INIT_DATA") == "true" and not digest:
        return
    else:
        raise SystemExit("Missing data.dbr. Supply DATA_SEED_URL and DATA_SEED_SHA256 for this installation.")

    if not 0 < len(data) <= MAX_BYTES:
        raise SystemExit("Invalid Data seed size")
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit("Data seed SHA-256 mismatch. Check the cache and original installation backup.")
    if path.is_file():
        if path.read_bytes() != data:
            raise SystemExit("Saved Data seed changed during restore")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        staged = Path(directory) / path.name
        staged.write_bytes(data)
        os.link(staged, path)


if __name__ == "__main__":
    main()
