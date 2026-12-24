# Kusabue 3D Website

This repository hosts the static Kusabue 3D walking-game website on Cloudflare Pages.

## Website files

The production site is served from the repository root:
- Entry point: `index.html`
- Runtime: original Three.js WebGPU / WebGL 2 modules in `assets/`
- World geometry, environment maps and scene data in `town/`
- Surface and material textures in `look/`

The imported website bundle keeps the original town geometry, renderer, assets and gameplay/input logic. The cricket-game promotion has been removed from the welcome and pause screens, and startup now opens the game menu directly. A separate `assets/android-touch-ui.css` stylesheet improves touch target sizes, joystick and action-button sizing, settings spacing, and the center reticle without replacing game assets.

## Deployment

- Cloudflare Pages project: `kusabue-3d`
- Production URL: https://kusabue-3d.pages.dev
- Build command: none (static site)
- Output directory: repository root (`.`)

Do not replace the supplied world geometry, scene assets, rendering engine, or original visual design with generated substitutes.
