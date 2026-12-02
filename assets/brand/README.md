# VANO — Brand Assets (`assets/brand/`)

Official visual identity assets for **VANO** (**Balanced Ribbon** concept).

## Official Color Palette

| Role | Name | Hex |
| :--- | :--- | :--- |
| Primary Deep | Deep Purple | `#5B21B6` |
| Primary Accent | Electric Purple | `#7C3AED` |
| Highlight | Soft Lavender | `#A78BFA` |

Primary gradient: `#5B21B6` → `#7C3AED` → `#A78BFA`.

---

## Asset Inventory

### Windows Application Icon

| File | Purpose | Color Variant | Dimensions | Format |
| :--- | :--- | :--- | :--- | :--- |
| `vano-app-icon.ico` | Windows multi-resolution executable, taskbar, window & installer icon (synced with `installer/icon.ico`) | Dark background (`#14161F`) + Official Purple Gradient | `16x16`, `24x24`, `32x32`, `48x48`, `64x64`, `128x128`, `256x256` (RGBA) | ICO (PNG-compressed frames) |

### Vector Sources (`svg/`)

| File | Purpose | Color Variant | ViewBox / Dimensions | Format |
| :--- | :--- | :--- | :--- | :--- |
| `svg/vano-symbol.svg` | Isolated Balanced Ribbon symbol (transparent background) | Official Purple Gradient | `512x512` | SVG |
| `svg/vano-symbol-solid.svg` | Isolated symbol in solid accent | Electric Purple (`#7C3AED`) | `512x512` | SVG |
| `svg/vano-symbol-mono-dark.svg` | Monochrome dark symbol (for light surfaces) | Dark (`#111827`) | `512x512` | SVG |
| `svg/vano-symbol-mono-light.svg` | Monochrome light symbol (for dark surfaces) | White (`#FFFFFF`) | `512x512` | SVG |
| `svg/vano-logo-horizontal.svg` | Horizontal lockup (symbol + wordmark converted to paths, transparent) | Official Gradient + Dark Wordmark | `2400x714` | SVG |
| `svg/vano-logo-light.svg` | Horizontal lockup for light backgrounds (paths) | Official Gradient + Dark Wordmark | `2400x714` | SVG |
| `svg/vano-logo-dark.svg` | Horizontal lockup for dark backgrounds (paths) | Official Gradient + Light Wordmark | `2400x714` | SVG |
| `svg/vano-logo-horizontal-editable.svg` | Editable horizontal source lockup (`<text>` using Lato Bold, OFL 1.1) | Official Gradient + Dark Wordmark | `800x238` | SVG |
| `svg/vano-app-icon.svg` | Official rounded-square app icon (source for `.ico`) | Dark (`#14161F`) + Official Gradient | `512x512` | SVG |
| `svg/vano-app-icon-light.svg` | Light rounded-square app icon variant | Light + Official Gradient | `512x512` | SVG |

### Raster Exports (`png/`)

| File / Directory | Purpose | Color Variant | Dimensions | Format |
| :--- | :--- | :--- | :--- | :--- |
| `png/vano-symbol-1024.png` | High-resolution isolated symbol | Official Gradient (RGBA transparent) | `1024x1024` | PNG |
| `png/vano-symbol-512.png` | Standard isolated symbol | Official Gradient (RGBA transparent) | `512x512` | PNG |
| `png/vano-symbol-solid-512.png` | Solid isolated symbol | Electric Purple `#7C3AED` (RGBA transparent) | `512x512` | PNG |
| `png/vano-symbol-mono-dark-512.png` | Monochrome dark symbol | Dark `#111827` (RGBA transparent) | `512x512` | PNG |
| `png/vano-symbol-mono-light-512.png` | Monochrome light symbol | White `#FFFFFF` (RGBA transparent) | `512x512` | PNG |
| `png/vano-app-icon-dark-512.png` | Dark rounded-square app icon | Dark `#14161F` + Gradient (RGBA transparent) | `512x512` | PNG |
| `png/vano-app-icon-light-512.png` | Light rounded-square app icon | Light + Gradient (RGBA transparent) | `512x512` | PNG |
| `png/vano-logo-horizontal-hires.png` | Horizontal logo for light backgrounds (README, docs, web) | Official Gradient + Dark Wordmark (RGBA transparent) | `2400x714` | PNG |
| `png/vano-logo-dark-hires.png` | Horizontal logo for dark backgrounds (README, docs, web) | Official Gradient + Light Wordmark (RGBA transparent) | `2400x714` | PNG |
| `png/scales-app-icon/` | Native 1:1 app icon renders (`vano-app-icon-{16,24,32,48,64,128,256,512}px.png`) | Dark `#14161F` + Gradient (RGBA transparent) | `16x16` to `512x512` | PNG |
| `png/scales-symbol/` | Native 1:1 symbol renders (`vano-symbol-{16,24,32,48,64,128,256,512}px.png`) | Official Gradient (RGBA transparent) | `16x16` to `512x512` | PNG |

> **Documentation Correction Note:** The original `vano-brand-kit/README.txt` listed `vano-logo-horizontal-hires.png` and `vano-logo-dark-hires.png` as `2400x723`. The actual verified raster dimension of both files is **`2400x714`**.
