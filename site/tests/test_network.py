"""network/network.toml is valid, holds no contact details, and renders to /network/.

Run from the repository root:  .venv/bin/python -m pytest site/tests -q
"""
import shutil
from pathlib import Path

import pytest

import network_page
import render

ROOT = Path(__file__).resolve().parents[2]


def test_file_is_valid():
    entries = network_page.load(ROOT)
    assert len(entries) > 50
    assert {e["kind"] for e in entries} >= {"person", "funder", "lab"}


def _copy(tmp_path, toml):
    (tmp_path / "network").mkdir()
    (tmp_path / "docs").mkdir()
    shutil.copy(ROOT / "docs/open-work.json", tmp_path / "docs/open-work.json")
    (tmp_path / "network/network.toml").write_text(toml)
    return tmp_path


GOOD = '''[[entry]]
id = "a"
kind = "person"
name = "A"
focus = ["data"]
does = "x"
seen = "S"
from = "here"
'''


def test_refuses_email(tmp_path):
    with pytest.raises(ValueError, match="email"):
        network_page.load(_copy(tmp_path, GOOD.replace('does = "x"', 'does = "write to a.b@example.org"')))


def test_email_in_comment_allowed(tmp_path):
    assert network_page.load(_copy(tmp_path, "# contact hi@example.org\n" + GOOD))


@pytest.mark.parametrize("change,msg", [
    (('kind = "person"', 'kind = "friend"'), "kind"),
    (('focus = ["data"]', 'focus = ["vibes"]'), "focus"),
    (('seen = "S"', 'seen = "X"'), "seen"),
    (('name = "A"', 'name = "A"\norg = "nobody"'), "org"),
    (('name = "A"', 'name = "A"\nopen_work = ["OW-999"]'), "open-work"),
    (('name = "A"', 'name = "A"\nlinks = { site = "http://a.org" }'), "https"),
    (('name = "A"', 'name = "A"\nphone = "1"'), "unknown fields"),
])
def test_refuses_bad_entry(tmp_path, change, msg):
    with pytest.raises(ValueError, match=msg):
        network_page.load(_copy(tmp_path, GOOD.replace(*change)))


def test_renders(tmp_path):
    (tmp_path / "index.html").write_text(render.render_page())
    n = network_page.render(ROOT, tmp_path)
    page = (tmp_path / "network/index.html").read_text()
    assert page.count('class="nw"') == n
    assert 'href="/open-work/#ow-' in page
    assert "<title>Network | airhealth</title>" in page
