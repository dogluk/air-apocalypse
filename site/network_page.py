#!/usr/bin/env python3
"""Render network/network.toml to <out>/network/index.html (stdlib only; used by site/build.sh).

Also the one place the file is checked: load() refuses unknown kinds or focus tags, dangling org ids,
open-work ids that docs/open-work.json does not have, non-https links, and anything that looks like an
email address (contact details belong in the CRM, never in this public repository).
Reuses the rendered landing page's head, header and footer (build.sh renders that first).
"""
import html, json, re, sys, tomllib
from collections import Counter
from pathlib import Path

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
    intro = (f"<p>The labs, organisations, funders and people working on India's air that this project reads, "
             f"builds on, or wants to learn from: {len(entries)} entries, {counts['person']} of them people. "
             "Each says what they do that matters here and which <a href=\"/open-work/\">open-work</a> items they "
             "could help close. Letters after a name say how well the entry is checked: <strong>O</strong> read "
             "at source, <strong>S</strong> seen in a search result, <strong>R</strong> recalled and unchecked.</p>"
             "<p>Public facts only. The list is kept in <a href=\"https://github.com/dogluk/air-apocalypse/blob/main/"
             "network/network.toml\">network/network.toml</a>; corrections, additions and requests to be left off "
             "are welcome as an issue or pull request.</p>")
    script = ("<script>(()=>{const b=[...document.querySelectorAll('.chips button')];let on=null;"
              "b.forEach(x=>x.addEventListener('click',()=>{on=on===x.dataset.f?null:x.dataset.f;"
              "b.forEach(y=>y.setAttribute('aria-pressed',y.dataset.f===on));"
              "document.querySelectorAll('.nw').forEach(li=>{li.hidden=on&&!li.dataset.focus.split(' ').includes(on)});"
              "document.querySelectorAll('.nw-list').forEach(ul=>{const h=ul.previousElementSibling;"
              "const n=ul.querySelectorAll('.nw:not([hidden])').length;h.hidden=n===0;h.querySelector('small').textContent=n})}))})();</script>")
    style = ("<style>.nw-list{list-style:none;padding:0}.nw{margin:0 0 1.4rem}.nw p{margin:.15rem 0}"
             ".nw-name{font-weight:600}.nw-meta{font-size:.9em;opacity:.8;overflow-wrap:anywhere}"
             ".seen{font-size:.7em;margin-left:.5em;opacity:.6;border:1px solid currentColor;border-radius:3px;padding:0 .3em}"
             ".tag{font-size:.75em;opacity:.7;margin-right:.6em}.tags{margin-top:.2rem}"
             ".chips{display:flex;flex-wrap:wrap;gap:.35rem;margin:1rem 0 1.5rem}"
             ".chips button{font:inherit;font-size:.8em;padding:.15rem .55rem;border:1px solid currentColor;"
             "border-radius:999px;background:none;color:inherit;cursor:pointer;opacity:.75}"
             ".chips button[aria-pressed=true]{opacity:1;font-weight:600}.post h2 small{font-size:.6em;opacity:.6}</style>")

    landing = (out / "index.html").read_text()
    head = re.search(r"<head>.*?</head>", landing, re.S).group(0)
    head = re.sub(r"<title>.*?</title>", "", head)
    head = re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:(url|title|description)"[^>]*>|<meta name="description"[^>]*>'
                  r'|<meta property="(twitter:)?title"[^>]*>|<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
    head = head.replace("<head>", '<head>\n<title>Network | airhealth</title>\n<link rel="canonical" href="https://airhealth.dev/network/" />\n'
        '<meta name="description" content="Labs, organisations, funders and people working on India\'s air, and what each could help the model with." />\n'
        '<meta property="og:url" content="https://airhealth.dev/network/" /><meta property="og:title" content="Network | airhealth" />\n'
        + style, 1)
    header = re.search(r'<header class="site-header".*?</header>', landing, re.S).group(0)
    footer = re.search(r'<footer class="site-footer".*?</footer>', landing, re.S).group(0)
    page = (f'<!DOCTYPE html>\n<html lang="en">{head}<body>{header}\n<main class="page-content" aria-label="Content"><div class="wrapper">'
            f'<article class="post"><header class="post-header"><h1 class="post-title">Network</h1></header>'
            f'<div class="post-content">{intro}<div class="chips" aria-label="Filter by focus">{chips}</div>'
            f'{"".join(sections)}</div></article></div></main>{footer}{script}</body></html>\n')
    d = out / "network"; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page)
    return len(entries)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
