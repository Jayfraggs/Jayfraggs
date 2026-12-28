#!/usr/bin/env bash
set -euo pipefail

# Publish files from a build directory to the `output` branch without force-pushing.
# Usage: scripts/publish_output.sh <source_dir> [commit_message]

SRC_DIR="${1:-build}"
COMMIT_MSG="${2:-chore(output): update generated assets}"
BRANCH="output"

if [ ! -d "$SRC_DIR" ]; then
  echo "ERROR: source directory '$SRC_DIR' does not exist" >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

cp -r "$SRC_DIR"/. "$TMP_DIR"/

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
ORIG_DIR="$(pwd)"
WT_DIR="$(mktemp -d)"
trap 'git -C "$ORIG_DIR" worktree remove --force "$WT_DIR" 2>/dev/null || true; rm -rf "$TMP_DIR" "$WT_DIR"' EXIT

git fetch origin "$BRANCH" 2>/dev/null || true

if git show-ref --verify --quiet "refs/remotes/origin/$BRANCH"; then
  git worktree add -B "$BRANCH" "$WT_DIR" "origin/$BRANCH"
else
  git worktree add --detach "$WT_DIR"
  (
    git -C "$WT_DIR" checkout --orphan "$BRANCH"
    git -C "$WT_DIR" rm -rf . >/dev/null 2>&1 || true
  )
fi

cp -r "$TMP_DIR"/. "$WT_DIR"/

git -C "$WT_DIR" config user.name "github-actions[bot]"
git -C "$WT_DIR" config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git -C "$WT_DIR" add -A

if git -C "$WT_DIR" diff --cached --quiet; then
  echo "OK: no changes to publish to '$BRANCH'."
  exit 0
fi

git -C "$WT_DIR" commit -m "$COMMIT_MSG"

for attempt in 1 2 3; do
  if git -C "$WT_DIR" push origin "HEAD:refs/heads/$BRANCH"; then
    echo "OK: published '$SRC_DIR' to '$BRANCH'."
    exit 0
  fi
  echo "Push rejected (attempt $attempt/3); rebasing and retrying..."
  git -C "$WT_DIR" fetch origin "$BRANCH"
  git -C "$WT_DIR" rebase "origin/$BRANCH"
done

echo "ERROR: failed to push to '$BRANCH' after 3 attempts" >&2
exit 1
