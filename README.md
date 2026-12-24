# Kusabue 3D Website

This repository hosts the static Kusabue 3D walking-game website on Cloudflare Pages.

## Website files

The production site is served from the repository root:
- Entry point: `index.html`
- Runtime: original Three.js WebGPU / WebGL 2 modules in `assets/`
- World geometry, environment maps and scene data in `town/`
- Surface and material textures in `look/`

The import contains all 114 website files from the supplied export. Every file was SHA-256 verified against the prepared package before being committed. The only source adjustment is in `assets/load-DMmFriFw.js`: the startup tier selects the complete bundled half-resolution environment texture set, avoiding requests for the absent full-resolution set.

## Deployment

- Cloudflare Pages project: `kusabue-3d`
- Production URL: https://kusabue-3d.pages.dev
- Build command: none (static site)
- Output directory: repository root (`.`)

Do not replace the supplied world geometry, scene assets, rendering engine, or original visual design with generated substitutes.
