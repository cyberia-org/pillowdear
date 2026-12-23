# PillowDear Portfolio — COCOMO II.2000 Post-Architecture & AI Tools Estimation Report

> **Project:** PillowDear YouTube Creator Portfolio (`https://youtube.com/@pillowdear`)  
> **Repository:** [`cyberia-org/pillowdear`](https://github.com/cyberia-org/pillowdear)  
> **Live Site:** [`https://cyberia-org.github.io/pillowdear/`](https://cyberia-org.github.io/pillowdear/)  
> **Maintainer:** Dr. Abyss (`dr.abyss@outlook.com`)  
> **Model Applied:** **COCOMO II.2000 Post-Architecture** (Boehm et al., 2000: $A=2.94,\; B=0.91,\; C=3.67,\; D=0.28$) — Nominal, Classical Calibrated, and **AI-Tools Calibrated** + Observed AI-Assisted Delivery & Device Depreciation TCO

---

## 1. Executive Summary

This report presents a complete, reproducible **COCOMO II.2000 Post-Architecture** effort, schedule, and economic cost evaluation of the **PillowDear** frontend portfolio — a zero-CDN, hypermedia-driven web application built with **Tailwind CSS v4.3.5**, **HTMX 2.0.11**, and **CSS3** under Red-Green-Refactor TDD and **Headless Chromium** verification.

The primary authored codebase totals **1,759 Source Lines of Code (1.759 KSLOC)** across **20 authored source files** (`1,074` SLOC authored frontend production code + `685` SLOC Python TDD & Headless Chromium CDP E2E tests; **63.78%** test-to-production ratio). Vendored libraries (`vendor/htmx/htmx.min.js`), compiled CSS (`assets/css/tailwind.css`), vendored media (`assets/img/pillowdear-profile.jpg`, `131,034` B, `900×900` JPEG), and Markdown prose (`docs/`, `README.md`) are excluded.

| COCOMO II.2000 Model (Primary Scope: **1.759 KSLOC**) | Effort ($E$, PM) | Effort (Hours @ 152 h/PM) | Schedule ($T_{\text{dev}}$, mo) | Avg. Staff ($P$, FTE) | Est. Cost @ `$56,286/yr` | Est. Cost @ `$120k/yr` | Est. Cost @ `$180k/yr` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **COCOMO II.2000 — Nominal** ($E_{\text{exp}}=1.0997,\; \text{EAF}=1.000000$) | **5.47** | 831.6 | 6.30 | 0.87 | $25,662 | $54,710 | $82,065 |
| **COCOMO II.2000 — Classical Calibrated** ($E_{\text{exp}}=1.0114,\; \text{EAF}=0.287114$) | **1.49** | 227.1 | 4.14 | 0.36 | $7,009 | $14,944 | $22,416 |
| **COCOMO II.2000 — AI-Tools Calibrated** ($E_{\text{exp}}=0.9724,\; \text{EAF}=0.138723$) | **0.71** | 107.4 | 3.32 | 0.21 | $3,313 | $7,063 | $10,595 |

---

## 2. SLOC Breakdown Across Scopes

| Artifact / Language | Files | Total Lines | Blank | Comments | Executable SLOC |
|---|---:|---:|---:|---:|---:|
| **Python — TDD & Headless Chromium E2E** (`tests/*.py`) | 5 | 797 | 112 | 0 | **685** |
| **HTML — HTMX Partials** (`partials/*.html`) | 11 | 570 | 22 | 0 | **548** |
| **HTML — Application Shell** (`index.html`) | 1 | 304 | 8 | 1 | **295** |
| **CSS3 & Tailwind Source** (`custom.css`, `input.css`) | 2 | 254 | 31 | 13 | **210** |
| **JavaScript — Tailwind Config** (`tailwind.config.js`) | 1 | 22 | 0 | 1 | **21** |
| **Primary Authored Subtotal** *(Headline)* | **20** | **1,947** | **173** | **15** | **1,759** |
| **JSON — Direct Package & Backup CDN Manifests** | 2 | 59 | 0 | 0 | 59 |
| **Shell — Local Build & Publish Script** (`scripts/build.sh`) | 1 | 41 | 5 | 1 | 35 |
| **Full Engineering Subtotal** | **23** | **2,047** | **178** | **16** | **1,853** |

| Scope | KSLOC | Nominal (PM / hrs / mo) | Classical Cal. (PM / hrs / mo) | AI-Tools Cal. (PM / hrs / mo) | AI-Tools Cost @ `$120k/yr` |
|---|---:|---:|---:|---:|---:|
| **Authored Frontend Prod Only** | 1.074 | 3.18 PM / 483.4 h / 5.30 mo | 0.91 PM / 137.9 h / 3.56 mo | **0.44 PM** / 66.4 h / 2.88 mo | **$4,372** |
| **Primary Authored (+ TDD/E2E)** | 1.759 | 5.47 PM / 831.6 h / 6.30 mo | 1.49 PM / 227.1 h / 4.14 mo | **0.71 PM** / 107.4 h / 3.32 mo | **$7,063** |
| **Full Engineering (+ Build/JSON)** | 1.853 | 5.79 PM / 880.6 h / 6.42 mo | 1.58 PM / 239.4 h / 4.21 mo | **0.74 PM** / 112.9 h / 3.36 mo | **$7,430** |

---

## 3. AI Tools Acceleration, Device Depreciation & Session TCO

Using straight-line hardware depreciation (`$60.00/mo` = `$0.375/active-hr` at 160 hrs/mo), utilities (`$15.00/mo` = `$0.094/hr`), and `$100/mo` LLM subscription (`$0.625/hr`) over a `0.50 hr` (`0.0033 PM`) end-to-end build session:

| Cost Component | Observed Session (Subscription Basis) | Observed Session (Metered API Basis) | COCOMO II AI-Tools Calibrated (`0.71 PM` @ `$120k/yr`) |
|---|---:|---:|---:|
| **Hardware Device Depreciation** | **$0.19** | **$0.19** | $43 |
| **Utilities (Power & Broadband)** | **$0.05** | **$0.05** | *(in loaded rate)* |
| **AI Coding Tools (LLM Agent)** | **$0.31** | **$1.10** | $71 |
| **Non-Labor + Depreciation Subtotal** | **$0.55** | **$1.34** | **$114** |
| **Total Economic Cost (Incl. `$32.89` Solo Time vs. `$7,063`)** | **$33.44** | **$34.23** | **$7,177** |
---

## 8. Refreshed USD & INR Summary (`85 INR/USD`, Web Report Sync)

- **Web Report (`gh-pages`):** https://cyberia-org.github.io/pillowdear/cocomo.html
- **Measured Code & Configs:** **1,807 SLOC** (`21` files) · **All Tracked Text:** **1,902 SLOC** (`27` files)

| Model (Code & Configs, $K = 1.807$) | $K$ | Effort $E$ (PM) | Hours (@152h) | Schedule $T$ (mo) | Team $P$ | Est. Cost (USD) | Est. Cost (INR) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Basic COCOMO 81 — Organic | 1.807 | 4.47 | 679.0 | 4.42 | 1.01 | **$50,286** | **42,74,316** |
| Basic COCOMO 81 — Semi-Detached | 1.807 | 5.82 | 884.6 | 4.63 | 1.26 | **$65,516** | **55,68,827** |
| COCOMO II.2000 — Nominal | 1.807 | 5.64 | 856.6 | 6.36 | 0.89 | **$63,439** | **53,92,293** |
| COCOMO II.2000 — Classical Calibrated | 1.807 | 2.50 | 380.5 | 4.85 | 0.52 | **$28,179** | **23,95,189** |
| COCOMO II.2000 — AI-Tools Calibrated | 1.807 | 1.07 | 162.3 | 3.74 | 0.29 | **$12,021** | **10,21,750** |

<!-- BEGIN_BRAIN_DATA_ADDENDUM -->

---

## Antigravity Brain Data & AI Session Telemetry (`COCOMO II.2000 AI-Tools Calibrated Addendum`)

> Measured from `/home/userland/.gemini/antigravity-cli/brain` across **9** attributed AI session(s) and enriched via `gh` for `cyberia-org/pillowdear`.

| Metric | Value |
| :--- | ---: |
| **GitHub Repository (`gh`)** | [`cyberia-org/pillowdear`](https://github.com/cyberia-org/pillowdear) (Public, `193 KB` on GitHub) |
| **Primary Language (`gh`)** | `HTML` |
| **Attributed AI Sessions** | **9** |
| **Deduplicated Brain Data** | **0.72 MB** (`741.3 KB`) |
| **Raw Brain On-Disk Footprint** | 1.47 MB (`1,510.2 KB`) |
| **Estimated AI Tokens (`chars / 4`)** | **25,048** tokens |
| **Recorded Tool Calls** | 0 |
| **Brain Density (`KB / Code SLOC`)** | `0.41 KB/SLOC` (`13.9 tokens/SLOC`) |
| **Brain-to-GitHub Repo Size Ratio** | `3.84x` |
| **COCOMO II.2000 AI-Tools Calibrated Cost** | **$12,027** (`10,22,294 INR`, `1.07 PM`) |
| **Brain-Weighted Pro LLM Allocation (0.85% share)** | **$3** (`255 INR`) |

### Brain Data Category Breakdown (Deduplicated)

| Brain Category | Size (KB) | Size (MB) | Share |
| :--- | ---: | ---: | ---: |
| Transcripts (`transcript_full.jsonl`) | 259.0 KB | 0.25 MB | 34.9% |
| Steps, Tasks & Messages | 95.2 KB | 0.09 MB | 12.8% |
| Scratch Scripts (`scratch/`) | 154.6 KB | 0.15 MB | 20.9% |
| Artifacts & Media (`.md`, `.png`, `.jpg`) | 232.6 KB | 0.23 MB | 31.4% |

<!-- END_BRAIN_DATA_ADDENDUM -->
