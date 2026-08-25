# 3081 desktop launcher

## Purpose

The launcher is a small community helper for an isolated DSH vision profile. It is not an official DSH launcher and is not a replacement for service supervision.

## Behavior

1. Check whether `127.0.0.1:<YOUR_PORT>` is already listening.
2. If it is listening, do not start a second DSH process.
3. If it is not listening, start the selected profile with the selected port.
4. Wait until the local URL returns HTTP 200.
5. Open the URL in Microsoft Edge.

The tested launcher used the `vision-test` profile on port `3081`, avoided a duplicate DSH process on the second launch, opened Edge, and left the separate `3080` environment unchanged.

## Generic parameters

Use placeholders when adapting the launcher:

```text
profile = <YOUR_PROFILE>
port = <YOUR_PORT>
dsh_node = <YOUR_PATH>\node.exe
dsh_entry = <YOUR_PATH>\dsh\lib\bin.js
url = http://127.0.0.1:<YOUR_PORT>/
```

Do not publish a machine-specific path, user name, credential reference, browser profile, or session identifier.

## Duplicate guard

A named process mutex or equivalent single-flight lock prevents two launcher clicks from starting two DSH processes during the short period before HTTP becomes ready. The port check is repeated after acquiring the lock.

## Validation

- Cold start: `PASS`.
- HTTP 200 wait: `PASS`.
- Edge open: `PASS`.
- Second launch with 3081 already running: `PASS`; the DSH process count remained one.
- Separate 3080 process: unchanged.

## UNVERIFIED

Windows startup policies, non-Edge browsers, remote hosts, service managers, and simultaneous launches across different user accounts are `UNVERIFIED`.
