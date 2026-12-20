# Third-party notices

Everything below is used by the study website (`website/`). No code from the Cosine repository (github.com/cloud-demo-2021/CosineCodeBase, no licence file) is copied into any public file.

## Fonts (self-hosted through @fontsource, never loaded from a font service at runtime)

- SUSE, variable, @fontsource-variable/suse 5.3.1. Copyright 2025 The SUSE Project Authors (https://github.com/SUSE/suse-font). SIL Open Font License 1.1, read from the package's own LICENSE file.
- JetBrains Mono, variable, @fontsource-variable/jetbrains-mono 5.3.1. Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono). SIL Open Font License 1.1, read from the package's own LICENSE file.

## Page kit

- tasteskill 2.5.1 (system.css, system.js, ui/cards.css, ui/ui.js, motion, layout and the counter-rolls moment), copied unchanged into `website/public/kit/`; the build minifies the stylesheet and script copies written to `website/dist/kit/`, each with a one-line MIT notice at its top; motion/motion.js ships byte for byte. MIT License, Copyright (c) 2026 Leonxlnx.

## Icons

- Lucide (lucide-static 1.68.0), eight line icons inlined in the methods and limits sections: flask-conical, dice-5, monitor-play, badge-check, triangle-exclamation-point, circle-off, folder-open, book-open. ISC License.

## Design method

- unslop by Damir Sokolovsky (https://x.com/heydamir, https://github.com/heydamir/unslop), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Its signs of slop, nine passes and tokens guided the review recorded in `website/UNSLOP_REVIEW.md`; no unslop text or code ships in the site.

## Build tools (development only, not shipped)

- Vite 7.3.8, MIT License. esbuild 0.28.2, MIT License (used by Vite and by the build step that minifies the kit's dist copies). TypeScript, Apache License 2.0.

## Data

- AWS and Azure on-demand prices from the providers' public price pages, fetched 2026-12-09 (`data/prices-2026.csv`); used as facts, not redistributed as pages.

## Verbatim kit files (listed in deployment/THIRD_PARTY_FILES.txt, identical to tasteskill 2.5.1 assets/)

- website/public/kit/layout/layout.css
- website/public/kit/layout/layout.js
- website/public/kit/moments/counter-rolls/moment.css
- website/public/kit/moments/counter-rolls/moment.js
- website/public/kit/moments/lib.js
- website/public/kit/moments/moments.js
- website/public/kit/motion/motion.css
- website/public/kit/motion/motion.js
- website/public/kit/system.css
- website/public/kit/system.js
- website/public/kit/ui/base.css
- website/public/kit/ui/cards.css
- website/public/kit/ui/ui.js

## Analysis environment (installed by uv from environment/uv.lock, not copied)

- numpy 2.3.5, BSD-3-Clause. pytest 8.4.2, MIT. pluggy 1.7.0, MIT. iniconfig 2.3.1, MIT. packaging 26.4, Apache-2.0 or BSD-2-Clause. pygments 2.21.0, BSD-2-Clause. colorama 0.4.6, BSD-3-Clause.

## Released Cosine code

- github.com/cloud-demo-2021/CosineCodeBase at f8e48b90a62f42e75f108e4a6297fa0533e73d10 has no license file. It was built and run privately to produce the configuration dumps; no file or excerpt of it is in the public release. The re-pricing and re-selection code in src/ is a fresh implementation of the mechanism the paper describes.
