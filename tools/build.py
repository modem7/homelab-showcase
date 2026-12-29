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

# What the live site says when a box is chosen. Keep it to what docs/ already makes public.
ABOUT = {
    "Visitors": "Anyone on the internet, arriving at a public address.",
    "Cloudflare": "Hosts the public DNS and also acts as a proxy.",
    "Traefik": "The front door for the web apps. Containers describe their own routes with labels.",
    "CrowdSec": "Works with Traefik to turn away traffic it has flagged.",
    "guest A1": "A Docker host, and one of the two Pi-hole resolvers.",
    "guest A2": "A Docker host.",
    "guest A3": "A Docker host.",
    "guest A4": "A Docker host.",
    "guest B1": "The largest Docker host. Traefik, CrowdSec and Authentik live here, so it comes "
                "back early in a rebuild.",
    "guest B2": "The second Pi-hole resolver, on the other node, so DNS survives losing one.",
    "guest C1": "The server outside the home. Uptime Kuma runs on it.",
    "server A": "One of the two Proxmox cluster nodes at home. A QDevice on the backup server "
                "gives the third vote.",
    "server B": "The other Proxmox node. It also runs Unraid, which serves the network storage. "
                "A QDevice on the backup server gives the third vote.",
    "server C": "Outside the home, so monitoring keeps running when the home is offline.",
    "Other guests": "Virtual machines and Linux containers not counted as container hosts.",
    "Backups \u00b7 3 places": "Whole guests, application files, database dumps and the network "
                               "controller's own backup.",
    "Services": "The web apps, published through the front door.",
    "Backups": "Made at more than one level, so one lost file does not mean restoring a machine.",
}

QUORUM = "Proxmox cluster \u00b7 QDevice on backup server"

# A frame round the two cluster nodes. It hangs off server B and reaches back over server A.
CLUSTER = ('[data-node="o-box:server2"]::after{content:"";position:absolute;top:-19px;bottom:-9px;'
           'right:-7px;width:calc(200% + 70px);border:2px dashed #c9c9c9;'
           'border-radius:20px;pointer-events:none}'
           '[data-node="o-box:server2"]::before{content:"' + QUORUM + '";position:absolute;z-index:2;'
           'top:-29px;right:calc(100% + 28px);transform:translateX(50%);white-space:nowrap;pointer-events:none;'
           'padding:0 10px;background:#2d2d2d;color:#ededed;font-size:13px;font-weight:700}')

# Shows one tab without its controls, and reports the lines and dots the page drew.
# The width is fixed because headless Chrome lays out --dump-dom narrower than --screenshot.
CAPTURE = """<style>body{width:1600px}nav,#side,.s-hint,.showcase,#capture{display:none!important}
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


def describe(page: str) -> str:
    """Give every box something to say, so that no click on the site comes up empty."""
    data = re.search(r'(<script[^>]*id="data"[^>]*>)(.*?)(</script>)', page, re.S)
    views = json.loads(data.group(2))
    for key in views["order"]:
        for box in views[key]["boxes"].values():
            if box["details"]:
                continue
            if box["label"] not in ABOUT:
                sys.exit(f"No text for the box {box['label']!r}. Add it to ABOUT. Nothing written.")
            box["details"] = [["About", ABOUT[box["label"]]]]
    text = json.dumps(views).replace("</", "<\\/")
    return page[: data.start(2)] + text + page[data.end(2) :]


def numbers(page: str) -> dict:
    """The counts the README picture and the site's opening line use."""
    found = {}
    for key, words in (("containers", "containers"), ("apps", "apps reachable from outside"),
                       ("places", "backup places")):
        found[key] = re.search(rf"<b>(\d+)</b> {words}", page)
    servers = re.findall(r'<section class="e-server[ "].*?<h2>(.*?)</h2>(.*?)</section>', page, re.S)
    if not all(found.values()) or len(servers) != 3:
        sys.exit("The page's counts are not where they were. Nothing written.")
    out = {key: int(match.group(1)) for key, match in found.items()}
    out["servers"] = []
    for name, body in servers:
        guests = re.search(r"(\d+) guests?</p>", body)
        out["servers"].append((name, guests and int(guests.group(1)),
                               sum(map(int, re.findall(r">(\d+) containers?<", body)))))
    if not (out["servers"][0][1] and out["servers"][1][1]):
        sys.exit("A home server has no guest count. Nothing written.")
    # ABOUT says which guest is the big one, and guest names follow the order they are drawn in.
    sizes = {g: int(c) for g, c in re.findall(r">(guest \w+)</b> <small[^>]*>(\d+) containers?<", page)}
    if not sizes or max(sizes, key=sizes.get) != "guest B1":
        sys.exit("guest B1 is no longer the largest host. Check ABOUT. Nothing written.")
    return out


def hero(n: dict) -> str:
    """The README picture: few words and big type, because GitHub shrinks it."""
    def box(x, y, w, h, colour, title, *lines):
        mid = x + w / 2
        text = "".join(f'<text x="{mid}" y="{y + 66 + 26 * i}" class="s">{html.escape(t)}</text>'
                       for i, t in enumerate(lines))
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#3a3d43"/>'
                f'<rect x="{x + 6}" y="{y}" width="{w - 12}" height="5" fill="{colour}"/>'
                f'<text x="{mid}" y="{y + 38}" class="t">{html.escape(title)}</text>{text}')

    def line(path, colour, seconds, dashed=False):
        dash = ' stroke-dasharray="7 6"' if dashed else ""
        return (f'<path d="{path}" fill="none" stroke="#a6a6a6" stroke-width="2"{dash}/>'
                f'<circle r="6" fill="{colour}"><animateMotion dur="{seconds}s" '
                f'repeatCount="indefinite" path="{path}"/></circle>')

    (a, a_guests, a_count), (b, b_guests, b_count), (c, _, c_count) = n["servers"]
    lines = (
        line("M400 90 V130", "#5b8fd6", 2) + line("M400 210 V250", "#5b8fd6", 2)
        + line("M300 350 V385 H140 V420", "#9a7bd0", 3) + line("M400 350 V420", "#2a9d8f", 2)
        + line("M660 420 V50 H550", "#e06c75", 4, dashed=True)
        + line("M140 550 V640 H400 V680", "#b26b9c", 4) + line("M400 550 V680", "#b26b9c", 3)
        + line("M660 550 V640 H400 V680", "#b26b9c", 5)
    )
    boxes = (
        box(250, 10, 300, 80, "#5b8fd6", "Visitors", f"{n['apps']} apps reachable")
        + box(250, 130, 300, 80, "#5b8fd6", "Cloudflare", "DNS and proxy")
        + box(220, 250, 360, 100, "#5b8fd6", "Front door", "Traefik · CrowdSec",
              "Authentik sign-in")
        + box(20, 420, 240, 130, "#9a7bd0", a, f"{a_guests} guests", f"{a_count} containers")
        + box(280, 420, 240, 130, "#2a9d8f", b, f"{b_guests} guests", f"{b_count} containers")
        + box(540, 420, 240, 130, "#8894ad", c, "outside the home", f"{c_count} containers")
        + box(250, 680, 300, 80, "#b26b9c", "Backups", f"in {n['places']} places")
    )
    cluster = (
        '<rect x="10" y="404" width="520" height="218" rx="16" fill="none" stroke="#ededed" '
        'stroke-width="2" stroke-dasharray="7 6"/>'
        '<text x="270" y="580" class="s">2-node cluster</text>'
        '<text x="270" y="606" class="s">+ QDevice on PBS</text>'
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 770" width="800" height="770">\n'
        "<style>text{font-family:system-ui,'Segoe UI',sans-serif;text-anchor:middle}"
        ".t{font-size:28px;font-weight:700;fill:#ededed}.s{font-size:21px;fill:#c4c4c4}"
        "@media (prefers-reduced-motion: reduce){circle{display:none}}</style>\n"
        '<rect width="800" height="770" rx="14" fill="#2d2d2d"/>\n'
        f'{lines}\n{boxes}\n{cluster}\n<text x="660" y="36" class="s">watches</text>\n</svg>\n'
    )


def front(n: dict) -> str:
    """The front page above the diagrams: tools/front.html with this run's counts in it."""
    servers = [[name, count] for name, _, count in n["servers"]]
    values = {
        "CONTAINERS": n["containers"],
        "GUESTS": sum(guests or 0 for _, guests, _ in n["servers"]),
        "WALL_LABEL": html.escape("Containers gathering into " + ", ".join(
            f"{name} with {count}" for name, count in servers)),
        "SERVERS": json.dumps(servers).replace("</", "<\\/"),
        "REPO": REPO,
    }
    page = (ROOT / "tools/front.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: str(values[m[1]]), page)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    page = Path(sys.argv[1]).read_text(encoding="utf-8")
    check_counts_only(page)
    n = numbers(page)
    # The server panels are not buttons in the source page; make them answer a click too.
    page, servers = re.subn(r'<section class="e-server" data-node="(o-box:server\d)">',
                            r'<section class="e-server box" data-id="\1" data-node="\1" tabindex="0">', page)
    if servers != 3:
        sys.exit("Expected three server panels. Nothing written.")
    page = describe(page).replace("<title>Homelab</title>", "<title>modem7's homelab</title>", 1)

    meta = (f'<meta property="og:title" content="modem7&#39;s homelab">\n'
            f'<meta property="og:description" content="How it fits together, with moving parts.">\n'
            f'<meta property="og:image" content="{SITE}social.png">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            # Narrow screens scroll the Overview sideways; squeezed, its columns overlap.
            f'<style>.t-sheet{{min-width:1100px}}{CLUSTER}</style>\n</head>')
    intro = front(n)
    # Open on the Overview, the tab that moves, where there is room for it.
    start = ('<script>if (innerWidth >= 1100) document.querySelector(\'button[data-view="overview"]\')'
             '.click();'
             'document.addEventListener("keydown", (e) => {'
             'if ((e.key === "Enter" || e.key === " ") && e.target.matches(".box:not(button)")) '
             '{ e.preventDefault(); e.target.click(); } });</script>\n</body>')
    site = page.replace("</head>", meta, 1).replace("</body>", start, 1)
    site, placed = re.subn(r"<body[^>]*>\n?", lambda m: m.group(0) + intro, site, count=1)
    if not placed:
        sys.exit("The page has no body tag. Nothing written.")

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

    (ROOT / "docs/img/hero.svg").write_text(hero(n), encoding="utf-8", newline="\n")
    (ROOT / "site/index.html").write_text(site, encoding="utf-8", newline="\n")
    print(f"Wrote site/index.html, site/social.png and docs/img/ "
          f"({len(drawn['dots'])} moving dots).")


if __name__ == "__main__":
    main()
