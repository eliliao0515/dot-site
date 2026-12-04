#!/bin/sh
# Publish website/ to GitHub Pages (repo eliliao0515/dot-site, branch main).
# Usage: sh website/tools/deploy.sh "commit message"
set -e
WEB="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$WEB/tools/build_data.py"
python3 "$WEB/tools/stamp_sw.py"
TMP="$(mktemp -d)"
gh repo clone eliliao0515/dot-site "$TMP" -- -q 2>/dev/null || git init -q -b main "$TMP"
rsync -a --delete --exclude .git "$WEB/" "$TMP/"
cd "$TMP"
git add -A
git commit -q -m "${1:-Update site}" || echo "nothing to commit"
git remote get-url origin >/dev/null 2>&1 || git remote add origin https://github.com/eliliao0515/dot-site.git
git push -q origin main
echo "pushed: https://eliliao0515.github.io/dot-site/"
