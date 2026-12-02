"""Weekly check of the watchlist in related_projects.md (needs the gh CLI, logged in).

    python documentation/watch_related.py [days=7]

1. Per watchlist repo: commit count, releases, and how many commit titles match KEYWORDS.
2. Discovery: GitHub repo search for code-CAD / 3D-printing + AI repos pushed in the
   window and not yet mentioned anywhere in related_projects.md; AEC, 2D-drafting and
   proprietary-CAD repos are dropped, the rest ranked by domain-term hits, then stars.
Both results are written between the watch:start / watch:end markers in the doc.
"""

import json
import re
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

DOC = Path(__file__).with_name("related_projects.md")
# Our open problems / wanted features; extend as TODO.md changes.
KEYWORDS = re.compile(
    r"fea\b|stress|wall.?thickness|thread|fillet|overhang|orientation|print.in.place|"
    r"3mf|step|defeatur|repair|rollback|snapshot|undo|validat|verif|tolerance|clearance|"
    r"token|clarif|multi.?color|slicer|printab",
    re.I,
)
# Discovery: (query, min stars). Kernel / print + an AI word is rare enough to take 0-star
# repos (most new projects are); generic "cad" and bare kernel / printing words need stars.
KERNELS = ("cadquery", "build123d", "openscad", "opencascade")
AI = ("ai", "llm", "agent", "mcp", "skill", "claude")
SEARCHES = (
    [(f"{k} {w}", 0) for k in KERNELS for w in AI]
    + [(f'"3d print" {w}', 0) for w in AI]
    + [(f"cad {w}", 3) for w in AI]
    + [(k, 3) for k in KERNELS]
    + [(q, 3) for q in ("printability", "fdm", "infill")]
    + [(q, 0) for q in ('"text-to-cad"', '"code-cad"', '"text to cad"', '"feature recognition"')]
)
# A hit must be about solid code-CAD or printing (the search also matches "caddy")...
DOMAIN = re.compile(
    r"cadquery|build123d|openscad|opencascade|\bocct?\b|b-?rep|\bstep\b|\bstl\b|\b3mf\b|"
    r"3d.?print|printab|slicer|\bfdm\b|parametric|mechanical|\bcad\b|text.to.cad|code.cad",
    re.I,
)
# ...and not about buildings, 2D drafting or a proprietary CAD bridge (rated None before),
# unless it names a kernel we use (a build123d agent whose output "drops into SolidWorks").
EXCLUDE = re.compile(
    r"\bbim\b|\bifc\b|revit|architectural|floor.?plans?\b|\baec\b|\bdwg\b|autocad|"
    r"sketchup|solidworks|fusion.?360|rhino",
    re.I,
)
KERNEL = re.compile(r"cadquery|build123d|openscad|opencascade|\bocct?\b|b-?rep|text.to.cad", re.I)
MAX_CANDIDATES = 40
MARK = re.compile(r"(<!-- watch:start -->).*?(<!-- watch:end -->)", re.S)


def gh(path, paginate=True):
    cmd = ["gh", "api", path] + (["--paginate"] if paginate else [])
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        print(f"  gh error: {out.stderr.strip()}")
        return []
    # --paginate concatenates JSON arrays: ][ -> ,
    return json.loads(re.sub(r"\]\s*\[", ",", out.stdout) or "[]")


def watchlist(text):
    section = text.split("## Watchlist", 1)[1].split("\n## ", 1)[0]
    section = section.split("\n### ", 1)[0]  # skip generated blocks
    return re.findall(r"github\.com/([\w.-]+/[\w.-]+)", section)


def cell(s):
    return (s or "").replace("|", "/").replace("\n", " ")[:120]


sys.stdout.reconfigure(errors="replace")  # type: ignore[union-attr]
days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
text = DOC.read_text(encoding="utf-8")
now = datetime.now(UTC)
since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

watch = ["", "| Repository | Commits | Keyword hits | Releases |", "|---|---|---|---|"]
for repo in dict.fromkeys(watchlist(text)):
    commits = gh(f"repos/{repo}/commits?since={since}&per_page=100")
    releases = [r for r in gh(f"repos/{repo}/releases?per_page=10") if r["published_at"] >= since]
    hits = sum(bool(KEYWORDS.search(c["commit"]["message"].split("\n")[0])) for c in commits)
    rel = ", ".join(f"[{r['tag_name']}]({r['html_url']})" for r in releases) or "-"
    watch.append(f"| [{repo}](https://github.com/{repo}) | {len(commits)} | {hits} | {rel} |")

known = {m.lower() for m in re.findall(r"github\.com/([\w.-]+/[\w.-]+)", MARK.sub("", text))}
found = {}
for q, stars in SEARCHES:
    time.sleep(2.1)  # search API allows 30 requests / minute
    query = quote(f"{q} in:name,description,topics pushed:>={since[:10]} stars:>={stars}")
    res = gh(f"search/repositories?q={query}&sort=updated&per_page=100", paginate=False)
    for r in res["items"] if isinstance(res, dict) else []:
        blob = f"{r['full_name']} {r['description']} {' '.join(r['topics'])}"
        terms = {re.sub(r"\W", "", m.lower()) for m in DOMAIN.findall(blob)}  # b-rep = brep
        if r["full_name"].lower() in known or r["fork"] or not terms:
            continue
        if EXCLUDE.search(blob) and not KERNEL.search(blob):
            continue
        found[r["full_name"]] = (r, terms)
cands = sorted(found.values(), key=lambda x: (-len(x[1]), -x[0]["stargazers_count"]))
disc = ["", "| Repository | Stars | Pushed | Matched | Description |", "|---|---|---|---|---|"]
for r, terms in cands[:MAX_CANDIDATES]:
    disc.append(
        f"| [{r['full_name']}]({r['html_url']}) | {r['stargazers_count']} "
        f"| {r['pushed_at'][:10]} | {', '.join(sorted(terms))} | {cell(r['description'])} |"
    )

block = "\n".join(
    [
        r"\1",
        f"### Weekly check ({now:%Y-%m-%d}, last {days} days)",
        *watch,
        "",
        f"### New candidate repositories ({now:%Y-%m-%d}, not yet listed in this file)",
        *disc,
        r"\2",
    ]
)
new = MARK.sub(lambda m: block.replace(r"\1", m[1]).replace(r"\2", m[2]), text, count=1)
if new == text and not MARK.search(text):
    sys.exit("watch:start / watch:end markers missing in related_projects.md")
DOC.write_text(new, encoding="utf-8")
print("\n".join(watch + disc))
