---
name: secret-handoff
description: "Share a secret via a one-time zkr link without seeing it"
version: 1.0.0
author: David Zhang
license: MIT
metadata:
  tags: [security, secrets, zero-knowledge, handoff]
  related_skills: []
  companion_repo: "https://github.com/Git-on-my-level/zk-relay"
---

# Secret Handoff Through `zkr`

**When to use:** Hand an API key, token, or secret file to a human or another agent via a one-reveal, end-to-end encrypted `zkr` link (`zk-relay`) **without the secret bytes ever entering your model context, logs, or chat**.

## Overview

`zkr` (`zk-relay`) encrypts a secret client-side and returns a short-lived, one-reveal URL whose decryption key lives in the URL fragment. By piping the secret directly from its source into `zkr create --stdin`, the agent orchestrates the handoff while remaining completely blind to the secret value.

Canonical repository: <https://github.com/Git-on-my-level/zk-relay>

## Workflow

1. **Verify `zkr` is installed:**
   ```bash
   command -v zkr
   ```
   If missing, report `dependency_unavailable` and point to `Git-on-my-level/zk-relay`.
2. **Pipe secret bytes directly into `zkr create --stdin` with a short TTL (`1h` default):**
   ```bash
   # From a protected local secret file (never cat it to stdout!)
   zkr create --stdin --ttl 1h < /path/to/secret.key

   # Or from a secret-manager CLI (example: 1Password / pass / keychain)
   op read "op://vault/item/credential" | zkr create --stdin --ttl 1h
   ```
3. **Return only the link and metadata:** Report the secret identifier/name, the TTL, and that the link expires after one reveal. Never print, echo, log, or paraphrase the secret value.

## Hard Rules

- **Never read, `cat`, `echo`, or inspect the secret file or command output in agent context.** The entire point of this workflow is blind piping straight into `zkr create --stdin`.
- **Never pass secret values as CLI arguments (`argv`)**, which expose them in shell history and process listings (`ps`). Always use stdin or file redirection.
- **Keep TTLs short** (`1h` default; `1d` max unless explicitly requested).
- **Prefer attended entry for new secrets:** If the secret does not yet exist locally, have the human enter it in their own terminal rather than pasting it into chat.

## Verification Checklist

- [ ] Secret bytes were piped directly into `zkr create --stdin` without entering agent context or `argv`.
- [ ] Only the generated one-reveal link, secret name, and TTL were returned.
- [ ] TTL is bounded (`1h` default) and no temporary plaintext copies were created.
