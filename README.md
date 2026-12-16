# PillowDear — Creator Portfolio (`https://youtube.com/@pillowdear`)

Frontend portfolio for independent English-speaking VTuber & ASMRtist **PillowDear** (`https://youtube.com/@pillowdear`), engineered with **Tailwind CSS**, **HTMX**, and **CSS3** using direct vendored packages (zero active CDN runtime dependencies; verified backup CDN links preserved in `vendor/cdn-backups.json`).

**Live Site (GitHub Pages):** https://cyberia-org.github.io/pillowdear/

## Engineering Documentation

- [SDLC](docs/developer/01-SDLC.md) — Iterative Agile + Red-Green-Refactor TDD & packaging policy
- [SDD](docs/developer/02-SDD.md) — Hypermedia HTMX + Tailwind CSS + CSS3 Dreamscape architecture
- [Agile Sprint Run](docs/developer/03-AGILE-SPRINT-RUN.md) — Sprint backlog, acceptance criteria, and TDD execution log
- [COCOMO II.2000 Report](docs/developer/04-COCOMO-2000-REPORT.md) — Post-Architecture COCOMO II.2000 calculation with AI coding tools calibration and device depreciation TCO

## Local Build, Tests & GitHub Pages Publish

All builds and tests run locally (zero CI workflows):

```bash
# Build Tailwind CSS locally, run all TDD + Headless Chromium E2E tests, and stage dist/
./scripts/build.sh

# Build, test, and force-push dist/ directly to the gh-pages branch
./scripts/build.sh --publish

# Preview locally over HTTP (required for HTMX partial fetches)
python3 -m http.server 8080
```
