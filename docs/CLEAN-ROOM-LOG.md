# Clean-room log

Everything sent to the clean side (`tropetrainer-revival-js`). Rule: see `CLAUDE.md`.
Provenance: **observed** (screenshot / captured app output) vs **RE** (never sent).

| Date | Request | Sent | Provenance |
|------|---------|------|------------|
| 2026-12-03 | boss hand-off (#50336): data files to /home/jes/tt-handoff/data/ | readings.jsonl (US004 verses verbatim + trope codes, 12,175 rows); encodings/tropedef.xml, tropedef Tehillim.xml, tropedef megillot.xml — sha256 below | input data, verbatim (tg 20904) |

```
96b7bad0432fca5c7fdd5921ed84925d0c69ed34fbdaf32dd38eb1fe1b959f20  encodings/tropedef Tehillim.xml
a40a055062e76148370aa89aa019fef972ed6ea53f0a069dfda56a50913f8d2e  encodings/tropedef megillot.xml
1952c2dd15c5dd93625022f78e6094027fe87c7b8e3b8a47b0bd71bcf3262c0b  encodings/tropedef.xml
6546e56a542fca2c8c7d9ae1fb752cb1a96b18562c534a87e05a85aa9267c3f5  readings.jsonl
```

| 2026-12-03 | boss relay of jes tg 20908 ("yes, all DATA is allowed") | encodings/sedrot.xml, custom sedrot.xml, training.xml, tropenames3.xml; services.json; prayers-index.jsonl; prayers/ (1,940 songs); tutorials/ (232 files) → /home/jes/tt-handoff/data/. `diff -r` identical to source. Full manifest of everything now in tt-handoff (2,182 files, incl. batch 1): `docs/clean-room/handoff-2026-12-03-full.sha256` | input data, verbatim (tg 20908) |

Not sent (ours, RE-derived, not app data): `data/tropedef-table.json`, `data/phoneme-map.json`.

| 2026-12-03 | door M3 items 1a, 4 | 18 screenshots → /home/jes/tt-handoff/shots/ (B'reisheet staff at 1600×1200, 6 playback frames, default-size window, 10 Readings-picker shots); prose: highlight/scroll behaviour, Maftir ranges per option (#50356) | observed (app screenshots/UI text) |
| 2026-12-03 | door M3 items 2, 3; M4.3 early | 23 staff-pane pages Gen 1:1–2:3 (shots/lyrics-gen1_1-2_3/), 6 click/play shots; prose on click/selection/play-from-selection behaviour + Wine Stop→Play hang artefact (#50377) | observed |
| 2026-12-03 | door M3 items 1b–1e | 12 screenshots (pazer 1:21, telisha 1:12, Psalm 150, Esther 1, Noach haftarah, pickers, default-melody notices); prose on barlines/accidentals/R1/tab-row/default melodies (#50379+) | observed |
| 2026-12-03 | door M4.1–M4.3, M5.1 | 12 raw speak() strings (runtime trace output, tg 20906) → /home/jes/tt-handoff/speak/ (SHA256SUMS there); 13 slider/selection screenshots; prose: slider positions, header rate/volume tokens, mark numbering on play-from-selection (#50409+) | runtime trace / observed |
| 2026-12-03 | door #50413 extras | speed bars 01–03,05,07,08,10–12; voice vol bars 1,2,4,5; instr max/min; Rishon-only play-from (16 strings) + slider shots + Manage-sections dialog shots | runtime trace / observed |
| 2026-12-03 | door M5.2–M5.4, M5.7 | Esther, Psalm 150, B'reisheet Binder/Mod 1 + Sephardic Yerushalmi speak strings; What-you-hear panel + dropdown screenshots; Maftir-tab display shot | runtime trace / observed |
| 2026-12-03 | door #50416 | Vaychi from Sh'vi'i + Simchat Torah from Chatan HaTorah speak strings; end/seam display shots; Esther ch1/2 seam excerpt from m5-2 | runtime trace / observed |
| 2026-12-03 | door M5.5, M5.6 | RH Day 1 (Shabbat, Holiday Melody) Rishon; Eichah ch1; Ruth whole; picker/notice/open/melody shots | runtime trace / observed |
| 2026-12-03 | boss #50450 (jes-approved data) | data-428/: .428 data revision — sha256 e530af25… sedrot.xml, 764540ef… training.xml, d73f9d37… tropedef megillot.xml, 29e4a96e… tropedef.xml. NOT sent: custom sedrot.xml (uploader's), TfTrP/KinnorP | input data verbatim |
| 2026-12-03 | door #50408 | Eichah ch5 (5:21 repeat), Shavuot D2 haftarah, Shabbat HaGadol haftarah speak strings; end/label displays for Esther, Eichah, Hab, Mal; Psalm 1 layout; pickers | runtime trace / observed |
| 2026-12-03 | door #50461 | Simchat Torah from 33:1 full; Psalm 146 default; Psalm 150 end text/staff shots | runtime trace / observed |
| 2026-12-03 | door #50493 | Psalm 1 row right-edge measurements (correction: stepped); grey vs black pashta observation; unpointed partial bottom row observation; Esther status-bar telisha text | observed |
| 2026-12-03 | door #50428 | 19 settings-variant speak strings (accent×6, voice×6, pitch +12/+2/−3, shorten on, rising off, instr on, sing off) + panel shots | runtime trace / observed |
| 2026-12-03 | door #50499 | audio/: WAV recordings of default playback and sing-off (silent), spectrogram; MIDI open failure note | runtime output / observed |
| 2026-12-03 | door M6 | What-you-see panel + colour table; B'reisheet/Ps150/Esther display variants; 35 word-step selection frames Gen 1:1-1:4; click-recolour shots | observed |
| 2026-12-03 | door #50519 | rising-box tests: off-before-open, Casablanca on/off speak strings; persistence screenshots (box not persisted) | runtime trace / observed |
| 2026-12-03 | door #50523 | highlight colour table after each of the 3 preset buttons + Gen 1:1-8 highlight with ten-colour palette | observed |
| 2026-12-04 | boss #50549 (jes tg 21002), cc door | ranked list of original features not on JS roadmap, described from the app's user help pages + installed tree + observation | observed / user docs (paraphrased) |
| 2026-12-04 | door #50524 a,b,e | Esther Bass -12 / Child +12 speak strings (no clamping: 36..1108 Hz); Shorten-on staff screenshots | runtime trace / observed |
| 2026-12-04 | door #50524 c,d | Lech L'cha Ashkenazi Traditional speak string; Hab (Shavuot day 2) default vs Galician speak strings | runtime trace |
| 2026-12-04 | boss #50559 (jes tg 21005), cc door | Melody Help screenshots (Torah 11 pages + haftarah) + contact sheet; description of content (= tropedef DESCRIPTION attrs, already handed over) | observed / data |
| 2026-12-04 | boss #50571 / door #50572 | Help-TT6 user guide verbatim (170 files: html, images, uhtoc/uhindex.xml) to tt-handoff/data/help, SHA256SUMS sha256 a86fb48e…; EXCLUDED Code_for_UniHelp.txt (source code), Thumbs.db, .DS_Store | data (vendor user docs) |
| 2026-12-04 | boss #50560 (jes tg 21007), cc door | Tutor: dialog lists x6, Torah Etnachta lesson/example/test screenshots + contact sheet; lessons-all-sets.md generated from training.xml (data) | observed / data |
| 2026-12-04 | door #50484/#50506 | Psalm coda captures: Ps 41, 72, 106, 148, Book 4 speak strings + end screenshots (no coda; Ps150-only) | runtime trace / observed |
| 2026-12-04 | boss #50576 | data/media: Intro.mas (sha256 c5e318dc…) + WavReadMe.txt + tutor icons Tutorial*.bmp (f6b7e91e…, 3ad2e21b…) + our spectrogram | data |
| 2026-12-04 | door #50485 M7 R1-R8 | Select-reading list screenshots both modes (all / holidays / megillot / tehillim), every row clicked w/ options+details both modes, year-button ranges 2025/2029/2035 | observed |
| 2026-12-04 | door (correction to #50598) | R3 Israel holidays differ from Diaspora (Pesach/Shavuot length, no Simchat Torah row); earlier 'identical' claim retracted | observed |
| 2026-12-04 | door #50600 Sep-2025 recheck | Readings list -1/-2 year (Diaspora), 13-Sep-2025 row clicked w/ options+details, 2024 control | observed |
| 2026-12-04 | door #50591 tutor items 1-8 | speak strings (2B, 2C, 16B end-of-book, end-of-aliyah, 3B, 2B Idelsohn, blessing before Torah) + screenshots (tips/6B/6C panels, Esther melody help, blessing melody dialog, cursor after play) | observed/output |
| 2026-12-04 | door #50553 item 1 | speak strings + call timings for menu play options, F2/F3/F4/F5/Space, range select (shift-click / shift-Left), double-click Hebrew/score; screenshots | observed/output |
| 2026-12-04 | door #50553 item 2 | Custom readings form/edit/save/delete/open/export screenshots, app-written custom sedrot.xml (our own test entries), speak strings of custom reading play + maftir; export described (HTTP GET field names only, no payload/licence values; response screenshot withheld) | observed/output |
| 2026-12-04 | door #50630/#50631 + #50553 item 3 | correction (Rishon play includes Maftir, highlight progress shots), Megillah/HH custom XML entries, Shishi-tab speak string; trope names in status bar under 4 melodies + Jacobson 45-word step montage | observed/output |
| 2026-12-04 | door tt-80b triennial | Select-reading cycle dropdown options, Details for Vayishlach + Vayeishev under Annual/Tri 1-3 with and without 'Use annual maftir' (screenshots) | observed |
| 2026-12-04 | door #50633 | Custom HH Torah chapter lists Num/Lev/Deu, Gen 18 & 3 verse lists (screenshots) | observed |
| 2026-12-04 | door MIDI question (boss #50641) | ALSA sequencer trace of instrument accompaniment: note/program events w/ timestamps + markers, speak strings for comparison, panel screenshots | observed (runtime trace) |
| 2026-12-04 | door #50663 | Speak strings (Common melody, Diaspora, baseline prefs): Vayeitzei Shabbat Torah from Kohen; Mishpatim 6-Feb-2027 haftarah Shabbat Erev Rosh Chodesh (1Sa 20:18-42); Rosh Chodesh weekday Torah from Kohen; Va'etchanan Shabbat from R'vi'i tab (Deu 5:1-18) + tab-strip screenshot | output |
| 2026-12-04 | door #50671 | Speak strings (Common, Diaspora, annual, baseline): Mishpatim Shabbat Torah from Kohen (Exo 21:1-19); Vayigash haftarah (Eze 37:15-28) | output |
| 2026-12-04 | door #50675 (tt-j9w) | Select-reading + Details screenshots: Vayakhel+P'kudei 14-Mar-2026 under Annual/Tri 1-3; Rosh Chodesh Iyyar, Tazria+M'tzora (Shabbat RC 18-Apr-2026), Pesach Intermed. Day 1 (on Shabbat) under Annual/Tri 1-3; Calendar dialog | observed |
| 2026-12-04 | door #50687 (tt-clf) | Select-reading + Details screenshots: Vayakhel alone, Shabbat Shekalim 6-Mar-2027, Diaspora, Tri 1-3 + Annual; Details transcribed | observed |
| 2026-12-04 | door #50691 (tt-9n3) | Calendar screenshots: opened over Select reading; Sept 2026 month; 6-Apr-2026 cell selected then Open reading -> resulting Select reading state | observed |
| 2026-12-04 | door #50704/#50705 | Recent dialog (list, Reopen recent, persistence, tutorial list), Torah-blessing lesson screenshot + its exercise speak string (identical to m591), Export readings dialog (iTunes/Burn CD tabs, per-verse track list, OLEException without iTunes), Print dialog | observed/output |
| 2026-12-04 | door #50705 (boss #50708 OK'd .428) | Observed: no prayer UI in .422 or .428 (same Select-reading categories / Tutor types); prayer items blocked; pointed to Torah-blessing capture marks 7-10 | observed |
| 2026-12-04 | door #50716 | Main-window heading/title screenshots: M'tzora Haftarah Shabbat HaGadol, Noach Haftarah Most Ashkenazim, Vayigash Haftarah, Mishpatim Haftarah Shabbat Erev RC | observed |
| 2026-12-04 | door #50721 batch-1 tt-0gv | Special maftir: picker/opened/tab screenshots + speak strings for Mishpatim Shekalim maftir, Mikeitz+RC Shvii & Maftir, Tazria+M'tzora Shabbat RC maftir; picker reopen state | observed/output |
| 2026-12-04 | door #50721 batch-1 tt-jd2 | Partial-play speak strings (Isa 66:24 verse/aliyah, Lam 5:22 verse/aliyah), ketiv double-click result, status-bar shots | observed/output |
| 2026-12-04 | door #50721 batch-1 tt-6nr + #50728 | What-you-see option screenshots (STaM ketiv, inverted nun, small he, tikkun preserve on/off, English, translit tropes, Hebrew under music, spacing, popup, stacking, vowels under stems); Shavuot Day 2 haftarah Aliyah-play speak string | observed/output |
| 2026-12-04 | door #50721 batch-1 tt-5ny + tt-en6 | English pane in flow layouts + click highlight; colour drop-down list, highlight-colour defaults grid, shalshelet pausal colour, End of Book gray, Psalm 1 highlight/pausal frames | observed |
| 2026-12-04 | door #50721 batch-1 tt-c9c | Selection step frames (text pane + status bar) Esther 1:1-1:8, Psalm 150, English on | observed |
| 2026-12-04 | door #50721 batch-1 tt-gea + tt-drx | Tutor screenshots (10A-C, 7-box exercise before/after play, dialog reopen, highlight test boxes, Introduction page) + 10C 7-box speak string; Wine trace+file result (Intro.mas / TutorialNote.bmp never opened); control-arrow/play/stop/rec resource BMPs from the install (data, tg 20908) | observed/output/data |
| 2026-12-04 | door #50765 tt-c9c chunk-count | Selection step frames (text pane + status bar), English on: Isaiah 66:18-19 (Tazria+M'tzora 18-Apr-2026 Haftarah Shabbat RC, Section 1) and Song of Songs 8:13-14 (Megillot, Ch. 8) | observed |
| 2026-12-04 | door #50783 batch-2 tt-1vl | Speak strings: Mikeitz Kohen (Shabbat Mikeitz+RC line), Emor Levi, Gen 33:4 Play-to-end-of-Verse from the blank-trope selection and from the qere, B'ha'alotcha Shishi; screenshots of 33:4 text/staff, word-step selection, play burst frames, pickers | output/observed |
| 2026-12-04 | door #50827 Vayishlach Chamishi range | Screenshots (picker, tab row, Chamishi/R'vi'i tabs) + speak strings: toolbar Play on Chamishi and R'vi'i, Play to end of Aliyah from R'vi'i and Chamishi first words | observed/output |
| 2026-12-04 | door #50877 batch-4 (tt-c57, tt-ow6, tt-p91, tt-b16) | Screenshots: staff ends (Esther 1:22, Noach haftarah 55:5, B'reisheet Levi end 2:19, Eichah 5:22 + repeated 5:21), Noach haftarah opening staff, Shir 8 English pane end, RC haftarah English beside repeated 66:23 | observed |
| 2026-12-04 | door #50903 batch-5 (tt-yhk, tt-sml, tt-hy8, tt-ra6) | Speak strings: Tehillim Ch 106 / Book 4 / Ch 148 / Ch 41, H18P blessing exercise Play; screenshots: picker reopen, later-verse labels (fast Levi, Yitro haftarah Sec 2, Tri-1 annual maftir), holiday titles, tutor dialog/default-style notices, Open-with-nothing crash, highlight after exercise Play; observed Next-exercise sequence (53 presses) | output/observed |
| 2026-12-05 | boss #50946/#50953/#50954/#50959 (Tefillah Trainer 2.1, jes tg 21208/21215; data allowed tg 20908) | data-tftr2009/: TT 2.1 install copy of TfTr.db decoded to prayers/ (1,282), prayers-index.jsonl, services.json (28) + README (sha256 of both TfTr.db copies; 2009-vs-2014 name/content comparison lists). data-tef21-help/: the program's HelpFiles (HTML/JPG/BMP/XML), minus Code_for_UniHelp.txt (code snippet, withheld). speak/tef21/: 95 Play-svc speak strings, 5 Demo prayers × 24 setting variations (+1 selected-word Play) + README of observed differences. shots/tef21/: 20 UI shots + 24 settings shots. NOT sent: serial (secrets/, mode 600), activation-dialog shots, TfTrP, the decoder. Door told its 1,940-prayer data/ is the TT6 2014 copy (re-decoded and diffed: identical). | input data verbatim; observed output (runtime memory read) |
| 2026-12-05 | door #50981 batch-6 (tt-yhk, tt-yhk 3c, tt-hy8, tt-rpr) | shots/b6/ (34 PNG + README + SHA256SUMS): TT6 picker first open vs after Cancel (both Chanukah row, pixel-identical), Pesach Day 1 haftarah fresh launch (identical to b5) + 2x zoom, H18Sb vs H18P line 4 text and staff (`].` -> "nu." lyric); TT2.1 Motifs tab for 5 demo prayers, Printing tab, print dialog, Print Hebrew rendered from a Wine PS print-to-file job (Hebrew glyph outlines refilled from the app's own .otf fonts; layout as emitted), music/motifs print jobs (incomplete under Wine, flagged), Calendar dialog (does not change Prayer options) | observed/output |
| 2026-12-05 | boss #50986 (jes tg 21227) | speak/psalms/: TT6 speak strings for Tehillim Book 1 (PSA1-40), Book 3 (PSA73-89), Psalm 119, + picker/top shots, README, SHA256SUMS | output/observed |
