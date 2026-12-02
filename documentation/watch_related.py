"""Weekly check of the watchlist in related_projects.md (needs the gh CLI, logged in).

    python documentation/watch_related.py [days=7]

Per watchlist repo: new releases, plus commits / merged PRs whose title matches KEYWORDS.
"""

import json
import re
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

DOC = Path(__file__).with_name("related_projects.md")
# Our open problems / wanted features; extend as TODO.md changes.
KEYWORDS = re.compile(
    r"fea\b|stress|wall.?thickness|thread|fillet|overhang|orientation|print.in.place|"
    r"3mf|step|defeatur|repair|rollback|snapshot|undo|validat|verif|tolerance|clearance|"
    r"token|clarif|multi.?color|slicer|printab",
    re.I,
)


def gh(path):
    out = subprocess.run(
        ["gh", "api", path, "--paginate"], capture_output=True, text=True, encoding="utf-8"
    )
    if out.returncode:
        print(f"  gh error: {out.stderr.strip()}")
        return []
    # --paginate concatenates JSON arrays: ][ -> ,
    return json.loads(re.sub(r"\]\s*\[", ",", out.stdout) or "[]")


def watchlist():
    text = DOC.read_text(encoding="utf-8")
    section = text.split("## Watchlist", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"github\.com/([\w.-]+/[\w.-]+)", section)


sys.stdout.reconfigure(errors="replace")  # type: ignore[union-attr]
days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
since = (datetime.now(UTC) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
for repo in dict.fromkeys(watchlist()):
    commits = gh(f"repos/{repo}/commits?since={since}&per_page=100")
    releases = [r for r in gh(f"repos/{repo}/releases?per_page=10") if r["published_at"] >= since]
    print(f"\n== {repo}: {len(commits)} commits in {days}d, {len(releases)} releases")
    for r in releases:
        print(f"  RELEASE {r['tag_name']}: {r['html_url']}")
    hits = [c for c in commits if KEYWORDS.search(c["commit"]["message"].split("\n")[0])]
    for c in hits[:25]:
        print(f"  {c['sha'][:7]} {c['commit']['message'].splitlines()[0][:100]}")
    if len(hits) > 25:
        print(f"  ... {len(hits) - 25} more matches")
