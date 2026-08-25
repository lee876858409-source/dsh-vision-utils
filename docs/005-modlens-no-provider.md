# ModLens: keep it out of the Vision Toolkit route

## Scope

This note documents a routing distinction observed during an independently tested DSH vision workflow. It is not a ModLens configuration guide.

## Provider versus tool

An image tool call and a provider route are separate layers. A session can have image tools available while still sending its model request through the wrong provider. Diagnose the actual session provider/model before changing anything else.

## Tested target route

The tested image route was:

```text
provider = vision-toolkit-deepseek-official
model = deepseek-v4-flash
visual backend = qwen3-vl-plus
```

The minimal visual test used the Vision Toolkit path and did not invoke a ModLens image tool. This is recorded as `PASS` for the tested route, not as a claim about every mixed installation.

## Diagnosis rule

If an image request unexpectedly enters a ModLens tool, stop and inspect:

1. the current session provider/model;
2. the tool trace for the current turn;
3. the image-input variant settings;
4. whether an unfinished turn is being resumed.

Do not add another provider just to mask a routing mismatch.

## Boundary

This repository does not configure, install, or redistribute ModLens. It also does not claim that ModLens and Vision Toolkit are universally incompatible. Coexistence behavior outside the tested route is `UNVERIFIED`.
