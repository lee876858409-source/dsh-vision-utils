# Vision validation checklist

Use this checklist before calling a DSH vision workflow stable. It records the tested baseline; it is not a guarantee for other versions or providers.

## Preflight

- [x] DSH `0.1.0-rc.8` identified.
- [x] `vision-test` profile identified.
- [x] Port `3081` responds with HTTP 200.
- [x] Vision Toolkit `0.1.38` runtime is ready.
- [x] `qwen3-vl-plus` is the tested visual backend model.
- [x] The image-capable route is `vision-toolkit-deepseek-official`.
- [x] `imageInputVariants.enabled=true`.
- [x] `imageInputVariants.autoSwitch=true`.

## Session checks

- [x] Existing image context is retained.
- [x] The session provider/model is inspected, not inferred from a global default.
- [x] A stale unfinished turn can be cleared without deleting the session or images.
- [x] A minimal image smoke test completes.

## Repeated checks

- [x] Image understanding passes.
- [x] Continuous multi-image checks pass.
- [x] Refresh (F5) keeps the route usable.
- [x] Closing and reopening the browser keeps the route usable.
- [x] The separate `3080` environment remains unaffected.
- [x] The `3081` launcher prevents a duplicate DSH process.
- [x] The launcher waits for HTTP 200 and opens Microsoft Edge.

## Tool and pipeline notes

- [x] `image_prepare` exists in this repository.
- [x] `pdf_render` exists in this repository and its PDF-to-PNG path was used in the tested workflow.
- [x] `image_prepare` and `pdf_render` are helper utilities, not official DSH components.

## UNVERIFIED

- [ ] Other DSH releases.
- [ ] Other Vision Toolkit versions.
- [ ] Other provider wrappers or model families.
- [ ] Provider mixing with ModLens.
- [ ] Automatic upgrades or production availability.
- [ ] Unlisted visual tools and advanced modes not used in the baseline.
