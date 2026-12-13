"""Round-trip the exact image tar, never load it or include it in published evidence."""
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _copy(source, destination):
    if not stat.S_ISREG(source.lstat().st_mode):
        raise ValueError("expected regular archive")
    with source.open("rb") as stream, destination.open("xb") as out:
        os.fchmod(out.fileno(), 0o600)
        shutil.copyfileobj(stream, out, 1024 * 1024)
        out.flush()
        os.fsync(out.fileno())


def _verify(path, digest, size):
    if path.stat().st_size != size or sha(path) != digest:
        raise ValueError("archive round trip mismatch")


def recover(archive, digest, size, private_store=None):
    """By default everything stays in a short-lived owner-only directory.

    A manually supplied, pre-authorized mount is only supported off Actions.
    A verified local copy is not a claim of remote durability or approval.
    """
    if type(size) is not int or size <= 0:
        raise ValueError("empty archive")
    _verify(archive, digest, size)
    with tempfile.TemporaryDirectory(prefix="agcko-restore-") as scratch:
        folder = Path(scratch)
        if private_store is not None:
            if (os.environ.get("GITHUB_ACTIONS") or not private_store.is_absolute()
                    or private_store.resolve(strict=True) != private_store
                    or private_store.is_relative_to(Path(__file__).resolve().parents[1])):
                raise ValueError("private mount required outside checkout and Actions")
            meta = private_store.stat()
            if (not stat.S_ISDIR(meta.st_mode) or meta.st_uid != os.getuid()
                    or stat.S_IMODE(meta.st_mode) != 0o700):
                raise ValueError("private mount requires current owner and 0700")
            folder = private_store
        with tempfile.TemporaryDirectory(dir=folder, prefix=".stage-") as stage:
            saved = Path(stage)/"image.tar"
            _copy(archive, saved)
            _verify(saved, digest, size)
            restored = Path(scratch)/"restored.tar"
            _copy(saved, restored)
            _verify(restored, digest, size)
            if private_store is not None:
                # No overwrite, including on a simultaneous save of the same digest.
                os.link(saved, private_store/(digest+".tar"))
                fd = os.open(private_store, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
    return {"scope": "TEMPORARY" if private_store is None else "PRIVATE_LOCAL_COPY",
            "restored_sha256": digest, "restored_bytes": size, "durability_verified": False}
