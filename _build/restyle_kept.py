"""Give the hand-patched pages listed in .keep the same look as the built pages.

Usage:  python _build/restyle_kept.py <site_folder>   (after build.py and the .keep restore)
Takes the stylesheet, header, footer and bottom bar from a freshly built page (root-canal.html)
and puts them into each kept page. The page's own content and tools are not touched.
Safe to run again."""
import re, sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
src = (OUT / "root-canal.html").read_text(encoding="utf-8")
css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
header = re.search(r'<header class="top".*?</header>', src, re.S).group(0)
footer = re.search(r"<footer>.*?</footer>", src, re.S).group(0)
bar = re.search(r'<div class="bar">.*?</div>', src, re.S).group(0)
fonts = re.search(r'<link rel="preconnect" href="https://fonts.googleapis.com">.*?display=swap">', src, re.S).group(0)
# old rules in the kept pages that the new sheet does not reset
RESET = (".hero{min-height:0;display:block}.hero:before,.hero.plain:before{content:none;display:none}"
         "h2{text-transform:none}.hero h1,.hero.sm h1{color:var(--ink)}.hero .crumb a{color:var(--muted)}"
         "body{font-family:var(--f-body)}")
BLOCK = f"<style>/*kept-restyle*/{css}{RESET}</style>"

# pages kept by hand (.keep) and pages no build step writes
EXTRA = ["implant-options.html"]
for name in [n for n in (OUT / ".keep").read_text().split() if n != "index.html"] + EXTRA:
    f = OUT / name
    if not f.exists():
        continue
    s = f.read_text(encoding="utf-8")
    s = re.sub(r"<style>/\*kept-restyle\*/.*?</style>", "", s, flags=re.S)
    s = re.sub(r'<link rel="preconnect" href="https://fonts.googleapis.com">.*?display=swap">\n?', "", s, flags=re.S)
    s = s.replace("</head>", fonts + "\n" + BLOCK + "\n</head>", 1)
    s = re.sub(r'<header class="top".*?</header>', lambda m: header, s, count=1, flags=re.S)
    s = re.sub(r"<footer>.*?</footer>", lambda m: footer, s, count=1, flags=re.S)
    s = re.sub(r'<div class="bar">.*?</div>', lambda m: bar, s, count=1, flags=re.S)
    s = re.sub(r'<svg class="wm".*?</svg>\s*', "", s, flags=re.S)
    s = re.sub(r'<p class="kick" style="color:#d9c8b8">[^<]*</p>\s*', "", s)
    s = s.replace('<p class="kick">More</p>', "")
    s = s.replace(">Book an appointment</a>", ">Book on WhatsApp</a>")
    # no "invisible" claims (clinic marketing rule)
    for a, b in [("Nearly invisible, removable trays", "Clear, removable trays"), ("Clear removable trays, almost invisible.", "Clear removable trays."),
                 ("<td>Almost invisible</td>", "<td>Clear plastic, shows less</td>")]:
        s = s.replace(a, b)
    f.write_text(s, encoding="utf-8")
    print("restyled", name)
