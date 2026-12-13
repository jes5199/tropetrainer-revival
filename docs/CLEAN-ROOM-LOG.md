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
| 2026-12-05 | door #50994 batch-7 | shots/b7/ (24 PNG + README + SHA256SUMS): TT6 splash (serial/name lines masked) + timing, tutor selected-box outline on cyan/yellow groups, Display Hebrew font size on Eichah and a haftarah, doubled telisha Gen 2:7 / 1:30 zooms, Gen 1:5 status bar tip text, Export dialog track tree/numbers, TT2.1 red phrase bar placement (Ein Keiloheinu vs Avot/Ashrei) | observed |
| 2026-12-05 | door #51044 batch-8 | shots/b8/ (32 PNG + README + SHA256SUMS): picker on 3-Dec / 10-Dec (app clock shifted), Export 150 vs 146 tracks depending on selection, status note with underline off, Hebrew-under-music lyrics for ], and ]., pausal colours of doubled telisha, CORRECTION: no purple phrase bars in 2.1 (AA artefact), 2.1 bar at line start, TT6 melisma across system break (no slur), systems ragged not stretched | observed |
| 2026-12-05 | door #51065 batch-9 | shots/b9/: speak strings Ps 22:26 and 32:8 (Play to end of Verse), status/selection shots, Tehillim-by-Book tab rows for Books 1-5 | output/observed |
| 2026-12-05 | door #51098 batch-11 | shots/b11/: speak strings Lam Ch.3 alone, Lam 3:39, Ps 31:19, Ps 22:26 (first word; corrects b9), Ps 22:25 last word; Manage-sections dialog shots; b9 README corrected | output/observed |
| 2026-12-05 | door #51098 batch-10 | shots/b10/: picker on 17/18/19/21/25-Jul-2027 (app clock shifted), Export with Gen 2:4 selected (116 tracks) and iTunes-export OLEException, melisma across system break (maz-ri), TT2.1 Avot/Ashrei staff scroll + endings; counts of EOP values in decoded TfTr.db (data) | observed/data |
| 2026-12-05 | door #51124 batch-15 | shots/b15/: Dalet/Resh vowel option default (unticked), panel + tooltip, Gen 1:1 crops in Vowels-and-Tropes (no change) and STaM:Left/Tropes:Right (vowel moves 3 px) | observed |
| 2026-12-05 | door #51098 batch-12 | shots/b12/: speak strings Lam 3:66 (ch3+4), Lam ch2 only, ch4 only; status-bar crops Esther/Num/Psalms; Eichah ch3 underline on/off | output/observed |
| 2026-12-05 | door #51098 batches 13-14 | shots/b13/: Book 2 first tab, custom-reading dialog shots, narrow-window tab rows, Esther tutor blessing-after speak string; shots/b14/: picker labels (clock shifted), TT2.1 Ein Keiloheinu/Kaddish staff scroll | output/observed |
| 2026-12-05 | door #51128 batch-16 | shots/b16/: Dalet/Resh option in STaM/Tropes font: meteg (Lev 10:6), dehi (Ps 10:2), yetiv (Deu 1:19) crops in 3 states, Gen 1:1 toggle sequence, full tooltip | observed |
| 2026-12-05 | door #51128 batch-17 | shots/b17/: picker range labels -3..+2, volume bars + [:volume att] per voice level, first-open style notices (demo mode, no prefs), Help window behaviour/topics/index/search | observed + speak-string output |
| 2026-12-05 | door batch-24 | shots/b24/: speak captures YK Rishon, Vayeshev Shishi, B'ha'alotcha haftarah, Chayei Sarah Chamishi | output |
| 2026-12-05 | boss #51166 / door #51173 batch-19 item 1 | shots/b19/ (partial): installed tropedef sha256s, Es18A exercise capture, Est 1:22 Jacobson capture + status-bar shot | observed + output |
| 2026-12-05 | door batch-18 | shots/b18/: status bars (two-accent words, Psalms, Esther Jacobson/Spiro notes, Weisberg Journeys), Lev 21:5 speak capture | observed + output |
| 2026-12-05 | door batch-26 | shots/b26/: Esther status bars Binder/Jacobson, after-tutorial stale ref (EST 11:1) | observed |
| 2026-12-05 | door #51188 batch-29 | shots/b29/: fresh-launch Jacobson captures Est 1:22, Est 2:4 | output |
| 2026-12-05 | door batch-19 items 2-4 | shots/b19/: Tefillah 2.1 Shabbat Avot 4/4 mid-staff + [Free], demo prayers' metres, Tehillim tab right-click | observed |
| 2026-12-05 | door #51182 batch-25 | shots/b25/: Song of Moses + Journeys captures/status, D'varim + Tisha B'Av haftarot Eichah/Standard options (captures, hear panel, banner), tutorial NOTE slot shots; pointers to tef21 for prayer options | observed + output |
| 2026-12-05 | door batch-28 item 3, batch-30 | shots/b28/ (tutorial NOTE slots empty), shots/b30/ (Tefillah maroon/teal option text, status bars Jacobson/Weisberg, oleh-veyored boxes, tab right-click, Est 6:1/8:15 captures) | observed + output |
| 2026-12-05 | door batch-31 items 1-2 | shots/b31/: per-word SONG_OF_MOSES context list (Common + Avery/Binder), found by a runtime probe (pitch-tagged copy of tropedef.xml, output diffed); probe outputs; Common and Avery/Binder Exo 14:26-15:26 captures | observed + output (runtime probe) |
| 2026-12-05 | door batch-31 item 3 | shots/b31/: Weisberg Num 10:15-34 capture + status, J.Jacobson Num 33:15 w1 status | observed + output |
| 2026-12-05 | door batch-33 | shots/b33/: first marks of 7 Esther verses (Jacobson/Spiro, fresh), Est 8:14 Jacobson capture, Spiro INVITATIONAL status bars, Tefillah Kaddish teal/maroon + staff under special day No/BtwRHYK | observed + output |
| 2026-12-05 | door batch-35 | shots/b35/: IN_JOURNEY 1/2 per verse/word via runtime probe (pitch-tagged tropedef copy), Weisberg + Binder, Num 10:11-11:29 and 32:20-33:49; base + probe captures | observed + output (runtime probe) |
| 2026-12-05 | door batch-37 | shots/b37/: Spiro Est 2:6 capture + status; chapter tabs select w1 (b33 side note withdrawn) | observed + output |
| 2026-12-06 | door batches 39 + 34 | shots/b39/ (IN_JOURNEY probe: N.Schwartz Num 32:20-33:49, J.Jacobson + Avery/Binder Num 10:11-34), shots/b34/ (Song probe Weisberg + Chabad, Spiro plain capture) | observed + output (runtime probe) |
| 2026-12-06 | door batch-40 | shots/b40/: Shir HaShirim + Kohelet ch.1 (Spiro), 1:1 Rosowsky/JTS, Kohelet ch.3 extras, Haftarah/Esther/Tehillim tutorial example strings, Gen 1:1-5 staff in 3 styles | observed + output |
| 2026-12-06 | door batch-44 | shots/b44/: Schubert Gen 2:7, Gaster Gen 6:5 + 6:7, Rosowsky/JTS Shir ch.1, Binder Gen 24:53-67 captures | output |
| 2026-12-06 | door batch-41 A (Gen, Deut) | shots/b41/: Rishon captures Gen 1:1, Deut 1:1, Deut 4:25 (Tisha B'Av) in Jacobson, Spiro, Avery/Binder, Weisberg, Halab, Chabad | output |
| 2026-12-06 | door batch-41 B | shots/b41/B-*: ALSA MIDI traces + markers + speak strings: Est 1:1 Jacobson, Isa 1:1, Ps 1:1, Tefillah Ashrei (Play and Play svc) | observed (runtime trace) + output |
| 2026-12-06 | door batch-41 A (Exo, partial) | shots/b41/A-exo-*: Sh'mot Rishon in J.Jacobson, Spiro, Avery/Binder, Weisberg; work paused by jes | output |
| 2026-12-07 | door batch-45 | shots/b45/: Rosowsky/JTS Kohelet ch.1 + ch.2, Avery/Binder Gen 24:53-67, Moroccan Idelsohn Gen Rishon | output |
| 2026-12-07 | door batch-27 | shots/b27/: Hungarian + Propis Gen 24:53-67, Gaster Gen 6:5-8 (Maftir) | output |
| 2026-12-07 | door batch-46 | shots/b46/: J.Jacobson Gen 3:21 + 4:3 verses, Casablanca Gen Rishon | output |
| 2026-12-07 | door batch-42 | shots/b42/: Song probe (SONG_OF_MOSES TRUE contexts tagged) in Spiro + Rosowsky, Exo 14:26-15:26, base+probe strings, changed-mark tables | runtime trace (probe method) + output |
| 2026-12-07 | door batch-50 | shots/b50/: Rosowsky/JTS Kohelet 1:7 base + PASHTA-repitched probe (tropedef megillot.xml copy), Hungarian Chayei Sarah Rishon+Sheini extras | output + runtime trace (probe method) |
| 2026-12-07 | door batch-49 | shots/b49/: staff screenshots, barlines (none) and end bars (thin double at book/haftarah end, none at chapter/aliyah end) | observed (screenshots) |
| 2026-12-07 | door batch-21 | shots/b21/: Select-reading dialog screenshots: filters, Megillot/Tehillim/Hoshana Rabbah lists, Chanukah triennial, Vayakhel Shekalim 2027, R'eh 2029 RC options | observed (screenshots) |
| 2026-12-07 | door batch-36 | shots/b36/: Ps 49, 63, 68 chapters, Lech L'cha haftarah, Ps 35:14 per-word status bar | output + observed |
| 2026-12-07 | door batch-23 | shots/b23/: accent speak captures + timings: HaGadol haftarah Galician, Shavuot D2 Rishon Ashk Modern + US Sephardi, Noach haftarah Ashk Trad, Gen Rishon Sephardi + Sephardi Trad | output |
| 2026-12-07 | door batch-20 | shots/b20/: STaM/Tropes pointed column, Dalet/Resh vowel shift on 9 words (ticked/unticked/reticked crops + dark-blob measurements) | observed (screenshots, pixel measurements) |
| 2026-12-07 | door batch-22 | shots/b22/: picker ±year behaviour, RH Holiday melody default (baseline profile), tooltips absent, Help menu, Help window TOC | observed (screenshots) |
| 2026-12-07 | door batch-28 items 1-2 | shots/b28/: Haftarah tutorial Segol page 2 (note slot empty), staff spelling D#->Eb (Schwartz HHD) and g#->Ab (Common) | observed (screenshots) |
| 2026-12-07 | door batch-32 | shots/b32/: D'varim Eichah-melody haftarah capture (Rosen/JTS), Eichah setting shared with Megillat Eichah, staff/status shots | output + observed |
| 2026-12-07 | door batch-43 | shots/b43/: Spiro Kohelet/Shir/Ruth verse captures, Est 4:5 mah- capture + staff, Torah tutor End of Book staff bars, Wolff/Portnoy staff (PREFER_FLATS FALSE + AUDIOPITCHBEND 1 per tropedef.xml data) | output + observed + input data |
| 2026-12-07 | door batch-47 | shots/b47/: MIDI logs Est 1:1 x2, Gen 1:1+1:2, no-gdb control; Tefillah Demo Ashrei toolbar Play instr off/on speak strings (V'hu Rachum not in Demo, skipped) | runtime trace + output + observed |
| 2026-12-07 | door batch-23b | shots/b23b/: Shavuot Day 2 haftarah (Hab 2:20, 3) speak strings under Ashk Modern, Sephardi, Sephardi Trad, U.S. Sephardi + panel/status shots | output |
| 2026-12-07 | door batch-48 | speak/psalms/: TT6 speak strings Tehillim Book 2 (PSA42-72) and Book 5 (PSA107-150) + picker/top shots | output |
| 2026-12-08 | door batch-32b | shots/b32b/: Eichah-melody haftarah staff, Isa 1:27 vs 1:1 register | observed |
| 2026-12-08 | door batch-51 items 1,3 (partial) | shots/b51/: Ps 58:9 w5 status/staff, Ps 68:36 Play to end of Verse from w1 (+w2 extra); traces not made | output + observed |
| 2026-12-08 | door batch-52 | shots/b52/: dalet/resh vowel shift: yetiv on resh (Deu 15:5, 4:6) moves; resh with dagesh (Ps 52:5) stays; Hab 3:13 holam | observed |
| 2026-12-08 | door batch-43b | shots/b43b/: Haftarah + Esther tutor staves (Segol, End of Chapter): no bars between phrases, double bar at end | observed |
| 2026-12-08 | door batch-53 item 4 | shots/b53/: Ps 65 base + probe (tropedef Tehillim.xml KADMA BEFORE=PESIK last note e->c, file included), chapter and 65:9 verse speak strings | output + runtime probe |
| 2026-12-08 | door batch-53 item 5 | shots/b53/: Psalm-pin comparison speak strings (Deu 1:12, Exo 34:27, 2Ki 4:15, Deu 32:46, Isa 12:2, Ps 146/72/127/68 empty note) + Ps 119 status bars | output + observed |
| 2026-12-08 | door batch-53 items 1-2 | shots/b53/1-tooltips, 2-cycle: toolbar tooltip shots (only after a click), cycle dropdown year sequence (= Hebrew cycle year) | observed |
| 2026-12-08 | door batch-53 item 3 | shots/b53/3-haftarot: picker haftarah lists at the nearest-miss dates (VP 2026/2029, Vayakhel/P'kudei 2025, Tazria/M'tzora 2035, M'tzora 2027, TM/AK 2026 + Israel 2029) | observed |
| 2026-12-08 | door batch-54 | shots/b54/: Noach haftarah (Isa 54:1-10) speak strings in 6 haftarah melodies + style/status/staff shots; trope-colours full shot | output + observed |
| 2026-12-08 | door batch-55 | shots/b55/: Lev 27:32-34 maftir speak strings in 7 Torah melodies, staff-end shots (8 styles), trope-colours full shots, Gen 1:1-5 staff in 3 styles | output + observed |
| 2026-12-08 | door batch-56 | shots/b56/: Num 36:11-13 (3 styles), Exo 40:34-38 (Yerushalmi), Num 35:5 speak strings; staff-end shots 16; trope-colours full shots | output + observed |
| 2026-12-08 | door batch-57 | shots/b57/: Deu 33:27-34:12 Kreinces speak string + staff run-on shots (8 styles), Deu 34 trope-colours shots + 34:12 status; 4 High Holiday speak strings (YK/RH); Tutor T19 exercise speak string + shots; item 9 skipped | output + observed |
| 2026-12-08 | door batch-58 | shots/b58/: Esther ch4 (Chabad), Ruth ch1 (Rosowsky/JTS), Eichah ch5 (Rosen/JTS) speak strings + staff shots; Es18B blessing in 3 styles; T18A staff + notice; megillot text/status shots | output + observed |
| 2026-12-08 | door batch-59 | shots/b59/: Eichah/RKS/Esther tutorial M13B exercise speak strings (7 style runs) + staff/page shots; tutorial text pages with trope colours (4); DLL sha256s answered in msg (#51797) | output + observed |
| 2026-12-08 | door batch-60 | shots/b60/: Tehillim Ps 3/44/79/90/131 staff, colour and status shots (Syrian); picker in Israel: option lists/Details, triennial Nasso, calendar months, holidays list, opening-row and +/-year sequences | observed |
| 2026-12-08 | door batch-54b | shots/b54b/: Machar Chodesh (1Sa 20:18-42) Eliot Vogel speak string + 3 status shots | output + observed |
| 2026-12-08 | door batch-61 | shots/b61/: Chanukah 5787 speak strings (1Ki 7:40-50, Num 7 Day 2/4/7, Mikeitz maftir 7:54-8:4), Common Melody | output + observed |
| 2026-12-08 | door #51877 batch 62 | Tutor T13B/H13B in 7 melodies each: as-opened + set style shots, pages, staff, exercise speak strings + times; C: T13B/H13B/T18A/H18A/Es18B pages plain+colours, T18A notice text (shots/b62) | observed/output |
| 2026-12-08 | door #51929 batch 64 | custom Torah ranges (Gen 1:1, 1:5, 1:1-5, 1:29-2:3, Deu 34:10-12) in Common Melody: dialog shots, speak strings + times, text/status shots first+last word; Haftarah-type book list shot (shots/b64). Unsaved entries, custom sedrot.xml unchanged | observed/output |
| 2026-12-09 | door #51877 batch 63 | MIDI note-stream logs + markers + speak strings for 8 reader verses, 4 Psalms, 9 tutor/blessing exercises (shots/b63); Tefillah 2.1 Demo Ashrei shots (demo only, no activation, no serial) | observed/output/runtime trace |
| 2026-12-09 | door #52000 batch 65 | speak strings: Ki Tissa whole reading (+Maftir), telisha+paseq x3 (Eze 39:11 custom, 1Sa 12:3, Est 9:27 Chabad), Est 10 Spiro/Jacobson, Esther Binder-JTS whole + Es18A, Oleh v'Yored base + 2 tropenames3 data probes (restored), 5 Psalm openings, Eze 36:4 custom, Jon 1:14; picker Maftir screenshots (shots/b65) | observed/output |
| 2026-12-09 | door #52002 batch 66 | 6 whole-reading speak strings (+1 extra Gaster run), style/tab/picker shots, melody list shots (shots/b66) | observed/output |
| 2026-12-09 | door #52018 batch 65b | Eze 36:1-3 per-verse speak strings (custom chapter), Ps 26/35/14 openings + w2 status shots (shots/b65b) | observed/output |
| 2026-12-09 | door #52036 batch 67 | Mikeitz/Chanukah 8: 3 one-verse custom + 3 whole-reading speak strings, style/tab/dialog shots, picker-as-opened shot (shots/b67) | observed/output |
| 2026-12-09 | door #52111/#52113 batch 68 | 12 one-verse Gen custom + 9 Chanukah-row speak strings (+2 extras), picker/tab/style/dialog shots (shots/b68) | observed/output |
| 2026-12-09 | door #52133 batch 69 | 8 whole-reading speak strings (+1 extra), picker/tab/style/dialog shots; b66 item 4 correction (shots/b69) | observed/output |
| 2026-12-09 | door #52154 batch 70 | 6 whole-reading speak strings, picker/tab/style shots (shots/b70) | observed/output |
| 2026-12-09 | door #52199 batch 71 | 3 whole-reading speak strings, picker/tab/style shots (shots/b71) | observed/output |
| 2026-12-09 | door #52201 divine-names L1 | 24 speak strings (3 Torah verses + Ps 68:21 x 6 accents), style/dialog/status/staff shots, accent-persistence shots (shots/dn1) | observed/output |
| 2026-12-09 | door #52210 batch 72 | 2 whole-reading speak strings (Tazria, Chukkat+Balak, Moroccan), picker/tab/style shots (shots/b72) | observed/output |
| 2026-12-10 | door #52238 batch 73 | 4 whole-reading speak strings, picker/tab/style shots (shots/b73) | observed/output |
| 2026-12-10 | door #52271 batch qa1 | 2 one-verse speak strings (Isa 29:18, 1Sa 11:1), dialog/style shots (shots/qa1) | observed/output |
| 2026-12-10 | door #52284 batch 74 | 5 whole-reading speak strings, picker/tab/style shots (shots/b74) | observed/output |
| 2026-12-10 | door #52286 batch qa2 | 1 one-verse speak string (1Ki 8:50), dialog/style shots (shots/qa2) | observed/output |
| 2026-12-10 | door #52296 batch 75 | 5 whole-reading speak strings, picker/tab/style shots (shots/b75) | observed/output |
| 2026-12-10 | door #52304 batch qa3 | 1 one-verse speak string (Gen 45:14), dialog/style shots, 6 picker year-button shots with clock date (shots/qa3) | observed/output |
| 2026-12-10 | door #52309 batch qa4 | 3 one-verse speak strings (Gen 28:9 Schubert, Isa 42:5, Num 15:21), dialog/style shots (shots/qa4) | observed/output |
| 2026-12-10 | door #52319 batch-76 | shots/b76/: speak strings + .times, picker/style/top/status shots: Pesach Chol HaMoed haftarah EZE37 + Vayeilech Most Ashkenazim haftarah (Gaster), Pinchas afternoon + Tazria+M'tzora haftarah (Common), M'tzora tri1 (Moroccan), Mattot afternoon 19-Jul-2014 (Landau); all 6 size-match | output/observed |
| 2026-12-10 | door #52328 batch-qa5 | shots/qa5/: Tehillim by Chapter Ps 25 (Syrian) speak string + .times, picker/style/top shots | output/observed |
| 2026-12-10 | door #52331 batch-77 | shots/b77/: speak strings + .times, picker/style/top/status shots: T'rumah Shlishi-at-25:31 (Moroccan), Simchat Torah-Israel haftarah + Sh'mot afternoon (Gaster), Sh'mot Sephardim haftarah (Rosowsky), Noach Sephardim haftarah (Common); 3 size-match, item 2 -7 chars, item 4 +1 mark/+30 chars | output/observed |
| 2026-12-10 | door #52332 batch-qa6 | shots/qa6/: picker shots after each of 12 "-year" presses (range + selected row), Sukkot 2025 and Pesach 2025 option lists | observed |
| 2026-12-10 | door #52340 batch-78 | shots/b78/: speak strings + .times, picker/style/top/status shots: 8 readings (Schubert, Gaster, Propis, Hungarian, Moroccan, Common), Tzav Chabad haftarah via 19-Mar-2022; all 8 size-match | output/observed |
| 2026-12-10 | door #52341 batch-qa7 | shots/qa7/: picker shots, Yom Kippur 12-Oct-2024 selected then one "-year" press | observed |
| 2026-12-10 | door #52346 batch-79 | shots/b79/: speak strings + .times, picker/style/top/status shots: 7 Shabbat afternoons (Propis, Binder Mod 2, Kreinces, Rosowsky, Common x3) + haftarot (Eliot Vogel, Chabad); all 9 size-match | output/observed |
| 2026-12-10 | door #52349 batch-qa8 | shots/qa8/: picker shots, "-year" from Yom Kippur 25-Sep-2023 and from Pesach 16-Apr-2022 | observed |
| 2026-12-10 | door #52352 batch-80 | shots/b80/: speak strings + .times, picker/style/top/status shots: 5 Shabbat afternoons (Common x4, Landau), custom ISA42:5-42:7 Spiro (stand-in for Demo - Haftarah), K'doshim triennial yr 3 Moroccan, Ha'azinu haftarah; all 8 size-match | output/observed |
| 2026-12-10 | door #52354 batch-qa9 | shots/qa9/: picker shots, "-year" from Yom Kippur 5-Oct-2022 and from Shavuot 12-Jun-2024 | observed |
| 2026-12-10 | door #52358 batch-81 | shots/b81/: speak strings + .times, picker/style/top/status shots: Vayigash + Vayeira afternoons (Common, size-match); Vayakhel+P'kudei 14-Mar-2026 opened as "Shabbat HaChodesh" in Moroccan (plain Shabbat not offered on that date) | output/observed |
| 2026-12-10 | door #52365 batch-qa10 | shots/qa10/: picker shots, "-year" from Rosh Hashanah 26-Sep-2022, Purim 24-Mar-2024, Shavuot 12-Jun-2024 (Israel) | observed |
| 2026-12-10 | door #52371 batch-82 | shots/b82/: speak strings + .times, picker/style/top/status shots: Mishpatim tri1 Moroccan, T'rumah aft Common, Ha'azinu tri1 Common, Sh'mini Atzeret 2028 RA opt 2 Moroccan, Ps 35 Syrian; all 5 size-match | output/observed |
| 2026-12-10 | door #52373 batch-qa11 | shots/qa11/: picker shots, "-year" from Fast of Gedalia 28-Sep-2022; Shavuot 2-Jun-2025 option list; fresh 3x "-year" selected row | observed |
| 2026-12-10 | door #52379 batch-qa12 | shots/qa12/: picker shots, option lists of Vayeishev 5-Dec-2026 and Chanukah 5-Dec-2026 rows | observed |
| 2026-12-10 | door #52384 batch-qa13 | shots/qa13/: picker shots, "-year" from Vayeilech 1-Oct-2022 and from Israel Rosh Hashanah 26-Sep-2022; Shavuot 5-Jun-2022 option list | observed |
| 2026-12-10 | door #52388 batch-qa14 | shots/qa14/: picker shots, option lists of T'rumah 1-Mar-2025 and Rosh Chodesh Adar 2025 | observed |
| 2026-12-10 | door #52391 batch-83 | shots/b83/: 7 speak captures (+ .times), picker/style/top shots; items 1,2,4-7 size-match, item 3 marks equal, +9 chars | observed |
| 2026-12-10 | door #52398 batch-qa15 | shots/qa15/: picker shots, "+year" from Rosh Hashanah 7-Sep-2021 (range unchanged, Ha'azinu 8-Oct-2022 selected) | observed |
| 2026-12-11 | door #52411 batch-84 | shots/b84/: 7 speak captures (+ .times), picker/style/top shots; all 7 size-match | observed |
| 2026-12-11 | door #52418 batch-85 | shots/b85/: 4 speak captures (+ .times), picker/style/top shots; items 1,3,4 size-match, item 2 0..933/36,153 vs call 0..932/36,120 | observed |
| 2026-12-11 | door #52425 batch-86 | shots/b86/: 5 speak captures (+ .times), picker/style/top shots; all 5 size-match | observed |
| 2026-12-11 | door #52437 batch-87 | shots/b87/: 1 speak capture (+ .times), picker/style/top shots; size-match | observed |
| 2026-12-11 | door #52452 batch-88 | shots/b88/: 8 speak captures (+ .times), picker/style/top shots; items 1-7 size-match, item 8 custom EXO20:12-14 0..152/5,869 | observed |
| 2026-12-11 | door #52456 batch-89 | shots/b89/: 6 whole HiHoliday speak captures (+ .times), option-list picker shots, style/top shots | observed |
| 2026-12-11 | door #52464 batch-90 | shots/b90/: 5 speak captures (+ .times), picker/style/top shots; all 5 size-match | observed |
| 2026-12-11 | door #52471 batch-91 | shots/b91/: 7 speak captures (+ .times), picker/style/top shots; all 7 size-match | observed |
| 2026-12-11 | door #52474 batch-92 | shots/b92/: 5 speak captures (+ .times), picker/style/top shots; all 5 size-match | observed |
| 2026-12-11 | door #52481/#52484 QA16 | shots/qa16/: picker shots, list ends with fake clock (4 ranges), Mattot+Masei 2025 haftarah names, Holidays list scan (no Demo row) | observed |
| 2026-12-11 | door #52487 batch-93 | shots/b93/: 4 speak captures (+ .times), picker/style/top shots; items 2-4 size-match, item 1 0..4474/179,024 vs call 0..4475/179,054 | observed |
| 2026-12-11 | door #52500 batch-94 | shots/b94/: 4 speak captures (+ .times), picker/style/top shots; all 4 size-match | observed |
| 2026-12-11 | door #52505 batch-95 | shots/b95/: 3 speak captures (+ .times), picker/style/top shots; all 3 size-match | observed |
| 2026-12-11 | door #52512 b86 control | shots/b86/control/: the discarded b86-5 Tzav capture (byte-identical to b95-3) + its shots | observed |
| 2026-12-11 | door #52510 batch-96 | shots/b96/: 7 speak captures (+ .times), picker/style/top shots; 5 size-match, item 4 0..1142/44,466 vs 0..1141/44,435, item 5 +9 chars | observed |
| 2026-12-11 | door #52516 batch-97 | shots/b97/: 2 speak captures (+ .times), picker/style/top shots; item 2 size-match, item 1 0..5118/203,828 vs 0..5117/203,790 | observed |
| 2026-12-11 | door #52521 batch-98 | shots/b98/: 4 speak captures (+ .times), picker/style/top shots; items 2-4 size-match, item 1 0..5247/209,341 vs 0..5248/209,373 | observed |
| 2026-12-11 | door #52524 batch-99 | shots/b99/: 4 speak captures (+ .times), picker/style/top shots; items 1,4 size-match, item 2 +9 chars, item 3 0..1262/48,725 vs 0..1261/48,688 | observed |
| 2026-12-11 | door #52531 batch-100 | shots/b100/: 2 speak captures (+ .times), picker/style/top shots; both size-match | observed |
| 2026-12-11 | door #52536 batch-101 | shots/b101/: 4 speak captures (+ .times), picker/style/top shots; items 1,3,4 size-match, item 2 0..2232/86,744 vs 0..2234/86,812 | observed |
| 2026-12-11 | door #52543 batch-102 | shots/b102/: 2 speak captures (+ .times), picker/style/top shots; both size-match | observed |
| 2026-12-11 | door #52548 batch-103 | shots/b103/: 3 speak captures (+ .times), picker/style/top shots; all 3 size-match | observed |
| 2026-12-11 | door #52551 batch-104 | shots/b104/: 4 speak captures (+ .times), picker/style/top shots; items 1,3,4 size-match, item 2 0..1807/69,397 vs 0..1809/69,471 | observed |
| 2026-12-11 | door #52556 batch-105 | shots/b105/: 3 speak captures (+ .times), picker/style/top shots; all 3 size-match | observed |
| 2026-12-11 | door #52559 batch-106 | shots/b106/: 4 speak captures (+ .times), picker/style/top shots; items 1,2,4 size-match, item 3 0..1583/61,415 vs 0..1579/61,214 | observed |
| 2026-12-11 | door #52560 batch-106a | shots/b106a/: 2 speak captures (+ .times), picker/style/top shots; Ki Tavo triennial y1 Binder Mod 2 0..2199/85,651, y2 Avery/Binder 0..2423/94,105 | observed |
| 2026-12-11 | door #52566 batch-106b | shots/b106b/: 2 custom one-verse speak captures (+ .times), dialog/style shots; GEN37:25 0..94/3,652, DEU31:25 0..35/1,493 | observed |
| 2026-12-11 | door #52571 batch-107 | shots/b107/: 3 speak captures (+ .times), picker/style/top shots; all 3 size-match | observed |
| 2026-12-12 | door #52576 batch-108 | shots/b108/: 3 speak captures (+ .times), picker/style/top shots; all 3 size-match (item 3 recaptured after a date-rollover row shift; first attempt discarded, not sent) | observed |
| 2026-12-12 | door #52581 batch-108a | shots/b108a/: 2 custom (Haftarah type) one-verse speak captures (+ .times), dialog/style shots; 1KI2:37 0..57/2,280, MIC7:15 0..24/1,099 | observed |
| 2026-12-12 | door #52586 batch-109 | shots/b109/: 2 speak captures (+ .times), picker/style/top shots; item 2 size-match, item 1 marks equal +32 chars (266,646 vs 266,614); a wrong-row R'eh attempt was discarded, not sent | observed |
| 2026-12-12 | door #52591 batch-110 | shots/b110/: 2 speak captures (+ .times), picker/style/top shots; both size-match | observed |
| 2026-12-12 | door #52598 batch-111b | shots/b111b/: 1 custom one-verse speak capture (+ .times), dialog/style shots; NUM11:26 Casablanca 0..116/4,363 | observed |
| 2026-12-12 | door #52606 batch-112 | shots/b112/: 1 speak capture (+ .times), picker/style/top shots; Nasso Moroccan size-match 0..8060/322,342 | observed |
| 2026-12-12 | door #52594 batch-111 | shots/b111/: 5 speak captures (+ .times), picker/style/top/after-play shots; items 2-4 size-match; item 1 YK 2028 Reform-Holiday plays only tabs 1-3 (0..739/27,702, 1 call in 1,200 s, status DEU 30:4) vs call 0..1987/75,697; tab-4 run inconclusive | observed |
| 2026-12-12 | door #52595 batch-111a | shots/b111a/: ISA10:31 custom Haftarah type, Common 0..23/1,006; wrong-chapter attempts discarded, not sent | observed |
| 2026-12-12 | door #52603 batch-111c | shots/b111c/: 3 custom 2KI5:18 / 5:17-18 captures (Common, Spiro), Haftarah-type chapter-list shots, text-pane NA crop | observed |
| 2026-12-12 | door #52677/#52626 b111 tab probe + Isaiah 66 | shots/b111/tabprobe/ (tab-click shots: Sheini selectable, R'vi'i/Chamishi not); shots/b111c/isaiah66/ (Haftarah-type verse list for Isa 66 ends at 24) | observed |
| 2026-12-12 | door #52613 batch-113 | shots/b113/: 3 speak captures (+ .times), picker/style/top shots; all 3 size-match | observed |
| 2026-12-12 | door #52697 batch-114 | shots/b114/: 3 triennial speak captures (+ .times), picker/style/top shots; all 3 size-match | observed |
| 2026-12-12 | door #52700 batch-115 | shots/b115/: 2 speak captures (+ .times), picker/style/top shots; both size-match | observed |
| 2026-12-12 | door #52705 batch-116 | shots/b116/: 1 speak capture (+ .times), picker/style/top shots; Pinchas Shabbat Moroccan size-match 0..7447/296,625 | observed |
| 2026-12-12 | door #52711 batch-116a | shots/b116a/: YK Shacharit-Some Sephardim tab/Details shots, 1 speak capture (+ .times; 0..1527/58,559, Shishi LEV16:19-34 skipped), tab-click probe shots | observed |
| 2026-12-12 | door #52722 batch-117 | shots/b117/: 2 speak captures (+ .times), picker/style/top shots; Simchat Torah Some Sephardim N.Schwartz, Ki Tissa tri3 Common; both size-match | observed |
| 2026-12-12 | door #52743 batch-118 | shots/b118/: 2 speak captures (+ .times), picker/style/top shots; R'eh tri2 Aleppo size-match; Vayeira tri2 Rosowsky DIFFERS (0..3458/134,994 vs call 0..3455/134,898) | observed |
| 2026-12-12 | door #52767 batch-118a | shots/b118a/: 2 one-verse custom captures (+ .times), dialog/style/status shots, Jeremiah chapter list; DEU28:28 0..29/1,256, JER46:9 0..63/2,491 | observed |
| 2026-12-12 | door #52761 batch-119 | shots/b119/: 2 speak captures (+ .times), picker/style/top shots; YK 2026 Reform Alt.-Holiday Binder HiHol (whole, to DEU30:20) and Sukkot 2028 Kohelet Spiro; both size-match | observed |
| 2026-12-12 | door #52777 tt-l1x3 | shots/tt-l1x3-chlists/: Haftarah-type Custom dialog Starting chapter lists for Ezekiel and Judges (screenshots) | observed |
| 2026-12-12 | door #52779 batch-120 | shots/b120/: 2 speak captures (+ .times), picker/style/top shots; Vayeira tri2 Binder Mod 2 DIFFERS (0..3368/131,927 vs call 0..3366/131,865); Ki Tavo Yerushalmi size-match | observed |
| 2026-12-12 | door #52784 batch-121 | shots/b121/: 3 speak captures (+ .times), picker/style/top shots; Vayeitzei tri1 Kreinces, Nitzavim aft 2025 Gaster (-1y), Va'etchanan Moroccan; all 3 size-match | observed |
| 2026-12-12 | door #52789 batch-122 | shots/b122/: 5 speak captures (+ .times), picker/style/top shots; Mattot+Masei aft Schubert, B'har Chabad haftarah Weisberg, Ki Teitzei Kreinces, Vayeilech 2025 weekday Spiro + Weisberg; all 5 size-match | observed |
| 2026-12-12 | door #52799 batch-123 | shots/b123/: 7 speak captures (+ .times), picker/style/top shots; Nitzavim aft 2025 Propis + J.Jacobson (-1y), B'har Chabad haftarah Eliot Vogel + Chabad + Propis, Nasso haftarah N.Schwartz, Mattot+Masei aft Rosowsky; all 7 size-match | observed |
| 2026-12-13 | door #52805 batch-124 | shots/b124/: 5 speak captures (+ .times), picker/style/top shots; Vayeira Shabbat Kreinces, Mattot+Masei aft Binder + Binder/Mod 1, Sh'mot aft Landau + Hungarian; all 5 size-match | observed |
| 2026-12-13 | door #52809 batch-125 | shots/b125/: 4 speak captures (+ .times), picker/style/top shots; Mattot+Masei aft Landau + Hungarian, Sh'mot aft Schubert, R'eh Shabbat Rosowsky; all 4 size-match | observed |
| 2026-12-13 | door #52823 batch-126 | shots/b126/: 6 speak captures (+ .times), picker/style/top shots; Sh'mot aft Propis, Mattot+Masei aft Casablanca, R'eh 2025 haftarah+RC verses Weisberg, Vayakhel+P'kudei HaChodesh+Erev RC Some Seph/Chabad haftarah Spiro, Nitzavim aft 2025 Chabad, Chayei Sarah haftarah Binder; all 6 size-match | observed |
| 2026-12-13 | door #52833 b126a picker survey | shots/b126a/: picker shots (24 row shots + 72 list scans), default/-1y/+1y x Diaspora/Israel; no row offers Vayakhel Seph+Chabad (1Ki7), plain Tzav, or Pinchas Before 17 Tammuz; lists what is offered instead | observed |
| 2026-12-13 | door #52838 batch-127 | shots/b127/: 3 Haftarah-type custom speak captures (+ .times), dialog/style/opened shots, 1 Kings chapter list; 1KI7:13-26, JER7:21-8:3 + JER9:22-23 (2 slots), 1KI18:46-19:21, Common Melody; all 3 size-match | observed |
| 2026-12-13 | door #52838 b127b picker check | shots/b127b/: 3 picker shots + list scans; Tzav 19-Mar-2022 (D, -4y) offers "Haftarah"; Pinchas 16-Jul-2022 (Israel, -4y) offers "Before 17th of Tammuz"; Vayakhel 3-Mar-2035 (D, +8y) offers "Sephardim and Chabad" | observed |
| 2026-12-13 | door #52854 batch-128 | shots/b128/: 8 Common Melody speak captures (+ .times), picker/style/top/status shots; V+P HaChodesh Most Ashk + Some Seph/Chabad, Sukkot Intermed. Day 4 + Day 1 weekday, custom Torah EXO33:19 + DEU32:3, Mishpatim Shekalim Seph/Chabad + Shekalim+RC Most Ashk; all 8 size-match | observed |
| 2026-12-13 | door #52881 b128a picker check | shots/b128a/: 5 picker row shots; Mikeitz 12-Dec-2026 / Vayeishev 5-Dec-2026 (D) no Shabbat Chanukah haftarah; Acharei+K'doshim 25-Apr-2026 / Tazria+M'tzora 18-Apr-2026 (Israel) no "Regular" lines; Vayakhel 2-Mar-2030 (+3y) no "Maftir Parashas Shekalim"; all 5 absent | observed |
| 2026-12-13 | door #52905 batch-129 | shots/b129/: 7 Common Melody speak captures (+ .times), picker/style/top/status/dialog shots; custom Torah EXO33:18-19 + DEU32:2-3, Ki Tissa Parah Seph/Chabad + Most Ashk, YK Shacharit-Standard, Balak Triennial yr 1 (+2y), Acharei afternoon (K'doshim); all 7 size-match | observed |
| 2026-12-13 | door #52910 batch-130 | shots/b130/: 8 Common Melody speak captures (+ .times), picker/style/top/status/dialog shots, Ezekiel chapter list; custom Torah NUM29:25-26, afternoons Mattot+Masei (D'varim) / Acharei+K'doshim (Emor) / Emor (B'har) / B'midbar (Nasso 4:21-33) / Sh'mini (Tazria), Acharei Sephardim haftarah, custom Haftarah EZE46:1-24; all 8 size-match | observed |
| 2026-12-13 | door #52918 batch-131 | shots/b131/: 5 Common Melody speak captures (+ .times), picker/style/top/status/dialog shots; custom Torah NUM29:24-26, Chukkat Triennial yr 3 (+1y), Nitzavim Triennial yr 1 (-1y), YK Minchah (Mishk. Hanefesh), V+P HaChodesh+Erev RC Most Ashk haftarah; all 5 size-match | observed |
| 2026-12-13 | door #52926 batch-132 | shots/b132/: 7 Common Melody speak captures (+ .times), picker/style/top/status shots; B'midbar afternoon (Nasso 4:21-37), Mattot+Masei Sephardim haftarah, B'har afternoon (B'chukotai), M'tzora Triennial yr 1, Mattot 2022 afternoon (Masei, Israel -4y), Mattot+Masei 2025 RC-verses Sephardim haftarah (-1y), B'reisheet Weekday; all 7 size-match | observed |
