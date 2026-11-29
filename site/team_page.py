#!/usr/bin/env python3
"""Render site/src/team.html to <out>/team/index.html (stdlib only; used by site/build.sh).
To add someone, add an <li> to that file."""
import sys
from pathlib import Path

import shell

SRC = Path(__file__).resolve().parent / "src" / "team.html"


def render(out) -> None:
    page = shell.wrap(shell.landing(out), slug="team", title="Team",
                      description="Who builds airhealth, the open model of India's air.", body=SRC.read_text())
    shell.write(out, "team", page)


if __name__ == "__main__":
    render(sys.argv[1])
