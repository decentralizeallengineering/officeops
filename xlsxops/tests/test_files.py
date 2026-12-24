# SPDX-License-Identifier: Apache-2.0
"""What a save must leave alone: the mode, owner and link of the file."""
import os
import stat

import openpyxl
import pytest

import xlsxops

posix = pytest.mark.skipif(os.name == "nt", reason="modes, owners and links of Linux")


@pytest.fixture
def path(tmp_path):
    p = str(tmp_path / "book.xlsx")
    openpyxl.Workbook().save(p)
    return p


def edit(path, out=None):
    return xlsxops.write_cells(path, cells={"A1": 1}, out_path=out)


def edits(path):
    return {row[0] for row in openpyxl.load_workbook(path).active.values if row and row[0]}


@posix
@pytest.mark.parametrize("mode", [0o664, 0o640])
def test_a_save_keeps_the_mode(path, mode):
    os.chmod(path, mode)
    assert edit(path)["ok"] and stat.S_IMODE(os.stat(path).st_mode) == mode


@posix
def test_a_new_file_gets_the_usual_mode(path):
    usual = path + ".usual"
    open(usual, "w").close()
    new = os.path.join(os.path.dirname(path), "new.xlsx")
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
    link = os.path.join(os.path.dirname(path), "link.xlsx")
    os.symlink(path, link)
    assert edit(link)["ok"] and os.path.islink(link) and edits(path) == {1}
