#!/usr/bin/env bash
# Publica arquivos de log na branch "logs" (para eu conseguir ler o resultado sem abrir o Actions)
# uso: bash tools/pushlog.sh logs/arquivo.txt [...]
set -u
ORIG=$(pwd)
REPO_URL="https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"
D=$(mktemp -d)
git clone --depth 1 --branch logs "$REPO_URL" "$D" >/dev/null 2>&1 || {
  mkdir -p "$D" && cd "$D" && git init -q -b logs && git remote add origin "$REPO_URL"
}
cd "$D"
git config user.name "norak-bot"; git config user.email "bot@users.noreply.github.com"
for f in "$@"; do
  [ -f "$ORIG/$f" ] && mkdir -p "$(dirname "$f")" && cp "$ORIG/$f" "$f"
done
git add -A
git commit -qm "log ${GITHUB_WORKFLOW:-}#${GITHUB_RUN_NUMBER:-} $(date -u +%H:%M:%S)" || exit 0
for i in 1 2 3 4 5 6; do
  git push -q origin logs && exit 0
  git pull -q --rebase origin logs || true
  sleep $((RANDOM % 5 + 2))
done
echo "não consegui publicar o log"; exit 0
