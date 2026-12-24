"""What a save must leave alone: the edits of others, and the mode, owner and link of the file."""
import os
import stat
import subprocess
import sys

import pypdf
import pytest

import pdfops
from pdfops import _files

posix = pytest.mark.skipif(os.name == "nt", reason="modes, owners and links of Linux")
WRITER = """import sys, pdfops
n = sys.argv[2]
print("ready", flush=True)
sys.stdin.readline()
r = pdfops.rotate(sys.argv[1], 90, sys.argv[1], pages=[int(n)], overwrite=True)
sys.exit(0 if r["ok"] else str(r))"""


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


def test_twenty_writers_at_once_all_get_their_edit_in(path):
    crowd = [subprocess.Popen([sys.executable, "-c", WRITER, path, str(n)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}) for n in range(1, 21)]
    for one in crowd:
        one.stdout.readline()
    for one in crowd:
        one.stdin.write(b"go\n")
        one.stdin.flush()
    for one in crowd:
        one.communicate()
    assert [one.returncode for one in crowd] == [0] * 20
    assert edits(path) == set(range(1, 21))
    assert os.listdir(os.path.dirname(path)) == [os.path.basename(path)]


def test_a_writer_that_waits_too_long_says_so_and_changes_nothing(path, monkeypatch):
    monkeypatch.setattr(_files, "WAIT", 0.1)
    with _files.locked(path):
        r = edit(path)
    assert r["ok"] is False and r["details"]["error_type"] == "file_locked", r
    assert edits(path) == set()
    assert edit(path)["ok"] and edits(path) == {1}


def test_the_lock_file_of_a_killed_writer_stops_nobody(path):
    folder, name = os.path.split(path)
    open(os.path.join(folder, f".{name}.lock"), "w").close()
    assert edit(path)["ok"] and os.listdir(folder) == [name]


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
