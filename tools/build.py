#!/usr/bin/env python3
"""Rebuild the site and the pictures from homelab-inventory's counts-only page.

    python tools/build.py path/to/share-counts.html

Needs Edge or Chrome (set BROWSER to its path if it is not found). Standard library only.
"""

import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/modem7/homelab-showcase"
SITE = "https://modem7.github.io/homelab-showcase/"
WIDTH = 1600

# Shows one tab without its controls, and reports the lines and dots the page drew.
# The width is fixed because headless Chrome lays out --dump-dom narrower than --screenshot.
CAPTURE = """<style>body{width:1600px}nav,#side,.s-hint,footer,#capture{display:none!important}
.e-dot{display:none}body.summary{height:%dpx;display:flex;flex-direction:column;
justify-content:center}</style><script>
document.querySelector('button[data-view="%s"]').click();
setTimeout(() => {
  const svg = document.querySelector('[data-pane="overview"] svg.e-lines');
  if (!svg) return;
  const at = svg.getBoundingClientRect();
  const dots = [...svg.querySelectorAll(".e-dot")].map((dot) => {
    const move = dot.firstElementChild;
    return [dot.getAttribute("fill"), move.getAttribute("dur"), move.getAttribute("begin"),
            move.getAttribute("path")];
  });
  const pre = document.createElement("pre");
  pre.id = "capture";
  pre.textContent = JSON.stringify({x: at.left + scrollX, y: at.top + scrollY,
    height: Math.ceil(document.querySelector("main").getBoundingClientRect().bottom), dots});
  document.body.append(pre);
}, 500);
</script>"""


def browser() -> str:
    found = [os.environ.get("BROWSER"), shutil.which("chromium"), shutil.which("google-chrome"),
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
    for path in found:
        if path and Path(path).is_file():
            return path
    sys.exit("No Chrome or Edge found. Set BROWSER to its path.")


def run(page: Path, profile: str, height: int, *flags: str) -> str:
    return subprocess.run(
        [browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
         f"--user-data-dir={profile}", f"--window-size={WIDTH},{height}",
         "--virtual-time-budget=3000", *flags, page.as_uri()],
        check=True, capture_output=True, text=True, encoding="utf-8", timeout=120,
    ).stdout


def check_counts_only(page: str) -> None:
    """Refuse the detailed share.html, which names machines and apps."""
    data = re.search(r'<script[^>]*id="data"[^>]*>(.*?)</script>', page, re.S)
    if not data:
        sys.exit("Not a homelab-inventory page.")
    views = json.loads(data.group(1))
    boxes = [box for key in views["order"] for box in views[key]["boxes"].values()]
    if views["order"] != ["summary", "overview"] or any(box["apps"] for box in boxes):
        sys.exit("This is not the counts-only copy (share-counts.html). Nothing written.")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    page = Path(sys.argv[1]).read_text(encoding="utf-8")
    check_counts_only(page)

    meta = (f'<meta property="og:title" content="My homelab">\n'
            f'<meta property="og:description" content="How it fits together, with moving parts.">\n'
            f'<meta property="og:image" content="{SITE}social.png">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            # Narrow screens scroll the Overview sideways; squeezed, its columns overlap.
            f'<style>.t-sheet{{min-width:1100px}}</style>\n</head>')
    link = (f'<footer class="showcase" style="padding:0 32px 28px"><a href="{REPO}" '
            f'style="color:#EDEDED">How it is built, and how I would rebuild it</a></footer>\n'
            # Open on the Overview, the tab that moves, where there is room for it.
            f'<script>if (innerWidth >= 1100) document.querySelector(\'button[data-view="overview"]\').click()'
            f'</script>\n</body>')
    site = page.replace("</head>", meta, 1).replace("</body>", link, 1)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        profile = str(Path(temp, "profile"))

        def capture(tab: str, height: int, shot: Path | None) -> str:
            copy = Path(temp, "page.html")
            copy.write_text(site.replace("</body>", CAPTURE % (height, tab) + "</body>"), encoding="utf-8")
            flags = [f"--screenshot={shot}"] if shot else ["--dump-dom"]
            return run(copy, profile, height, *flags)

        dom = capture("overview", 1200, None)
        found = re.search(r'<pre id="capture">(.*?)</pre>', dom, re.S)
        if not found:
            sys.exit("The page did not draw its Overview lines.")
        drawn = json.loads(html.unescape(found.group(1)))
        height = drawn["height"]
        if not drawn["dots"]:
            sys.exit("No moving dots. Is reduced motion turned on? Nothing written.")

        still = Path(temp, "overview.png")
        capture("overview", height, still)
        social = ROOT / "site/social.png"
        social.parent.mkdir(exist_ok=True)
        capture("summary", WIDTH // 2, social)
        capture("summary", 500, ROOT / "docs/img/summary.png")

        dots = "".join(
            f'<circle r="3.4" fill="{html.escape(fill)}"><animateMotion dur="{dur}" begin="{begin}" '
            f'repeatCount="indefinite" path="{html.escape(path)}"/></circle>'
            for fill, dur, begin, path in drawn["dots"]
        )
        picture = base64.b64encode(still.read_bytes()).decode()
        (ROOT / "docs/img/overview.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
            f'width="{WIDTH}" height="{height}">\n'
            f'<image width="{WIDTH}" height="{height}" href="data:image/png;base64,{picture}"/>\n'
            '<style>@media (prefers-reduced-motion: reduce){circle{display:none}}</style>\n'
            f'<g transform="translate({drawn["x"]} {drawn["y"]})">{dots}</g>\n</svg>\n',
            encoding="utf-8", newline="\n",
        )

    (ROOT / "site/index.html").write_text(site, encoding="utf-8", newline="\n")
    print(f"Wrote site/index.html, site/social.png and docs/img/ "
          f"({len(drawn['dots'])} moving dots).")


if __name__ == "__main__":
    main()
