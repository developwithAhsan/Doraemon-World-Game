# Kusabue 3D Website

This repository hosts the static Kusabue 3D walking-game website for deployment on Cloudflare Pages.

The production site is served from the repository root:
- Entry point: index.html
- Runtime: Three.js WebGPU / WebGL 2 modules under assets/
- World geometry and environment: town/
- Surface and material textures: look/

The checked-in website bundle is kept byte-for-byte aligned with the supplied export, except for the documented startup compatibility adjustment in assets/load-DMmFriFw.js: it selects the complete bundled half-resolution environment texture set so it does not request the absent full-resolution set.

Cloudflare Pages project: kusabue-3d
Production URL: https://kusabue-3d.pages.dev

Do not replace the supplied world geometry, scene assets, or rendering engine with generated substitutes.
