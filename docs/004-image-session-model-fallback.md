# Image session model fallback

## Problem

An image can remain in a DSH session while the session model falls back to a text-only provider/model. The next request then rejects the existing image input.

## Symptoms

Typical symptoms include:

```text
The selected model does not accept image input, but this session already contains images.
```

The important clue is that the image context still exists. The failure is the session route, not necessarily the upload.

## Wrong assumptions

- Re-uploading the same image will not fix a text-only route.
- A profile default change does not necessarily rewrite a session that already has a pinned model.
- A visible model label is not proof that the current session request uses the image-capable provider.
- Reinstalling a working Toolkit is not a first-line diagnosis.

## Root cause

The tested failure was a session-level provider/model fallback: the session used the upstream text route while the image-input variant was available. The Toolkit wrapper route had to be selected explicitly for the existing session.

## Minimal diagnosis

1. Confirm the session still contains the image.
2. Read the session's actual provider and model.
3. Compare the route with the image-capable variant.
4. Check whether a turn is still running or unfinished.
5. Confirm `imageInputVariants.enabled=true` and `autoSwitch=true`.

Do not infer the route from a global default alone.

## Recovery

```text
image fails
→ confirm image exists
→ inspect session provider/model
→ check for an unfinished turn
→ restore vision-toolkit-deepseek-official / deepseek-v4-flash
→ keep the existing session and images
→ clear only the stale unfinished turn, if present
→ send a minimal VISION OK request
→ continue the original task
```

The recovery was performed in-place; no new image was uploaded and no new session was required.

## Validation

The restored route passed the minimal visual check and subsequent image understanding. Repeated images, retained session context, refresh, and close/reopen were also tested successfully.

## Prevention

- Keep a separate vision profile and port for image work.
- Record provider and model in the session handoff.
- Use a one-sentence visual smoke test before a complex task.
- Treat a text-only error with existing images as a routing diagnostic.

## Known limitations

The tested result does not prove compatibility for other DSH releases, other providers, other models, or future Toolkit versions. Those cases are `UNVERIFIED`.

## Do not immediately

- reinstall Vision Toolkit
- delete the session
- delete images
- change credentials
- add random providers
- restart every DSH instance
