"""What a save must leave alone: the mode, owner and link of the file."""
import os
import stat

import pypdf
import pytest

import pdfops

posix = pytest.mark.skipif(os.name == "nt", reason="modes, owners and links of Linux")


@pytest.fixture
def path(tmp_path):
    p, blank = str(tmp_path / "pages.pdf"), pypdf.PdfWriter()
    for _ in range(20):
        blank.add_blank_page(200, 200)
    blank.write(p)
    return p


def edit(path, out=None):
    return pdfops.rotate(path, 90, out or path, pages=[1], overwrite=True)


def edits(path):
    return {n for n, page in enumerate(pypdf.PdfReader(path).pages, 1) if page.rotation}


@posix
@pytest.mark.parametrize("mode", [0o664, 0o640])
def test_a_save_keeps_the_mode(path, mode):
    os.chmod(path, mode)
    assert edit(path)["ok"] and stat.S_IMODE(os.stat(path).st_mode) == mode


@posix
def test_a_new_file_gets_the_usual_mode(path):
    usual = path + ".usual"
    open(usual, "w").close()
    new = os.path.join(os.path.dirname(path), "new.pdf")
    assert edit(path, new)["ok"] and os.stat(new).st_mode == os.stat(usual).st_mode


@posix
def test_a_save_keeps_the_owner(path):
    others = [1234] if os.getuid() == 0 else [g for g in os.getgroups() if g != os.stat(path).st_gid]
    if not others:
        pytest.skip("this account has one group only")
    os.chown(path, 1234 if os.getuid() == 0 else -1, others[0])
    was = os.stat(path)
    assert edit(path)["ok"] and (os.stat(path).st_uid, os.stat(path).st_gid) == (was.st_uid, was.st_gid)


def test_a_write_protected_file_is_refused(path):
    os.chmod(path, 0o444)
    r = edit(path)
    assert r["ok"] is False and r["details"]["error_type"] == "permission_denied", r
    assert edits(path) == set() and not os.stat(path).st_mode & 0o222
    os.chmod(path, 0o644)


@posix
def test_a_link_stays_a_link_and_its_file_gets_the_edit(path):
    link = os.path.join(os.path.dirname(path), "link.pdf")
    os.symlink(path, link)
    assert edit(link)["ok"] and os.path.islink(link) and edits(path) == {1}
