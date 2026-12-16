# Software Development Life Cycle (SDLC) — PillowDear Portfolio

> **Project:** PillowDear YouTube Creator Portfolio (`https://youtube.com/@pillowdear`)  
> **Repository:** `cyberia-org/pillowdear` (Public)  
> **Maintainer:** Dr. Abyss (`dr.abyss@outlook.com`)  
> **Frontend Stack:** Tailwind CSS + HTMX + CSS3 (Zero JS frameworks; direct vendored packages)  
> **Methodology:** Iterative Agile + Strict Red-Green-Refactor TDD

---

## 1. Purpose & Lifecycle Model

This SDLC defines the controlled engineering phases governing the design, test-driven construction, verification, and local release of the PillowDear frontend portfolio against [02-SDD.md](./02-SDD.md) and [03-AGILE-SPRINT-RUN.md](./03-AGILE-SPRINT-RUN.md).

## 2. Mandatory TDD Workflow (Per Iterative Commit)

1. **RED (Test First):** Author automated tests under `tests/` (`python3 -m unittest`) encoding acceptance criteria and architecture invariants.
2. **GREEN (Implement):** Implement vendored packages, Tailwind config, CSS3 custom layer, HTML shell, and HTMX partials until 100% of unit and Headless Chromium E2E tests pass.
3. **REFACTOR & REBUILD:** Recompile `assets/css/tailwind.css` via the local Tailwind CLI and verify zero regressions.
4. **COMMIT:** Create logical commits authored by `Dr. Abyss <dr.abyss@outlook.com>`.

## 3. Direct Package & Backup CDN Policy

- **Direct Local Packages Only at Runtime:** `vendor/htmx/htmx.min.js`, locally compiled `assets/css/tailwind.css`, and locally vendored `assets/img/pillowdear-profile.jpg` (`900×900` JPEG). Active HTML **must never** execute live external `<script>`, `<link>`, or `<img>` requests.
- **Backup CDN Links (Cold Standby Only):** Recorded in `vendor/cdn-backups.json` and passive `data-cdn-backup` attributes.

## 4. Quality Gates & Definition of Done (DoD)

| Gate | Verification Mechanism | Pass Criterion |
|---|---|---|
| **TDD Suite** | `python3 -m unittest discover -s tests -v` | 100% tests pass |
| **Zero Active CDN Policy** | HTML parser + Headless Chromium `Network.requestWillBeSent` | 0 external network requests |
| **Profile Picture Validity** | JPEG SOI/EOI/SOF (`900×900`), SHA-256 sync, Chromium `<canvas>` pixel variance | Decodes cleanly, `filter: none` |
| **Headless Chromium E2E** | `chromium --headless=new` + CDP | Live `hx-get` swaps, computed styles, 0 JS exceptions |
