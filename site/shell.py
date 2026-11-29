"""The landing page's head, header and footer around another page's body (stdlib only).

Every page that is not the landing (open work, network, team) is written by wrap(), so the nav, the
fonts, the theme switch and the footer exist once, in site/src/layout.html. Styles for these pages
are in site/src/airhealth.css.
"""
import html
import re
from pathlib import Path

SITE = "https://airhealth.dev"
_DROP = (r'<link rel="canonical"[^>]*>|<meta property="og:(url|title|description)"[^>]*>|<meta name="description"[^>]*>'
         r'|<meta property="(twitter:)?title"[^>]*>|<script type="application/ld\+json">.*?</script>')


def wrap(landing: str, *, slug: str, title: str, description: str, body: str, script: str = "") -> str:
    """A whole page at /<slug>/: `body` inside the rendered landing page's shell."""
    head = re.search(r"<head>.*?</head>", landing, re.S).group(0)
    head = re.sub(r"<title>.*?</title>", "", head)
    head = re.sub(_DROP, "", head, flags=re.S)
    url, t, d = f"{SITE}/{slug}/", html.escape(title), html.escape(description, quote=True)
    head = head.replace("<head>", f'<head>\n<title>{t} | airhealth</title>\n<link rel="canonical" href="{url}" />\n'
                        f'<meta name="description" content="{d}" />\n'
                        f'<meta property="og:url" content="{url}" /><meta property="og:title" content="{t} | airhealth" />', 1)
    header = re.search(r'<header class="site-header".*?</header>', landing, re.S).group(0)
    footer = re.search(r'<footer class="site-footer".*?</footer>', landing, re.S).group(0)
    return (f'<!DOCTYPE html>\n<html lang="en">{head}<body>{header}\n<main class="page-content" aria-label="Content">'
            f'<div class="wrapper"><article class="post"><header class="post-header"><h1 class="post-title">{t}</h1></header>'
            f'<div class="post-content">{body}</div></article></div></main>{footer}{script}</body></html>\n')


def write(out: Path, slug: str, page: str) -> None:
    d = Path(out) / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page)


def landing(out: Path) -> str:
    return (Path(out) / "index.html").read_text()   # site/render.py writes it first (site/build.sh)
