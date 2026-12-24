# SPDX-License-Identifier: Apache-2.0
"""A save that keeps what the file was. The same module in xlsxops, docxops and pdfops."""
import contextlib
import errno
import os
import shutil
import uuid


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
