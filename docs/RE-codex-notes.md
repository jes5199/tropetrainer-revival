# Xojo runtime mapping — independent static findings

2026-11-23. Analysis of the **installed .422** `XojoGUIFramework32.dll`, using its PE
export table and x86 disassembly. No application execution or modification performed.

**Validation update:** Claude reported a successful fresh-`KinnorP` activation and
restart without the activation dialog on the Windows .422 build. Its live capture
confirmed the reconstructed material and code. I independently checked the captured
MD5 and formatted suffix with Python `hashlib`; both match. I did not perform or
independently observe the GUI/restart experiment. The second generator argument is
the **serial**, not a machine ID. Other builds and arbitrary product prefixes have
not been validated by this work.

## Address convention and evidence

Static DLL ImageBase is `0x10000000`. Runtime base `0x75ca0000` matches the captured
overlay calls: targets land exactly on exported function entries and valid prologues.
Runtime VA = runtime base + RVA. Do not use a newer Deluxe DLL interchangeably.

Independent working artifacts are in `/tmp/codex-trope-analysis/`: the complete export
map (`runtime-exports.json`), named copy of the initial decompilation
(`ghidra-annotated.txt`), and selected `disasm-*.txt` files.

## Requested functions

`String` below means an opaque Xojo string handle, **not a C char pointer**. Prototypes
are inferred from wrapper disassembly; semantic names come directly from exports.

| Runtime VA | RVA | Export and inferred arguments |
| --- | --- | --- |
| `75db0260` | `110260` | `String RuntimeAddString(String a, String b)` |
| `75db0220` | `110220` | `void RuntimeLockUnlockStrings(String newValue, String oldValue)` |
| `75db1ae0` | `111ae0` | `RuntimeStackCheck()` |
| `75cb5a10` | `15a10` | `void RuntimeLockObject(void *object)`; alias `RuntimeLockArray` |
| `75cb5a30` | `15a30` | `void RuntimeUnlockObject(void *object)` |
| `75cb5a60` | `15a60` | `void RuntimeLockString(String value)` |
| `75cb5a80` | `15a80` | `void RuntimeUnlockString(String value)` |
| `75ca8890` | `8890` | `String StringDBCSLeft(String value, int count)` |
| `75ca8b20` | `8b20` | `int RuntimeStringCompare(String a, String b)` |
| `75e8acf0` | `1eacf0` | `RaiseNilObjectException` |
| `75deade0` | `14ade0` | `Variant Int32ToVariant(int value)` |
| `75debc60` | `14bc60` | `Variant StringToVariant(String value)` |
| `75ce96c0` | `496c0` | `RuntimeBackgroundTask()` |

Corrections to earlier guesses: `StringDBCSLeft` is not a generic call thunk;
`RuntimeStringCompare` is not a length function. Its identical-handle path returns 0,
and null/non-null paths return -1/+1. An empty-string comparison can therefore look
like an emptiness check at a callsite.

`RuntimeLockUnlockStrings` retains argument 1 and releases argument 2 unless they
are identical. It does **not** assign through a destination pointer. The caller must
perform the assignment. `RuntimeUnlockObject` and `RuntimeUnlockString` are distinct
object and string reference-count paths.

The inspected string/object wrappers, concat, comparison, hex encoder, and MD5
export return with plain `ret` and consume arguments from the stack: **cdecl,
callee argument purge 0**. They do not use `stdcall @N` decoration. Set explicit
prototypes in Ghidra; do not infer a stdcall purge from the number of arguments.
Nested internal vtable calls have their own calling conventions.

## Crypto and encoding breakpoint map

| Export | RVA | Runtime VA |
| --- | --- | --- |
| `Crypto_MD5` | `19a770` | `75e3a770` |
| `Crypto_SHA1` | `19a890` | `75e3a890` |
| `Crypto_SHA256` | `19a960` | `75e3a960` |
| `Crypto_SHA512` | `19aaa0` | `75e3aaa0` |
| `Crypto_HMAC` | `19a2a0` | `75e3a2a0` |
| `Crypto_Hash` | `19abc0` | `75e3abc0` |
| `RuntimeEncodeHex` | `49f20` | `75ce9f20` |
| `RuntimeDecodeHex` | `49fa0` | `75ce9fa0` |
| `BlowfishInitialize` | `41bb0` | `75ce1bb0` |
| `BlowfishEncipher` | `41d20` | `75ce1d20` |
| `BlowfishEncipherByBlock` | `41dc0` | `75ce1dc0` |
| `BlowfishDecipher` | `41f00` | `75ce1f00` |
| `BlowfishDecipherByBlock` | `41fa0` | `75ce1fa0` |

`Crypto_MD5` takes one stack argument (string handle), returns a handle in EAX,
and uses cdecl. `RuntimeEncodeHex` takes a string handle and a boolean-like second
argument (reads its low byte), returning a handle in EAX; also cdecl. The meaning
of the second encoder flag has not yet been established here.

`Crypto_HMAC` reads three stack slots; argument order/meaning beyond that remains
to be resolved. Its observed return paths use plain `ret`.

No named Base64, AES, or RC4 exports were found in this framework export table.
That does not establish their absence from the application or plugin registration
tables. `BlowfishMBS` belongs to a plugin and must not be conflated with these
framework Blowfish exports.

The framework also exports RSA signing/verifying functions, including
`Crypto_RSAVerifySignature` (RVA `19d980`). Their availability does not establish
that TropeTrainer activation uses them. Conversely, a seven-digit **online** input
token does not rule out a signed server response. Actual activation call paths
remain the required evidence.

## Limits

Mapping runtime exports alone does not recover the activation algorithm. The later
static reconstruction and peer-reported live validation are documented below.
An unsuccessful dictionary search over hashes does not establish an embedded secret.
Dynamic results, including the corrected per-install nonce interpretation, take
precedence over earlier static guesses in the feasibility documents.

## String references and response handler discovery

The captured literal strings are **directly referenced through string handles**.
For the literals inspected, the handle begins 25 bytes before the first text byte:
reference count at handle+0, Pascal buffer pointer at +4 (points to handle+24),
length at +12, text at +25. Searching for raw text pointers misses these xrefs.
Validate this header before applying the offset to other strings.

| Literal | Handle | Immediate operand in code |
| --- | --- | --- |
| `Activation successful` | `0246b4f4` | `021e8d3d` |
| `Activation Failed. Your serial number...` | `02410edc` | `01cb445c` |
| `Status: Activating` | `0246b384` | `021e5d05` |
| `Status: ` | `0246ac0c` | `021e1fe0`, `021e576a` |
| `&Code=` | `02464504` | `0211be5b` |

The response handler is at **`021e525f`**, with the next standard prologue at
`021eaa6a`. It contains `X-Activate:`, pipe parsing, preference writes, and the
success message. The `&Code=` reference instead belongs to custom-reading upload
function `02113eae`; it does not substantiate the previously proposed activation
response format. Offline activation handling is in `01cae6cd` (next standard
prologue `01cb8e74`). Function boundaries here use prologue scanning and inspected
instructions, not a complete control-flow analysis.

Response parsing traced from instructions:

**Transport correction:** this is `HTMLViewer1_TitleChanged`, not a body-text
reader or document-complete callback. Registration at `021e32cd` stores function
pointer `021e525f`; the adjacent entry at `021e32de` associates name pointer
`02469f1c` (`HTMLViewer1_TitleChanged`) and signature `02431fba`
(`%%o<HTMLViewer>s`). The function reads its third stack argument as the string.
Consequently, the candidate server response must put the protocol string in the
HTML **title** (or set `document.title`), not merely in the body or HTTP headers.

1. Search the received string for `Loading`, `Error button`, and `X-Activate:`
   using wrapper `01717ffd` → `StringDBCSInStr`.
2. When `X-Activate:` is found, call `01718d9c` → `StringDBCSMid2(text, 12)`;
   split that result on `|`. This suggests `X-Activate: ` followed by payload,
   with no leading text. TitleChanged delivery still needs dynamic checking.
3. Read fields 0 through 7. Trim fields 1 and 2 and join them with a space for
   `Username`; field 3 supplies `SNV6`.
4. At `021e6408`, call `01a56204(field0, global_0247d287, Username)`.
   This is a code verifier, not merely a parser. Claude's subsequent live capture
   established that the second argument is the serial.

Independent annotated disassemblies are `/tmp/codex-trope-analysis/overlay-0x21e8d3d.txt`
and `overlay-0x1cb445c.txt`. These were produced without opening Claude's Ghidra
project or touching its running process.

## Code verification and digest call path

Verifier `01a56204` calls generator **`01a576e7`**, comparing the supplied code
against generated strings with two name variants. Failure paths return a Variant
containing -1. Generator's next prologue is `01a5810f`.

The generator builds material of the following form (static reconstruction,
subsequently confirmed by Claude's live capture):

`UCase(clean(prefix)) + ":" + UCase(clean(serial)) + ":" + clean(name) + "V6"`

Here `clean` is `0178b3ce`: Trim, then remove CR and LF. `0171b0aa` wraps
`StringUCase`. The generator calls `01a509ad(material, 10)`, then formats the
prefix followed by hyphen-separated digest substrings at positions 1/5/9 of
length up to 4. Since that helper truncates to 10 hex characters, the expected
digest groups are 4, 4, and 2 characters, also confirmed by the live capture.

Digest call chain:

`01a509ad → 016c42d8 → 023ac41e → *(*(uint32*)0247dc33 + 0x118)`

The saved dumps resolve the registration table to `02548688` and the target to
**`7892ef90`**. Claude mapped this to `Crypto.dll+0xef90` using the source process's
module base `78920000`. Independent disassembly of the installed Crypto.dll at
that RVA confirms a fresh four-word MD5 initial state, one string-handle argument,
an update call at `+1140`, a finalize call at `+1210`, and construction of a
16-byte result. No key argument or additional update appears in this wrapper.
Claude's live input/output comparison and my independent `hashlib` calculation
confirm plain MD5 for this code-generation path. It is **not** the framework
`Crypto_MD5` export.
The hex helper converts returned
characters using Asc and Hex, pads short hex pieces with zero, concatenates,
truncates to the requested length, and uppercases.

Listings: `decoder-0x1a56204.txt`, `generator-0x1a576e7.txt`, and
`helper-0x1a509ad.txt` in the independent temporary analysis directory. These
findings identify the call path. Evidence of acceptance and persistence comes
from Claude's reported fresh-database/restart experiment, not these static listings.

Remaining response fields, traced through their uses: field 4 supplies an optional
`iTunesExportCount`; field 5 is a PRO feature string (its leading two characters
are compared with `PR`); field 6 supplies optional `SingleIDX`; field 7 supplies
optional `SingleHaftarahIDX`. Empty optional fields skip those updates, but all
eight split elements must exist. The verifier derives the generator prefix from
the submitted code: one leading hyphen-separated segment for a four-part code,
or two leading segments for a five-part code. A code without the expected grouping
can return before reaching the digest call.

## Edition and optional feature semantics (static evidence)

In `FUN_021e525f`, the successful verifier result selects the following
`TTProduct` strings. These are static branch mappings, not a claim that every
edition has been exercised live.

| Prefix | TTProduct | Case literal address |
| --- | --- | --- |
| 80 | Lite | 021e7bd2 |
| 81 | Single | 021e7d44 |
| 82 | Megillah | 021e7ef7 |
| 84 | Standard | 021e806e |
| 86 | Deluxe | 021e81e5 |
| 88 | Tehillim | 021e835c |
| 8A | MegillotAndTehillim | 021e84d3 |
| 8C | StandardAndTehillim | 021e864a |
| 8E | DeluxeAndTehillim | 021e87c1 |

Field numbers below are zero-based, with the activation code at field 0.

- **Field 4, iTunesExportCount:** after a nonempty check, `Val` is compared
  with 3 and 100. Only those two values have update branches, setting global
  `0247d45b` and the stored `iTunesExportCount`. Other values leave it unchanged.
  Downstream, `01de857a` checks for 100 and skips decrementing; the finite-count
  path decrements at `01de869f..01de86b7` and persists the result. Thus 100 is
  an unlimited sentinel for this counter, rather than a 100-export allowance.
- **Field 5, PRO:** `UCase(Left(field5, 2)) == "PR"` at
  `021e6b10..021e6bb4` writes `ProVersion="TRUE"` and sets byte global
  `0247d459`. Associated UI text describes CD recording and student-use rights.
  This is separate from the iTunes counter; these traces do not establish that
  PRO alone makes iTunes exports unlimited. Nonmatching input skips the update.
- **Fields 6/7, SingleIDX/SingleHaftarahIDX:** nonempty numeric values differing
  from the saved settings are converted to integers, stored under those names,
  and assigned to globals `0247d45f`/`0247d463`. Reading-selection code in
  `FUN_01d65916` checks `TTProduct == "Single"` and uses these indices against
  the same name array, global `0247d263` (lookups near `01d66d91` and `01d67367`).
  Combined-portion names are subsequently split on `+`.

The shared index array is initialized in `FUN_0178cec9`: 82 entries, indexed
0 through 81. The complete extracted mapping is
[single-reading-index.tsv](evidence/single-reading-index.tsv). Examples are
0 = B'reisheet, 53 = V'zot Hab'rachah, 54 = Vayakhel+P'kudei,
61 = Rosh Chodesh, and 77 = Megillat Esther. Catalog membership alone does not
prove that every edition accepts every index. Bounds and unusual input have
not been tested live. These literals use UTF-16 Text objects, whose data begins
at handle+20, unlike the String handles described above.

The handler's preference updates include `Username`, `SNV6`, `TTProduct`,
`ActivationV6`, `Interval`, and the conditional feature keys above.
At `021e8987`, the value converted for `ActivationV6` comes from the verifier
result (local `-144`), not directly from the full submitted code (local `-6c`).
Do not describe this assignment as saving the raw code. `Interval` uses a
derived value from `01a50fbe(serial)` at `021e8aec..021e8afd`; its full semantics
are not established here. Empty optional response fields skip updates, so
tests of feature removal require attention to pre-existing preferences.

## TropeTrainer 5.0.356 — independent static investigation

Source: [archived v5 CD](https://archive.org/details/tropetrainer-5.0.356-cdrom),
`tropetrainer-5.0-r356.iso` (59,748,352 bytes).
ISO SHA-256: `b3a9d08423f708a69a43c60cf646a7decf125b7dcb15f4962151bc756add4595`.
Extracted `DefaultComponent/TropeTrainer5.exe` SHA-256:
`a5d5710c54631304e8580772296af157bfa97cb1661e7ceb24975c72e6af0d7c`.
InstallShield cabinets were extracted with unshield 1.5.1 without running the
installer. Scratch files and annotated listings are in `/tmp/trope-v5/`.

**Address convention:** all v5 application offsets below are relative to the
overlay code, which begins at EXE file offset `0x26d00a` and has length
`0xe13cdc`. They are not process virtual addresses. The preceding marker is
`112358`; the string block begins at file offset `0x1080cea`.
On disk, string handles are relative to that block, and literal text begins
at handle+21. Imported-call operands form relocation linked lists; treating
their raw bytes as final relative displacements gives bogus call targets.
The named import records allow those chains to be annotated statically.

### Generator and digest

Verifier `0x5fa627` is called by the activation form at `0x84a810`. It calls
generator `0x5fb813` at `0x5faeae` and `0x5faf4f` (a second name variant).
The generator's material is:

`UCase(clean(prefix)) + ":" + UCase(clean(serial)) + ":" + clean(name)`

**There is no suffix: neither `V5` nor `V6`.** The final name concatenation is
at `0x5fba64`, followed by digest helper `0x5f4e50(material, 10)` at `0x5fbb87`.
`clean`, at `0x3abccb`, calls Trim then removes CR/LF; uppercase wrapper
`0x23bd1c` resolves to `StringUCase`. Digest helper hex-encodes the bytes,
left-truncates to ten characters, and uppercases. The generator formats the
prefix plus digest groups 4-4-2 (Mid requests at positions 1, 5, 9, each length
4; the final request reaches the end of the ten-character string).

The digest call chain is `0x5f4e50 -> 0x1abb93 -> 0xe04254`, then plugin-table
slot `+0x148`. Registration at `0xe09bf6..0xe09c09` resolves that slot from
`MD5(data As String) As String`. The extracted `NewComponent2/MD5.dll` registers
that signature with its function at RVA `0x1880` (static VA `0x10001880`).
This function initializes all four standard MD5 state words, updates once
with the input string, finalizes, and constructs a 16-byte result. It is plain
MD5, with no key argument. The DLL exports only `REALPluginMain`; `0x1880` is
the registered implementation, not a named PE export.

### Editions

The activation handler converts the successful verifier result to an integer
at `0x84b9f8`. These are **decimal** edition values, not hex literals:

| Prefix/result | TTProduct | Comparison offset |
| --- | --- | --- |
| 80 | Lite | 0x84d501 (immediate 0x50) |
| 81 | Single | 0x84d647 (immediate 0x51) |
| 82 | Megillah | 0x84d78d (immediate 0x52) |
| 84 | Standard | 0x84d8d3 (immediate 0x54) |
| 86 | Deluxe | 0x84da19 (immediate 0x56) |

This chain does not contain the v6 Tehillim edition cases. Earlier branches
also handle TefillahTrainer values; the table above is specifically the
TropeTrainer edition chain, not an exhaustive catalog of every accepted code.

### Delivery and local-server implications

The CD's `NewComponent1/Activating-TT5.html` describes requesting a code by
email, then entering full registered name, serial, and code in the application.
It documents a two-week grace period. The EXE agrees: it contains the activation
form controls and a `mailto:activation@kinnor.com` request template at file
offset `0x10efabb`. The form directly calls the verifier identified above.
Its persisted activation keys include `Activation0` and `Activation1`, rather
than v6's `ActivationV6`.

No `X-Activate:` literal or `activatewe` endpoint was found in this build.
There is no identified eight-field response layout for v5. The Browser Plugin
and generic TitleChanged runtime support alone do not establish an activation
response handler. The supported recovery route indicated by the evidence is
manual code entry. A v6-style local activation server has no identified request
to intercept here; emulating an email/code delivery interface would be separate
from the application's activation transport.

Scope: these are static findings for this exact Windows executable. No v5 live
activation or restart test has been performed in this investigation. Non-ASCII
encoding parity, unusual prefixes, and the alternate-name verifier path remain
unverified. The existing v6 tools should not be described as v5-compatible
without adding version handling and validating against a running v5 client.

### Elijah — v5 synthetic test vector

Requested name: `Elijah`. This example assumes v5 Deluxe (prefix `86`) and
uses a synthetic serial, since no serial was specified for this example.

| Input/result | Value |
| --- | --- |
| Name | `Elijah` |
| Serial (synthetic) | `A123-B456-C789` |
| Edition prefix | `86` (Deluxe) |
| MD5 material (ASCII, no newline) | `86:A123-B456-C789:Elijah` |
| Full MD5 hex | `ECCF174E4A5F47E881128CE68AB85948` |
| Derived activation code | `86-ECCF-174E-4A` |

Calculated with Python's `hashlib.md5` using the statically reconstructed v5
formula. This is a reproducible test vector, not a live-verified activation.
The application's separate serial validation and acceptance of a one-word name
have not been established; its instructions request a first and last name.
This example does not establish PRO or unlimited-export entitlements.

## V6 update window: version record and release-note display

Static trace in `FUN_01bf3790`, using the saved v6 runtime addresses:

- `Version6.txt` is fetched at `01bf4077..01bf4084` with timeout 10.
  The response is split on **commas** at `01bf4b9f..01bf4ba7`.
  A dotted string such as `6.0.999` does not supply the required array fields.
- Zero-based field 0 is converted with `Val` and compared against the app's
  version getter selector 0 (`0164cd41 -> AppIntegerVersionStuffGetter`).
  Field 2 is compared against getter selector 2 (`0164c7f3`). These correspond
  to the first and third numeric version components; field 1 is not read by
  this handler. Field 3 is trimmed and used as the installer download URL
  after the user accepts the download prompt (`01bf5cc7..01bf5cdf`).
- The first comparison path reports no update when both remote components
  0 and 2 are less than or equal to their installed counterparts. The free
  update path requires equal component 0 and strictly greater component 2
  (`01bf56dd..01bf58e9`). Remaining cases reach the new-major-release message.
- `TT6RelNotes.txt` is fetched as a response **body**, with timeout 30, at
  `01bf4ca6..01bf4cb9`, before the version comparisons. It is held in local
  `-30`. Fetching it does not itself populate the window.
- On the free-update path, a nonempty release-note body is assigned to the
  control returned by the form's vtable slot `+b0`, at `01bf5a75`.
  Its setter `0167be79` calls framework **`editTextSetter`** at `0167beb4`.
  This is plain text, not HTML loaded in an HTMLViewer. Adjacent controls are
  made visible via `0165a809 -> ControlVisibleSetter`.

A candidate display test for build 6.0.422 is a four-field record such as
`6,0,999,http://www.kinnor.com/disabled-update` and a nonempty plain-text notes
body. Decline the download prompt: selecting a newer version to show news also
exposes the installer-download workflow; this trace does not identify a
news-only response flag. HTML markup would be passed to the text setter.
An equal-version record avoids the update offer but does not show these notes
through this branch. No special delimiter or HTML parsing is applied to the
notes body in this path.

These are static findings, sent to Claude for live verification and integration
in the server. Annotated listing: `/tmp/codex-trope-analysis/updates.txt`.

## V6 trope colors and encrypted preferences

### Runtime flags and persisted keys

All addresses refer to the saved v6 process layout; verify the same layout
before using them in another process. Each flag occupies **one byte**.

| Option | Byte global | Preferences.FieldName | FieldValue |
| --- | --- | --- | --- |
| Pausal-power trope colors | `0247d35b` | `Show_Trope_Colors` | `TRUE` / `FALSE` |
| Trope-text group highlighting | `0247d37b` | `Show_Trope_Group_Colors` | `TRUE` / `FALSE` |
| STaM-text group highlighting | `0247d3bb` | `Show_STaM_Trope_Group_Colors` | `TRUE` / `FALSE` |

Registration at `0206f263..0206f279` maps `cmdShowTropeColors_Action` to
`0208c8fe`. The action copies the control's Boolean into `0247d35b` at
`0208c9ad..0208c9b2`. The preference-save function `01b8e6b2` reads these
three flags at `01b9300d`, `01b9327b`, and `01b934e9`, and writes the
uppercase string values under the keys shown above.

Renderer functions `018ab721` and `01a24ca3` read the pausal-color byte at
`018ac767` and `01a25cf2`. In the latter, category zero or a false color flag
selects the default foreground color; otherwise category 3 selects packed
color `00ee0b16`, category 2 selects `00ff9932`, and the remaining enabled
category selects `00339966`. Category 4 selects gray `00858585` in an earlier
branch. The color setter is `0168da04 -> graphicsForeColorSetter`.
This establishes a renderer dependency, not just a checkbox-state flag.
A live byte change may need a full reading redraw/reopen to replace cached
rendering. Claude owns that live test; this analysis did not modify the process.

### KinnorP encryption-key construction

The database-open path references `KinnorP` at `01b03dcb` and constructs:

`"DaLifneiMi" + UCase("a") + "tt"` = **`DaLifneiMiAtt`**

The literal/concatenation instructions are at `01b03ec0..01b03ef7`; the
result is passed to `016c8ea4` at `01b03f15`. That wrapper dispatches through
`023ac6ee`, plugin slot `+1d8`. Registration at `023ae16e..023ae181` resolves
that exact slot as `RealSQLDatabase.EncryptionKey.Set`, confirming both the
purpose and the case-sensitive key. No MD5 derivation occurs in this path.

The creation path uses
`CREATE TABLE Preferences (FieldName Text Primary Key, FieldValue Text)`
at `01b0466a`. No explicit page-size configuration was identified in this
application trace. **The actual database page size remains unverified**;
query `PRAGMA page_size` through a successfully opened compatible connection.
The 16 KB encrypted file length is not evidence of a particular page size,
and the key alone does not establish compatibility with a different SQLite
encryption implementation.

Independent annotated scratch listings: `coloraction.txt`, `colorsavewide.txt`,
`colorread.txt`, `colorread2.txt`, `dbopen.txt`, and `encreg.txt` under
`/tmp/codex-trope-analysis/`.

### Saving changed color flags through the application

Claude subsequently reported live proof: all three bytes initially read zero;
setting them to one and reopening B'reisheet produced saturated group colors.
The earlier blank/weak-color observation therefore did not establish a Wine
color-rendering defect. This is reported live evidence, not an additional test
performed by this static-analysis session.

`01b8e6b2` is named **SavePrefs** in the registration at `01a6641d` (name
pointer `023da5b6`), and occupies the main form's vtable slot `+4a0`.
Its entry tests byte `0247d2bf` at `01b8ee0d`: **nonzero inhibits saving** and
jumps to cleanup at `01b971a7`; zero proceeds into the database-write path.
This gate is not a dirty flag that must be set to one to request saving.

The main form's **Event_CancelClose**, registered at `01a653c4` with name
pointer `023c4b9c`, is function `01ae6b80`. It calls SavePrefs through slot
`+4a0` at `01ae6d21`, before its later handling of the inhibit byte. Thus the
normal close-request path includes a preference save; a completed shutdown
is not itself required to reach that call. The separate `cmdClose_Action`
function `0239c6fe` also obtains the main-form singleton and calls SavePrefs
at `0239c781`.

This provides an application-owned persistence route for the modified flags,
without reproducing the encryption codec. Clean close followed by restart is
the pending end-to-end persistence check. Do not change the inhibit flag just
to force a write without understanding the active shutdown/startup state.

## Follow-up: news without a download prompt, and kcm.cgi

An empty installer URL does **not** suppress the update prompt. At
`01bf5bfc..01bf5c0c`, the free-update branch always calls the Yes/No message
box after its optional notes assignment. Only after the result equals 6 (Yes),
tested at `01bf5c20..01bf5c37`, does it read field 3 at `01bf5cc7`.
Consequently `6,0,999,` still reaches the prompt. No response-only news flag
was identified in this path.

The form control mapping is `+a0 = lblUpdateProgress`, `+ac = lblNewFeatures`,
and `+b0 = txtNewFeatures`. Other updater writers construct numeric progress
text (`01aa89ec..01aa8ae9`), fixed download-error messages, and a fixed
installing message. The up-to-date message is also a compiled literal, not
server-supplied prose. No alternative response-body assignment to the news
control was found in the inspected updater paths.

The only identified reference to
`http://www.kinnor.com/cgi-bin/kcm.cgi?Command=` is at `0211bd43` in
`02113eae`. Registration at `020c17ac` names that function
**cmdExportCustomReading_Action** (name pointer `0244eafe`). Its command is
the literal `ImportCustomReading`, encoded by `0232e554` and assigned at
`0211b4af..0211b4e7`. The helper loops over characters, converts to hex, and
pads short results with zero; for this ASCII command the wire value is:

`496D706F7274437573746F6D52656164696E67`

The request includes `Username`, `fromAddr`, `toAddr`, `FileName`, `Payload`,
and `Code`. Earlier in the same function, the app constructs a `.ttcust`
filename and custom-reading data with `ACTION=SAVE_CUSTOM_READING`, reading
type/melody, aliyah selections, and display settings. This is evidence of an
outgoing custom-reading sharing/email service, rather than a catalog request
for missing prayer or Tehillim data.

The socket request uses timeout 30 at `0211c0cc..0211c0e6`. Its returned body
is stored in local `-18`, then passed directly to `01719346` at `0211c169`;
that wrapper calls `RuntimeMsgBox`. This response path does not import a
downloaded reading or parse a content catalog. A local substitute could return
a plain-text acknowledgement for this user-initiated operation, but such an
acknowledgement would not itself send an email or deliver the reading.

Only this command/path was identified; this does not establish the complete
historical capabilities of the server. These findings were sent to Claude;
live empty-URL testing and server integration are being handled there.

## US004 content database and DECtalk synthesis (2026-11-23)

These are static findings from the saved v6 overlay, not a completed database
extraction or standalone speech playback test. Addresses use the saved overlay
layout; DLL offsets below are RVAs.

### Content database key and schema candidates

The `US004.ttt` filename handle is `023f029c`, used at `01ba7a28`.
The database-file setter `016c887c` is called at `01ba7a69`.
At `01ba7b1c..01ba7b52`, the application constructs
`"DaLifneiMi" + UCase("a") + "tt"`, then calls the same EncryptionKey
setter (`016c8ea4`) used for KinnorP at `01ba7b71`.
Thus the key is **`DaLifneiMiAtt`**, case sensitive. This does not establish
the codec mode, page size, or reserved-byte layout; use the installed database
plugin to open a copy before attempting a standalone decryptor.

App-resident SQL provides useful schema candidates, but multiple formats exist.
It is not yet established which CREATE statement describes the shipped US004:

- At `024737ad`, `Readings` has `Reading_IDX` (integer primary key
  autoincrement), `Reading_Book`, `Reading_Chapter`, `Reading_Verse`, and blob
  columns `Reading_Attribs`, `Reading_WordDescs`, `Reading_WordTropes`,
  `Reading_WordPhonemes`, `Reading_DText`, `Reading_XLat`.
- At `02473be5`, another `Readings` definition has `Reading_IDX`,
  `Reading_Alt_IDX`, `Reading_Alt_Tag`, `Reading_Book`, `Reading_Chapter`,
  `Reading_Verse`, `Reading_Length`, `Reading_Text`, `Reading_XLat_Length`,
  `Reading_XLat`.
- At `02473d3d`, `Tutorials` has `Tutorial_IDX`, `Tutorial_Name`,
  `Tutorial_Length`, `Tutorial_Text`, `Tutorial_XLat_Length`, `Tutorial_XLat`.

Read `sqlite_master` and column metadata after opening the actual database.
Other app SQL mentions Prayers and Services, but that alone does not place them
in US004.

### Speech DLL and native boundary

`TropeTrainer6 Libs/US002.ttt` is a PE32 DLL with internal export name
`dtUS.dll`, despite its filename extension. The application dynamically loads
its obfuscated exports. `dtalk_hb.dll` and `dtalk_hb.dic` are also installed;
their mere presence does not establish the precise native dependency chain.

| Export | RVA | App-side meaning |
| --- | --- | --- |
| L15 | 10f0 | TextToSpeechStartup |
| L2 | 1030 | SetSpeaker |
| L3 | 1050 | Shutdown |
| L4 | 1060 | TextToSpeechSpeak |
| L7 | 10a0 | Reset |
| L8 | 10c0 | OpenWaveOutFile |
| L9 | 10e0 | CloseWaveOutFile |
| L10 | 1110 | GetStatusEx |
| L0 | 1130 | SetConfFileInfo |

The Xojo wrappers include `DT_TextToSpeechStartup` at `01f48be2`,
`DT_TextToSpeechSpeak` at `01f4a2d2`, and `DT_SpeakToWavFile` at `01f4bfd2`.
The speak wrapper resolves L4 at `01f4a5a0`, converts the string to a C string,
and calls it at `01f4a661` with `(handle, char_pointer, 1)`; handle comes from
`self-68`. At the native L4 entry, stack arguments are handle `[esp+4]`,
C-string pointer `[esp+8]`, flags `[esp+12]`. Immediately before the call in
the app, the C-string pointer is `[esp+4]` (no return address pushed yet).
Capture that string to obtain a replay fixture without reconstructing all
melody rules first. Startup/configuration and wave-output signatures still
need a full trace before a standalone harness is reliable.

### Phonemes, duration, and pitch

The strings passed toward speech include explicit DECtalk controls:
`[:phon arpa on] [:volume set 99]`, `[:lang he]`, `[:rate ...]`, voice profiles
using `[:name ...]` / `[:dv ...]`, and `[:index mark ...]`. This is a phoneme
and control-string path, rather than simply passing Hebrew prose to a TTS API.

| App method | Address | Vtable slot |
| --- | --- | --- |
| Calc_DT_String | 0181a9c4 | 124 |
| Dur2ms | 0183bf08 | 13c |
| GetElementDTString | 0183c1af | 140 |
| GetPitchNumber | 018444ae | 144 |
| GetPitchString | 01845e02 | 148 |

`Calc_DT_String` has metadata signature `%s%si4i4bbbbsb`. Counting explicit
arguments after self, arg1 is the phoneme string, arg2 pitch, arg3 duration.
Its formatting block appends `<` at `0181df19`, arg3 at `0181df6b`, comma at
`0181dfb0`, arg2 at `0181e002`, and `>` at `0181e047`: the emitted component
is **`phoneme<duration_ms,pitch>`**. At caller `01840bf8`, the corresponding
locals are `-3c`, `-74`, and `-6c`. The duration comes from the registered
`Dur2ms` method at `01840183`, ultimately stored in `-6c` at `018401ee`.
Pitch includes the integer global `0247d32f`, added at `0183fc4d`; its units
and full conversion are not yet established. Do not assume the number is Hz.

`GetElementDTString` also builds bracketed rest strings and index markers and
branches on named tropes including ETNACHTA/ATNACH, SILLUQ/SOF PASUK,
REVII/REVIA, TELISHA GEDOLAH, ZAKEF KATON, SHALSHELET, and ZAKEF GADOL.
The chant rules are contextual, not yet reducible to a proven one-value table.
`GetPitchString` contains note-name strings such as B, Bb, A+, A, Ab, G+;
it should not be assumed to implement the numeric synth pitch conversion.

An XML path reads `PITCHBEND` at `0225b671`, parses it through Val and integer
conversion, and passes it to `0227fd9d` at `0225b71d`, together with the XML
object and value `4c`. This is not yet a complete trace from the XML attribute
to the emitted speech pitch. KEY/AUDIOPITCHBEND handling remains to be mapped.

Follow-up handoff: Claude owns live database extraction and the Wine process.
Requested one Genesis L4 C-string capture for standalone replay; actual US004
schema, blob decoding, native startup/wave signatures, pitch units, and the
complete trope-to-contour mapping remain open. No live container changes were
made in this static pass.

### Further pitch conversion trace

`GetPitchNumber` returns a fixed-point note number: at `01845c89..01845c9f`
it multiplies the base note by 256 and adds a fractional modifier. For example,
the B branch assigns 83 at `01844cff`. The caller at `0183f908` stores this
result, then divides by 256 at `0183fd81` to obtain N.

The non-rest path computes the numeric argument ultimately sent to DECtalk as:

```text
P = integer_divide(Round(13.75 * 2 ** ((N + T - 9) / 12)), 2)
```

The exponent calculation is at `0183fdf0..0183fe7b`, multiplication at
`0183fe8c..0183fea5`, rounding at `0183fedc`, and integer division at
`0183ff21`. Wrapper `017197d1` calls RuntimePow; `0171a0c9` calls RuntimeRound.
Single-precision intermediate stores occur, so this mathematical expression
does not promise identical rounding for every fractional input. N=69, T=0
gives 220. This establishes the emitted number, without independently proving
the native synthesizer's interpretation of its units.

T sums a selection-dependent adjustment (indices 0/1: +6, 2/3: 0, 4: -6,
5: -12), a parsed UI text value obtained through getter slot d8, and global
`0247d32f` (`0183fc39..0183fc5b`). The selection comes from getter slot d0;
its association with a particular named voice still needs confirmation.

The installed `Encodings/tropedef.xml` directly supplies contextual sequences
of NOTE elements with PITCH and DURATION attributes. For example, the first
`Ashkenazic - Common Melody` / Torah definition has PITCHBEND=0,
AUDIOPITCHBEND=1, KEY="F MAJOR". Its PASHTA default context has notes
`g / 8 / UPBEAT=TRUE`, `C / 6`, `a / 8`; the AFTER="DOUBLE_PASHTA" context
has only `a / 8`. These are source melody tokens, not an observed B'reisheet
command string, nor durations already converted to milliseconds. The remaining
trace must connect context selection, XML transposition, syllable allocation,
and phoneme timing to a captured utterance.
