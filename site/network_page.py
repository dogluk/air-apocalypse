#!/usr/bin/env python3
"""Render network/network.toml to <out>/network/index.html (stdlib only; used by site/build.sh).

Also the one place the file is checked: load() refuses unknown kinds or focus tags, dangling org ids,
open-work ids that docs/open-work.json does not have, non-https links, and anything that looks like an
email address (contact details belong in the CRM, never in this public repository).
"""
import html, json, re, sys, tomllib
from collections import Counter
from pathlib import Path

import shell

KINDS = {  # kind -> section heading, in page order
    "funder": "Funders", "lab": "Labs and research groups", "org": "Organisations",
    "company": "Companies", "government": "Government", "media": "Media", "person": "People",
}
FOCUS = {
    "measurement", "sensors", "satellites", "emissions", "modelling", "source-apportionment", "health",
    "economics", "policy", "governance", "funding", "data", "journalism",
    "stubble", "coal", "transport", "dust", "waste", "household-fuel", "brick-kilns",
}
SEEN = {"O": "read at source", "S": "seen in a search result", "R": "recalled, unchecked"}
FIELDS = {"id", "kind", "name", "org", "role", "where", "focus", "does", "links", "open_work", "seen", "from"}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def load(root):
    root = Path(root)
    text = (root / "network/network.toml").read_text()
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
    if EMAIL.search(body):
        raise ValueError(f"network.toml holds what looks like an email address: {EMAIL.search(body).group(0)}")
    entries = tomllib.loads(text)["entry"]
    ow = {i["id"] for i in json.loads((root / "docs/open-work.json").read_text())["items"]}
    ids = [e["id"] for e in entries]
    dup = [i for i, n in Counter(ids).items() if n > 1]
    if dup: raise ValueError(f"duplicate ids: {dup}")
    for e in entries:
        where = f"entry {e.get('id')}"
        for f in ("id", "kind", "name", "focus", "does", "seen", "from"):
            if not e.get(f): raise ValueError(f"{where}: missing {f}")
        if set(e) - FIELDS: raise ValueError(f"{where}: unknown fields {set(e) - FIELDS}")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", e["id"]): raise ValueError(f"{where}: bad id")
        if e["kind"] not in KINDS: raise ValueError(f"{where}: kind {e['kind']!r}")
        if set(e["focus"]) - FOCUS: raise ValueError(f"{where}: focus {set(e['focus']) - FOCUS}")
        if e["seen"] not in SEEN: raise ValueError(f"{where}: seen {e['seen']!r}")
        if e.get("org") and e["org"] not in ids: raise ValueError(f"{where}: org {e['org']!r} not in the file")
        for u in e.get("links", {}).values():
            if not u.startswith("https://"): raise ValueError(f"{where}: link not https: {u}")
        bad = set(e.get("open_work", [])) - ow
        if bad: raise ValueError(f"{where}: open-work ids not in docs/open-work.json: {bad}")
    return entries


def render(root, out):
    root, out = Path(root), Path(out)
    entries = load(root)
    by_id = {e["id"]: e for e in entries}
    titles = {i["id"]: i.get("title", "") for i in json.loads((root / "docs/open-work.json").read_text())["items"]}
    esc = lambda t: html.escape(str(t), quote=True)

    def card(e):
        links = e.get("links", {})
        first = next(iter(links.values()), None)
        name = f'<a href="{esc(first)}">{esc(e["name"])}</a>' if first else esc(e["name"])
        meta = []
        if e.get("role"): meta.append(esc(e["role"]))
        elif e.get("org"): meta.append(esc(by_id[e["org"]]["name"]))
        if e.get("where"): meta.append(esc(e["where"]))
        tags = "".join(f'<span class="tag">{esc(f)}</span>' for f in e["focus"])
        more = " · ".join(f'<a href="{esc(u)}">{esc(k.replace("_", " "))}</a>' for k, u in links.items())
        ow = ", ".join(f'<a href="/open-work/#{i.lower()}" title="{esc(titles.get(i, ""))}">{i}</a>'
                       for i in e.get("open_work", []))
        return (f'<li class="nw" id="{e["id"]}" data-kind="{e["kind"]}" data-focus="{" ".join(e["focus"])}">'
                f'<p class="nw-name">{name}'
                f'<span class="seen" title="{esc(SEEN[e["seen"]])}">{e["seen"]}</span></p>'
                + (f'<p class="nw-meta">{" · ".join(meta)}</p>' if meta else "")
                + f'<p>{esc(e["does"])}</p>'
                + (f'<p class="nw-meta">Could help with {ow}</p>' if ow else "")
                + (f'<p class="nw-meta">{more}</p>' if more else "")
                + f'<p class="tags">{tags}</p></li>')

    counts = Counter(e["kind"] for e in entries)
    sections = []
    for k, head in KINDS.items():
        group = sorted((e for e in entries if e["kind"] == k), key=lambda e: e["name"].lower())
        if group:
            sections.append(f'<h2 id="{k}">{head} <small>{len(group)}</small></h2><ul class="nw-list">'
                            + "".join(card(e) for e in group) + "</ul>")
    used = sorted({f for e in entries for f in e["focus"]})
    chips = "".join(f'<button type="button" data-f="{f}">{f}</button>' for f in used)
    legend = " · ".join(f"<strong>{k}</strong> {v}" for k, v in SEEN.items())
    intro = (f'<p class="ow-lede">{len(entries)} labs, organisations, funders and people working on India\'s air; '
             f'{counts["person"]} are people. {legend}. Public facts only: corrections and removals by '
             '<a href="https://github.com/dogluk/air-apocalypse/issues">issue</a>, source in '
             '<a href="https://github.com/dogluk/air-apocalypse/blob/main/network/network.toml">network.toml</a>.</p>')
    script = ("<script>(()=>{const b=[...document.querySelectorAll('.chips button')];let on=null;"
              "b.forEach(x=>x.addEventListener('click',()=>{on=on===x.dataset.f?null:x.dataset.f;"
              "b.forEach(y=>y.setAttribute('aria-pressed',y.dataset.f===on));"
              "document.querySelectorAll('.nw').forEach(li=>{li.hidden=on&&!li.dataset.focus.split(' ').includes(on)});"
              "document.querySelectorAll('.nw-list').forEach(ul=>{const h=ul.previousElementSibling;"
              "const n=ul.querySelectorAll('.nw:not([hidden])').length;h.hidden=n===0;h.querySelector('small').textContent=n})}))})();</script>")
    page = shell.wrap(shell.landing(out), slug="network", title="Network", script=script,
                      description="Labs, organisations, funders and people working on India's air, and what each could help the model with.",
                      body=f'{intro}<div class="chips" aria-label="Filter by focus">{chips}</div>{"".join(sections)}')
    shell.write(out, "network", page)
    return len(entries)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
