#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "==> 1. Compiling local Tailwind CSS..."
if [ -x "$ROOT_DIR/.tools/tailwindcss" ]; then
  "$ROOT_DIR/.tools/tailwindcss" --cwd "$ROOT_DIR" -i src/css/input.css -o assets/css/tailwind.css --minify
else
  echo "Notice: .tools/tailwindcss not found; using committed assets/css/tailwind.css"
fi

echo "==> 2. Running full TDD + Headless Chromium E2E test suite..."
python3 -m unittest discover -s tests -v

echo "==> 3. Staging static bundle in dist/..."
rm -rf dist
mkdir -p dist
cp index.html dist/
cp -r partials assets vendor docs dist/
touch dist/.nojekyll

if [ "${1:-}" = "--publish" ]; then
  REMOTE_URL="$(git remote get-url origin)"
  SHORT_SHA="$(git rev-parse --short HEAD)"
  echo "==> 4. Publishing locally built dist/ to gh-pages (${SHORT_SHA})..."
  (
    cd dist
    git init -b gh-pages
    git config user.name "Dr. Abyss"
    git config user.email "dr.abyss@outlook.com"
    git add -A
    git commit -m "Deploy PillowDear portfolio locally (${SHORT_SHA})"
    git remote add origin "$REMOTE_URL"
    git push --force origin gh-pages
  )
  echo "Published to gh-pages: https://cyberia-org.github.io/pillowdear/"
else
  echo "Local build complete in dist/ (run ./scripts/build.sh --publish to force-push gh-pages)."
fi
