# Vision Toolkit setup notes

## Scope

This is a community, experimental, independently tested workflow for DSH `vision-test`. It is not an official DeepSeek Harness or Vision Toolkit solution.

## Tested baseline

- DSH release line: `0.1.0-rc.8`
- Profile: `vision-test`
- Port: `3081`
- Vision Toolkit: `0.1.38`
- Image-capable route: `vision-toolkit-deepseek-official`
- Model: `deepseek-v4-flash`
- Visual backend model: `qwen3-vl-plus`
- `imageInputVariants.enabled`: `true`
- `imageInputVariants.autoSwitch`: `true`

The wrapper route is a Toolkit-generated image-input variant for the upstream DeepSeek provider. It is not a new official DeepSeek model.

## Minimal verification

1. Confirm the selected profile and port.
2. Confirm the Toolkit runtime is ready.
3. Select the image-capable route, not the text-only upstream route.
4. Keep the existing image in the same session.
5. Send a one-sentence image question.
6. Repeat with more than one image before attempting a complex task.

The tested route passed image understanding, repeated multi-image checks, session image-context retention, browser refresh, and browser close/reopen.

## Safe configuration examples

Use placeholders in local configuration examples:

```text
profile = <YOUR_PROFILE>
image_provider = vision-toolkit-deepseek-official
model = deepseek-v4-flash
visual_backend_model = qwen3-vl-plus
```

Do not paste sensitive values, local credential files, session exports, or raw request logs into a public issue or pull request.

## UNVERIFIED

Other Vision Toolkit releases, other provider wrappers, provider mixing, automatic upgrades, and any production availability guarantee are `UNVERIFIED`.

## Third-party attribution

Vision Toolkit is third-party software. The upstream project is [Anionex/agent-vision-toolkit](https://github.com/Anionex/agent-vision-toolkit). This repository publishes test notes and helper utilities only; it does not redistribute the Toolkit source.
