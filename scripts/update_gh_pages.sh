#!/usr/bin/env bash
# Publish web/ to an orphan gh-pages branch cleanly without modifying main.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WEB_DIR="${REPO_ROOT}/web"
TMP_WT="${REPO_ROOT}/build/gh-pages-wt"

if [[ ! -f "${WEB_DIR}/index.html" ]]; then
  echo "error: ${WEB_DIR}/index.html not found; run 'make all' first." >&2
  exit 1
fi

cd "${REPO_ROOT}"
git worktree prune >/dev/null 2>&1 || true
rm -rf "${TMP_WT}"

if git show-ref --verify --quiet refs/heads/gh-pages; then
  git worktree add "${TMP_WT}" gh-pages >/dev/null
else
  git worktree add --detach "${TMP_WT}" >/dev/null
  git -C "${TMP_WT}" checkout --orphan gh-pages >/dev/null 2>&1
  git -C "${TMP_WT}" rm -rf . >/dev/null 2>&1 || true
fi

find "${TMP_WT}" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -a "${WEB_DIR}/." "${TMP_WT}/"

cd "${TMP_WT}"
git add -A
if git diff --cached --quiet; then
  echo "[OK] gh-pages already up to date."
else
  SRC_SHA="$(git -C "${REPO_ROOT}" rev-parse --short HEAD 2>/dev/null || echo 'initial')"
  git commit -m "Publish interactive slides (${SRC_SHA})" >/dev/null
  echo "[OK] Updated local branch gh-pages (${SRC_SHA})."
fi

cd "${REPO_ROOT}"
git worktree remove --force "${TMP_WT}" >/dev/null
