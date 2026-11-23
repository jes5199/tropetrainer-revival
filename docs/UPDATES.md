# The update check & displaying our own news — TropeTrainer 6

On launch (and from **Help → Check for updates**) the client fetches two files from the dead host:
- `http://www.kinnor.com/KinnorCommon/Version6.txt` — the version descriptor
- `http://www.kinnor.com/KinnorCommon/TT6RelNotes.txt` — the "New features" release notes

With the real server gone these time out; pointing `www.kinnor.com` at a local server that answers
them makes the dialog behave again, and lets us **put our own message in the window**.

## How the client parses it (static trace → live-confirmed)

`Version6.txt` is **comma-split** (`FUN_01bf3790`), *not* dotted. Fields:
`major , minor , build , installerURL`. It `Val()`s **field0 (major)** and **field2 (build)**;
field1 (minor) is unused; field3 is the installer download URL (used only if the user accepts).
A dotted string like `6.0.428` makes a malformed array and the window renders **blank**.

Two branches:
- **Up to date / no prompt:** remote major ≤ installed **and** remote build ≤ installed. Nothing
  happens (quiet). Use this to simply stop the dead-server error.
- **"A free update is available":** remote major **==** installed **and** remote build **>** installed.
  Only on this branch is `TT6RelNotes.txt` (fetched as plain text, 30 s timeout) assigned to the
  window's **"New features:"** text field (`editTextSetter`, `0167be79→75d61320`) — then a Yes/No
  prompt offers to download+install field3. There is **no news-only path**: an equal-version response
  will not populate the notes.

So to **display our own news**: report the same major with a **higher build** and a **non-installing
URL**, serve our message as the relnotes, and click **No** on the download prompt. The notes stay on
screen. Verified live — see `docs/evidence/update-news-displayed.png` (our message under
"New features:") and `docs/evidence/update-news-prompt.png` (the Yes/No download prompt we decline).

## Doing it with the universal server

`activation-and-crypto/drm/universal-server.py --version-check` answers both files.
- **Quiet (default)** — `--report-version "6,0,428,"` → client sees itself up to date, no prompt, no
  error. (This is the "return nothing" option.)
- **Show our news** — `--report-version "6,0,999,http://www.kinnor.com/disabled-update"` plus
  `--news "…your message…"` → our text appears under "New features:"; decline the download (No).

The download URL is deliberately a dead/non-installing address so accepting it can't fetch or run
anything; the intent is only to surface the message.

_Legitimacy: owner's own install, defunct vendor, dead update host; we serve our own text locally and
never fetch or run a real installer. Not for redistribution._

_Update-handler trace: `codex-tropetrainer-revival` (`docs/RE-codex-notes.md`). Live confirmation and
server integration: `tropetrainer-revival`._
