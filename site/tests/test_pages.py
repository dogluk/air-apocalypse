"""Open work and team render inside the landing page's shell; the header nav is what it should be.

Run from the repository root:  .venv/bin/python -m pytest site/tests -q
"""
import json
import re
from pathlib import Path

import pytest

import open_work_page
import render
import team_page

ROOT = Path(__file__).resolve().parents[2]
DOC = json.loads((ROOT / "docs/open-work.json").read_text())


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    d = tmp_path_factory.mktemp("dist")
    (d / "index.html").write_text(render.render_page())
    open_work_page.render(ROOT, d)
    team_page.render(d)
    return d


def test_open_work_has_every_item_once_as_a_closed_toggle(out):
    page = (out / "open-work/index.html").read_text()
    ids = re.findall(r'<details class="ow" id="(ow-\d{3})">', page)
    assert sorted(ids) == sorted(i["id"].lower() for i in DOC["items"])
    assert "<details class=\"ow\" open" not in page


def test_open_work_is_grouped_by_what_it_adds_in_list_order(out):
    page = (out / "open-work/index.html").read_text()
    heads = re.findall(r'<h2 id="([a-z]+)">', page)
    assert heads == [k for k in DOC["adds"] if any(i["adds"] == k for i in DOC["items"])]
    for k in heads:
        section = page.split(f'<h2 id="{k}">')[1].split("<h2 ")[0]
        got = re.findall(r'id="(ow-\d{3})"', section)
        assert got == [i["id"].lower() for i in DOC["items"] if i["adds"] == k]   # the list's own order


def test_open_work_page_leaves_the_agent_preamble_to_the_repository(out):
    page = (out / "open-work/index.html").read_text()
    assert DOC["rules"][:40] not in page
    assert "Generated from" not in page and "How this list is ordered" not in page


def test_team_page(out):
    page = (out / "team/index.html").read_text()
    assert "<title>Team | airhealth</title>" in page and 'class="team"' in page


def test_header_nav(out):
    header = re.search(r'<div class="trigger">(.*?)</div>', (out / "index.html").read_text(), re.S).group(1)
    assert re.findall(r">([^<]+)</a>", header) == ["cities", "open work", "network", "code", "team"]
