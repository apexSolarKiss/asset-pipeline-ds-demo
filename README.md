# asset-pipeline-ASK // design demo

This repository preserves the 12 December 2026 public edition of asset-pipeline-ASK, published by Andrew S Klug // ASK. The design-system gallery pairs the original ASK identity with the successor, *Ceci n’est pas une pipeline*. Reference material and project descriptions reflect their capture date. External services, including Airtable demos and links to other projects, remain live.

## Rebuild offline

Use Python 3.10 or later from this directory.

```sh
python3 verify.py
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Serve only `dist/` at the origin root. The static local server exercises the pages. The host also needs the five redirects and response headers in `vercel.json`. Keep the entire exhibit out of search and live sitemaps.

## Provenance

`reference/` is the complete, clean AP output at commit `d8031eba35681e0c5eb5533f4e3daf8d2e818f38`. The original 347 files each matched the corresponding HTTPS body on 12 December in Pacific time. `reference.json` fixes every size and SHA-256. The publisher tree digest is `5bf9fff056fd2a64937222bf669d5a05215237758d3959274c6d983bf112ca33`. The script reads these files locally. It never downloads or refreshes AP.

The build adds an edition note and current-project link outside the diagrams, dates the presentation, pins GitHub links and labels, keeps the gallery return within this edition, adds a title suffix and robots controls, and supplies the exhibit’s own share addresses. All 317 pre-existing non-HTML files remain unchanged, including source views’ raw files, figure payloads, vendored components, exports, assets and font licenses. The publisher adds demo.css, LICENSE and NOTICE. The local demo stylesheet uses relative paths. On narrow screens the archive wrapper keeps the interactive spine’s mark, title and version stamp above the canvas in two rows. The deployed reading path and browser controls are retained. Archive maintenance requires a separate recorded revision.

## Deployment stages

The checked-in default is a local pre-rename preview. Its source links name the old repository and the homepage link says “Preview pipeline.” Once the GitHub rename is verified, build with `python3 build.py --stage renamed`. This pins the same revision through the new repository and retains the preview label. Only once the new public project works should `python3 build.py --stage release` become the production build command. The default origin for the exhibit is the proposed `https://asset-pipeline-demo.a-s-k.studio/`. Reconfirm it before deployment.

Run `python3 verify.py` to test all three configurations. Browser checks and hosted response checks are separate from this static verification.

## Attribution

The original AP LICENSE and NOTICE accompany the frozen materials. The design-system badge follows the existing surface shell convention. Font notices remain beside the fonts.

Copyright 2026 Andrew S Klug // ASK

ASK-owned materials · Licensed under the Apache License 2.0 // see [LICENSE](LICENSE).

External materials retain their original notices.
