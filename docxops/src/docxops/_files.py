# SPDX-License-Identifier: Apache-2.0
"""One writer per file, and a save that keeps what the file was. The same module in xlsxops, docxops and pdfops."""
import contextlib
import errno
import os
import shutil
import time
import uuid

try:
    import fcntl
except ImportError:
    import msvcrt

WAIT = 30  # seconds a writer waits for the one before it


@contextlib.contextmanager
def locked(path):
    """Hold path from before it is read until after it is saved. The system frees the lock of a killed writer."""
    folder, name = os.path.split(os.path.realpath(path))
    if not os.access(folder, os.W_OK):  # nothing can be saved here either; the save says why
        yield
        return
    lock = os.path.join(folder, f".{name}.lock")
    fd = _take(lock)
    try:
        yield
    finally:
        if os.name == "nt":  # an open file cannot be removed there
            os.close(fd)
        with contextlib.suppress(OSError):
            os.unlink(lock)
        if os.name != "nt":
            os.close(fd)


def _take(lock):
    end = time.monotonic() + WAIT
    while True:
        fd = None
        try:
            fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o666)
            if os.name == "nt":
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                return fd
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if os.path.samestat(os.fstat(fd), os.stat(lock)):  # not the one the last writer has just removed
                return fd
        except (BlockingIOError, PermissionError, FileNotFoundError):
            pass
        except BaseException:
            if fd is not None:
                os.close(fd)
            raise
        if fd is not None:
            os.close(fd)
        if time.monotonic() > end:
            raise BlockingIOError(errno.EAGAIN, f"another writer holds the file, waited {WAIT} s", lock)
        time.sleep(0.02)


@contextlib.contextmanager
def replacing(path):
    """A temporary file that becomes path when all went well, with the mode, owner and link path had."""
    path = os.path.realpath(path)
    tmp = os.path.join(os.path.dirname(path), f".{__package__}-{uuid.uuid4().hex}{os.path.splitext(path)[1]}")
    old = os.stat(path) if os.path.exists(path) else None
    if old and not (old.st_mode & 0o222 and os.access(path, os.W_OK)):
        raise PermissionError(errno.EACCES, "the file is write-protected", path)
    try:
        with open(tmp, "xb") as new:
            made = os.fstat(new.fileno())
        if old:
            if (old.st_uid, old.st_gid) != (made.st_uid, made.st_gid):
                try:
                    os.chown(tmp, old.st_uid, old.st_gid)
                except PermissionError as e:
                    raise PermissionError(e.errno, "this account cannot keep the owner of the file", path) from None
            shutil.copystat(path, tmp)
        yield tmp
        os.replace(tmp, path)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(tmp)
