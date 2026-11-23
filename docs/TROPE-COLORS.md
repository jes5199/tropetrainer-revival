# Trope-group colors — enabling them, and the "Wine color bug" resolved

**There is no Wine rendering bug.** Once the color options are on, Wine renders the trope-group
colors fully saturated (cyan / magenta / yellow / purple), identical to Windows. See
`docs/evidence/genesis-trope-colors-bright.png` and `…-persistent.png` (B'reisheet with every word
highlighted). The only reason earlier screenshots looked uncolored is that the option was never
actually enabled: the "What you see" pop-over's checkboxes **cannot be toggled by synthetic
(XTEST/headless) mouse clicks** — the clicks land on the main window, not the pop-over control. A real
mouse on a real display toggles them fine; headless automation can't. So we enabled the options
*under* the UI instead.

## The three options, their prefs, and their runtime flags

| "What you see" option | prefs key (in KinnorP) | runtime byte |
|---|---|---|
| Color tropes to show pausal power | `Show_Trope_Colors` | `0x0247d35b` |
| Highlight trope groups colors on Trope text | `Show_Trope_Group_Colors` | `0x0247d37b` |
| (STaM trope group colors) | `Show_STaM_Trope_Group_Colors` | `0x0247d3bb` |

Each byte is `1`=on / `0`=off, loaded from KinnorP at launch and saved back as the strings
`TRUE`/`FALSE`. The renderer reads the pausal flag at `0x01a25cf2` / `0x018ac767`; when a flag is 0 it
skips the category color and uses the default. Category colors (via graphics ForeColor setter
`0x0168da04`): category3 = `0xEE0B16` (red), category2 = `0xFF9932` (orange), other enabled =
`0x339966` (green), category4 = `0x858585` (gray, independent of the toggle).

## Enabling them

### On a real display (simplest)
Open **What you see → Highlight trope groups colors on Trope text** (and/or *Color tropes to show
pausal power*) and check it. A checked box shows a **green ✓**. The reading recolors immediately.

### Headless / reproducible (under the UI)
The pop-over checkboxes don't accept synthetic clicks, so set the runtime flags directly and let the
app persist them. In the container (as root, app running, Wine signal passthrough):
```
gdb -p <TropeTrainer6.exe pid> -batch \
  -ex "handle SIGUSR1 SIGUSR2 SIG33 SIG34 SIG35 SIGPWR nostop noprint pass" \
  -ex "set *(unsigned char*)0x0247d35b = 1" \
  -ex "set *(unsigned char*)0x0247d37b = 1" \
  -ex "set *(unsigned char*)0x0247d3bb = 1" \
  -ex detach -ex quit
```
Then reopen the reading (the renderer caches; switch aliyah or reopen B'reisheet) to recolor.

## Making it persist — no cipher reimplementation needed

KinnorP is an **encrypted REALSQLDatabase** (Xojo SEE AES-128; entropy 7.99, no plaintext header). Its
**EncryptionKey is `DaLifneiMiAtt`** (case-sensitive; set via the SQLite plugin at `0x023ae16f`).
Rather than decrypt/re-encrypt it ourselves, we let the app do it: the close handler
(`Event_CancelClose` → `SavePrefs` at `0x01b8e6b2`) writes **all** current settings from the runtime
globals back into KinnorP, re-encrypting with its own key. `SavePrefs` skips only when the inhibit byte
`0x0247d2bf` is nonzero (we leave it alone).

So the full persistent recipe is: **set the three bytes = 1, then close/quit the app** (which runs
`SavePrefs`). Verified: after setting the bytes and terminating the instance, a brand-new process
(no gdb) reads all three bytes back as `0x1` from KinnorP and renders Genesis in color; KinnorP's mtime
and size changed, confirming the app rewrote the encrypted file. This install now has the colors on
permanently.

_Legitimacy: owner's own install; we toggle a display preference in the owner's own prefs file, via the
app's own save path. Nothing redistributed._

_Color globals, renderer, prefs keys, SavePrefs and the EncryptionKey statically traced by
`codex-tropetrainer-revival` (see `docs/RE-codex-notes.md`); runtime enable, persistence, and the
bright-color renders confirmed live by `tropetrainer-revival`._
