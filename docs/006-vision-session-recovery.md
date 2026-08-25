# Vision session recovery

## Problem

An existing DSH session can retain image context while its provider/model falls back to a text-only route. The next image request fails even though the upload itself is intact.

## Symptoms

- The image preview is still present.
- The session reports that the selected model does not accept image input.
- A previous visual turn may have succeeded.
- A global default may show the right model while the existing session remains pinned elsewhere.

## Wrong assumptions

- The image must be uploaded again.
- A profile restart will automatically repair the session route.
- The latest global default rewrites every existing session.
- A provider reinstall is safer than a route check.

## Root cause

The tested root cause was a session-level route mismatch. The existing session was using the upstream text provider while the Vision Toolkit image-input variant was registered and routable. The session needed an in-place route restore.

## Minimal diagnosis

1. Confirm that the existing image is still present.
2. Read the actual provider and model attached to the current session.
3. Check for a running, pending, or unfinished turn.
4. Confirm `imageInputVariants.enabled=true` and `autoSwitch=true`.
5. Confirm the image-capable model is registered and routable.
6. Do not create a new session during diagnosis.

## Recovery

```text
Image fails
→ confirm image exists
→ inspect current provider/model
→ check unfinished turn
→ restore Vision Toolkit route
→ preserve existing session/images
→ clear stale unfinished turn
→ run minimal VISION OK
→ continue original task
```

For the tested baseline, the target was:

```text
provider = vision-toolkit-deepseek-official
model = deepseek-v4-flash
```

Only the stale unfinished turn was cleared when one was present. The session, history, and existing images were retained.

## Validation

The recovery smoke test read an existing image and returned `VISION OK`. The route then passed image understanding, repeated multi-image checks, session-context retention, refresh, and close/reopen validation. The tested turn used the Vision Toolkit visual path and did not invoke ModLens.

## Prevention

- Keep the image-capable route visible in the model menu.
- Record the provider/model pair in a handoff note.
- Run a minimal image smoke test before complex visual work.
- Treat the 3080 and 3081 environments as separate operational contexts.
- Cancel stale work before starting a new turn in the same session.

## Known limitations

This recovery flow is based on DSH `0.1.0-rc.8`, Vision Toolkit `0.1.38`, and the tested route only. Other releases, wrappers, credential stores, or UI projections are `UNVERIFIED`.

## Do not immediately

- reinstall Vision Toolkit
- delete the session
- delete images
- change credentials
- add random providers
- restart every DSH instance
