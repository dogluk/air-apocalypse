#!/usr/bin/env python3
"""Render docs/open-work.json to <out>/open-work/index.html (stdlib only; used by site/build.sh).

One group per `adds` (what the model gains: new data, firmer numbers, checks, experiments, model), in
the order health/scripts/open_work.py gives them. Inside a group the items keep the list's own order,
by how far each could move the ranking. Each item is a closed <details>: the title is the toggle, and
/open-work/#ow-025 opens that item. The rules and provenance that agents need are in docs/open-work.md
and AGENTS.md, not on this page.
"""
import html
import json
import re
import sys
from pathlib import Path

import shell

GH = "https://github.com/dogluk/air-apocalypse/blob/main/"
SCRIPT = ("<script>(()=>{const go=()=>{const d=document.getElementById(location.hash.slice(1));"
          "if(d&&d.tagName==='DETAILS'){d.open=true;d.scrollIntoView({block:'start'})}};"
          "addEventListener('hashchange',go);go()})();</script>")


def text(t: str) -> str:
    t = html.escape(t, quote=False)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", t)


def item(e: dict, top: int) -> str:
    n = e["priority"].get("count") or 0
    meta = []
    if n: meta.append(f'<span class="ow-moves" title="Moving this input changes the top {top} of the ranking on {n} risk curves">moves top {top} on {n} curves</span>')
    if e["size"] == "one sitting": meta.append("<span>one sitting</span>")
    files = ", ".join(f'<a href="{GH}{html.escape(p)}"><code>{html.escape(p)}</code></a>' for p in e["lands_in"])
    return (f'<details class="ow" id="{e["id"].lower()}"><summary><span class="ow-id">{e["id"]}</span>'
            f'<span class="ow-title">{text(e["title"])}</span><span class="ow-meta">{"".join(meta)}</span></summary>'
            f'<div class="ow-body"><p>{text(e["question"])}</p><dl>'
            f'<dt>Read</dt><dd>{text(e["read_at"])}</dd>'
            f'<dt>Lands in</dt><dd>{files}: {text(e["lands_field"])}</dd>'
            f'<dt>Done when</dt><dd>{text(e["check"])}</dd></dl></div></details>')


def render(root, out) -> int:
    root, out = Path(root), Path(out)
    doc = json.loads((root / "docs/open-work.json").read_text())
    items, groups = doc["items"], doc["adds"]
    top = (doc.get("sensitivity") or {}).get("top", 5)
    place = (doc.get("sensitivity") or {}).get("place")
    by = {k: [e for e in items if e["adds"] == k] for k in groups}
    assert sum(len(v) for v in by.values()) == len(items), "an item's `adds` is not a known group"
    jump = "".join(f'<a href="#{k}">{html.escape(g["label"])} <small>{len(by[k])}</small></a>' for k, g in groups.items() if by[k])
    order = (f"In each group, the ones that could move {html.escape(place)}'s ranking furthest come first."
             if place else "In each group, the weakest evidence comes first.")
    body = [f'<p class="ow-lede">{len(items)} open questions. {order} <a href="{GH}docs/open-work.json">JSON</a></p>'
            f'<nav class="chips" aria-label="Groups">{jump}</nav>']
    for k, g in groups.items():
        if by[k]:
            body.append(f'<h2 id="{k}">{html.escape(g["label"])} <small>{len(by[k])}</small></h2>'
                        f'<p class="ow-what">{html.escape(g["what"])}</p>' + "".join(item(e, top) for e in by[k]))
    page = shell.wrap(shell.landing(out), slug="open-work", title="Open work", script=SCRIPT,
                      description="Open questions in the airhealth model, grouped by what each adds: new data, firmer numbers, checks, experiments.",
                      body="".join(body))
    shell.write(out, "open-work", page)
    return len(items)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
