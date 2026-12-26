#!/usr/bin/env bash
# Every document is linked from INDEX.md, and every link there has a document.
set -euo pipefail
cd "$(dirname "$0")/.."

linked=$(grep -oE '\]\((concepts|specs|reference)/[^)#]+' INDEX.md | sed 's/^](//' | sort -u || true)
present=$(find concepts specs reference -type f ! -name '.*' | sort)

unindexed=$(comm -13 <(echo "$linked") <(echo "$present"))
missing=$(comm -23 <(echo "$linked") <(echo "$present"))

[ -z "$unindexed" ] || printf 'Not in INDEX.md:\n%s\n' "$unindexed" >&2
[ -z "$missing" ] || printf 'In INDEX.md, but no such file:\n%s\n' "$missing" >&2
[ -z "$unindexed$missing" ] || exit 1
echo "Index OK"
