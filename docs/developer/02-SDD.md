# Software Design Document (SDD) — PillowDear Portfolio

> **Project:** PillowDear YouTube Creator Portfolio (`https://youtube.com/@pillowdear`)  
> **Repository:** `cyberia-org/pillowdear` (Public)  
> **Architect:** Dr. Abyss (`dr.abyss@outlook.com`)  
> **Stack:** Tailwind CSS + HTMX + CSS3 (Frontend Only, Direct Local Packages)

---

## 1. Architectural Overview

The PillowDear portfolio uses a **Hypermedia-Driven Application (HDA)** architecture powered by **HTMX 2.0.11** over static HTML partial fragments, styled with a two-layer **Tailwind CSS v4.3.5 + CSS3** design system.

```text
index.html (Semantic Shell + Hero + #portfolio-stage)
  ├── Primary Tabs (hx-get -> #portfolio-stage):
  │     overview.html | videos-hub.html | art-models.html | milestones.html | about.html | community.html | press-kit.html
  └── Nested Video Filters (hx-get -> #video-grid-stage):
        videos-all.html | videos-asmr.html | videos-music.html | videos-gaming.html
```

## 2. Subject Domain Model (`https://youtube.com/@pillowdear`)

- **Creator:** **PillowDear** (Channel ID `UCSPiaTLJ5FQj7BJAM6Y4j7w`, `165K+` subscribers, `482+` videos)
- **Persona & Ethos:** *"I'm the entity that lives in your head to help you sleep in bed!"* — independent English-speaking VTuber & ASMRtist.
- **Core Content Pillars:** Sleep-aid ASMR & cozy ambience, singing & song covers, variety gaming & handcam streams, and self-illustrated VTuber models & character art.

## 3. Visual & CSS3 Dreamscape Design System (`assets/css/custom.css`)

- **Theme:** Dreamscape Midnight Indigo (`--bg-void: #0d0b1a`) with soft Peach (`#fca5a5`), Coral (`#fb923c`), Periwinkle (`#818cf8`), Sky (`#7dd3fc`), and Starlight (`#fde68a`) accents harmonizing with PillowDear's official `900×900` portrait.
- **CSS3 Ring Isolation:** `.aurora-avatar::before` renders the animated conic gradient ring so `<img id="creator-profile-picture">` stays unfiltered (`filter: none`).

## 4. Accessibility, Security & Performance Constraints

- **CSP:** `default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; font-src 'self';`
- **Accessibility:** Skip link, semantic landmarks, `role="tablist"` / `role="tab"`, `aria-live="polite"`, `rel="noopener noreferrer"` on all external links, and `prefers-reduced-motion` + `@media print`.
