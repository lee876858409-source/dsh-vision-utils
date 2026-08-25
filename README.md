# DSH Vision Utilities

Practical tools, recovery notes and reproducible workflows for DeepSeek Harness image/vision workflows.

This is a community, experimental, independently tested project. It is not an official DeepSeek Harness project, an official Vision Toolkit distribution, or a production SLA.

## Tools

- [`image_prepare/`](image_prepare/): creates a `DSH-READY` image copy when an input image exceeds an attachment limit.
- [`pdf_render/`](pdf_render/): renders a selected PDF page to PNG for downstream visual analysis.

## Documentation

- [`docs/001-agent-busy-image-limit.md`](docs/001-agent-busy-image-limit.md)
- [`docs/002-pdf-to-vision.md`](docs/002-pdf-to-vision.md)
- [`docs/003-vision-toolkit-setup.md`](docs/003-vision-toolkit-setup.md)
- [`docs/004-image-session-model-fallback.md`](docs/004-image-session-model-fallback.md)
- [`docs/005-modlens-no-provider.md`](docs/005-modlens-no-provider.md)
- [`docs/006-vision-session-recovery.md`](docs/006-vision-session-recovery.md)
- [`docs/007-3080-vs-3081.md`](docs/007-3080-vs-3081.md)
- [`docs/008-vision-validation-checklist.md`](docs/008-vision-validation-checklist.md)
- [`docs/009-3081-desktop-launcher.md`](docs/009-3081-desktop-launcher.md)

## Verified baseline

The current notes record an independently tested DSH `vision-test` profile on port `3081` with Vision Toolkit `0.1.38`, the `vision-toolkit-deepseek-official` image-capable route, `deepseek-v4-flash`, and a `qwen3-vl-plus` visual backend. The tested route kept image context across turns, passed repeated image checks, survived browser refresh and close/reopen, and did not change the separate `3080` environment.

The tested configuration used `imageInputVariants.enabled=true` and `autoSwitch=true`. Other providers, versions, model combinations, upgrades, and deployment guarantees are `UNVERIFIED` unless a document says otherwise.

## Third-party attribution

Vision Toolkit is a third-party project. These notes do not include its source code and do not claim ownership of it. The upstream project is identified as [Anionex/agent-vision-toolkit](https://github.com/Anionex/agent-vision-toolkit); the DSH package used in the test was `@anionex/dsh-vision-toolkit`.

## License

MIT
