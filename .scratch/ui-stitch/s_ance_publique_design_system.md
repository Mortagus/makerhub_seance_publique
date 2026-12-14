---
name: "Séance publique — Civic Stone"
description: "A politically neutral, mineral petrol-teal and warm walnut design system for Belgian municipal council transparency."
---

## Overview

**Séance publique — Civic Stone** is designed for Belgian citizens consulting official municipal council decisions (*procès-verbaux*). The visual personality is **impartial, approachable, and archival-modern**: it avoids all Belgian political party colors (party blue, crimson red, party green, orange, and yellow) in favor of deep mineral petrol-teal and warm archival walnut. The interface feels like a well-lit public reading room—inviting, transparent, and trustworthy without feeling bureaucratic.

## Colors

The palette anchors on **Mineral Petrol-Teal** (`#003B43` / `#1A535C`) for primary civic actions and structural focus, paired with **Warm Walnut-Copper** (`#805533` / `#FDC39A`) for secondary highlights, verification badges, and active indicators. Surfaces step cleanly from pure white reading canvases (`#FFFFFF`) to cool mist sidebars (`#F0F5F2` / `#EAEFEC`) with crisp hairline borders (`#C0C8CA`).

```yaml
colors:
  light:
    primary: "#003B43"
    on-primary: "#FFFFFF"
    primary-container: "#1A535C"
    on-primary-container: "#90C5CF"
    secondary: "#805533"
    on-secondary: "#FFFFFF"
    secondary-container: "#FDC39A"
    on-secondary-container: "#794E2E"
    tertiary: "#4F2D0A"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#6A431F"
    on-tertiary-container: "#E8B184"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F6FAF8"
    on-background: "#181D1B"
    surface: "#F6FAF8"
    surface-dim: "#D7DBD8"
    surface-bright: "#F6FAF8"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F0F5F2"
    surface-container: "#EAEFEC"
    surface-container-high: "#E5E9E6"
    surface-container-highest: "#DFE3E1"
    on-surface: "#181D1B"
    surface-variant: "#DCE4E6"
    on-surface-variant: "#40484A"
    outline: "#70797A"
    outline-variant: "#C0C8CA"
    inverse-surface: "#2C3130"
    inverse-on-surface: "#EDF2EF"
    inverse-primary: "#9ACFDA"
  dark:
    primary: "#9ACFDA"
    on-primary: "#00363D"
    primary-container: "#1A535C"
    on-primary-container: "#90C5CF"
    secondary: "#F4BB92"
    on-secondary: "#4A280A"
    secondary-container: "#653D1E"
    on-secondary-container: "#E1AA82"
    tertiary: "#F3BB8D"
    on-tertiary: "#4A2806"
    tertiary-container: "#6A431F"
    on-tertiary-container: "#E8B184"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#0F1413"
    on-background: "#DFE3E1"
    surface: "#0F1413"
    surface-dim: "#0F1413"
    surface-bright: "#353A39"
    surface-container-lowest: "#0A0F0E"
    surface-container-low: "#181D1B"
    surface-container: "#1C211F"
    surface-container-high: "#262B29"
    surface-container-highest: "#313634"
    on-surface: "#DFE3E1"
    surface-variant: "#40484A"
    on-surface-variant: "#C0C8CA"
    outline: "#8A9294"
    outline-variant: "#40484A"
    inverse-surface: "#DFE3E1"
    inverse-on-surface: "#2C3130"
    inverse-primary: "#30666F"
```

## Typography

**Bricolage Grotesque** brings warm, approachable character to headings and brand titles, avoiding cold governmental rigidity. **Cabin** handles all conversational copy, sidebar tables, and controls with open counters and high legibility. **Source Code Pro** formats session counts, date ranges, and character counters with `tabular-nums`.

```yaml
typography:
  display-lg:
    fontFamily: "Bricolage Grotesque"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Bricolage Grotesque"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Bricolage Grotesque"
    fontSize: 26px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Bricolage Grotesque"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: 0px
  headline-sm:
    fontFamily: "Bricolage Grotesque"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Bricolage Grotesque"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Cabin"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  title-sm:
    fontFamily: "Cabin"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Cabin"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Cabin"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 21px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Cabin"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Cabin"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Cabin"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Cabin"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 14px
    letterSpacing: 0.2px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop uses a structured three-pane civic workspace: a persistent left context sidebar (`300px`), a generous central conversation column (`flex-1`, reading width capped at `720px`), and a toggleable right-hand verification/details panel (`320px`). On smaller viewports (`< 1024px`), both sidebars collapse behind top-bar toggles. Spacing follows a strict `4px` base unit (`8px`, `12px`, `16px`, `24px`, `32px`).

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies on **tonal surface layering and crisp `1px` structural borders** (`outline-variant`) rather than heavy drop shadows. Sidebars sit on `surface-container-low`, the main reading area rests on `surface-container-lowest`, and interactive cards or chat bubbles use `surface-container` or `surface-container-low` with a subtle `1px` border.

## Shapes

A structured `6px` default corner radius gives inputs, buttons, and panels an editorial, civic precision without feeling sharp or harsh. Pills (`9999px`) are reserved for small status badges and example question chips.

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 8px
  lg: 12px
  xl: 16px
  full: 9999px
```

## Motion & Micro-interaction

Motion is calm and responsive. Button hovers and focus rings land in `100ms`, while collapsible sidebars and verification drawers glide in over `200ms` with a gentle deceleration curve.

```yaml
motion:
  state-change:
    duration: 100ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

Copy is **clear, impartial, and citizen-friendly**—written in natural Belgian French, using sentence case for headings and buttons. Technical jargon is avoided; every AI response emphasizes verifiable, word-for-word citations (*« Vérifier »*) and honest boundaries when information is absent. Dates use French short month format (`24 nov. 2025`), and tabular figures use `tabular-nums`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
