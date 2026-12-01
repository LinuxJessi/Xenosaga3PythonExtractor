# The translation editor

**What this page is.** The translation editor is a page that opens in your
web browser and lets you translate Xenosaga III line by line, then builds
patched copies of both game discs with your text in them. This page is its
full reference: every button, every check the editor runs, and why. You do
not need to read it to start translating; the beginner's guide covers the
everyday steps. Come here when you want to know exactly what the editor
does.

*New to this? Start with the step-by-step
[beginner's guide](TRANSLATING-GUIDE.md). The command-line way (export a
text tree, edit the files, import) is in [TRANSLATING.md](TRANSLATING.md).
This page is the editor's reference.*

One page in the app that lists every string of Xenosaga Episode III a
translator might want to change, sorted by what it is: voiced scene dialogue,
field boxes, what townspeople say, choices, system and battle messages, movie
and event subtitles, the Episode I and II recap, menus and the synopsis, the
database and menu tables, battle names and descriptions, and the HaKox
mini-game. Scene-script strings are sorted by what the script's **code** does
with them, so the developers' debug prints are not in the way. You type or paste
translations, the page checks each one as you go, and **Build** writes
patched copies of **both discs**. The retail images are only ever read.

It is the Episode I kit's editor (same page, same project file, same
backups, same language list), with Episode III's own readers and writers
under it: the kit's text pipeline (`textpack`, `textcodec`, `langpack`,
`patch`). What is the same and what differs is listed under
[Modules](#modules).

> **What has been seen in the game.** Builds from the editor were booted in
> PCSX2 on USA Disc 1 with Hindi, Traditional Chinese, Cherokee and Arabic
> (2026-11-21: a location caption over the real-time opening and the first
> dialogue box; the Chinese build again on 2026-11-27 after the glyph-size
> fix). On 2026-11-27, French on the Settings menu (heading, rows, values,
> help lines, button hints) and Spanish in the opening caption and the first
> scene's dialogue (¿, á, é, í, ú) followed, and Korean with 234 syllables,
> past the font's free cells (see [Room for new letters](#room-for-new-letters-the-kanji-rows)). Everything else below comes from the kit's own tests on the real discs
> (USA Disc 1 + 2 and Japan Disc 1 + 2): rows read, builds written to clones,
> the clones read back. Not booted yet: battle text, Disc 2 and the Japanese
> discs. The page was walked
> through in Chrome on 2026-11-26/27. See [What was tested](#what-was-tested).
> Pictures: [LANGKIT.md](LANGKIT.md).

## Starting it

* **The editor's own download:** `Xenosaga3-Translation-Editor-<version>-win64.zip`
  on the releases page (or `Xenosaga-III-Translation-Editor.app` on macOS,
  made with `python build.py --editor`). Unzip it and double-click
  `Xenosaga-III-Translation-Editor`: the editor opens in your browser, with
  nothing else installed and no extractor cards (the extractor kit is a
  separate download). It carries everything a Build needs: the kit's text
  pipeline, the CLI it builds with, DejaVu Sans, HarfBuzz (the library that
shapes joined scripts).
* **From a source checkout:** double-click `translate.bat` (Windows),
  `translate.command` (macOS) or `translate.sh` (Linux), or run
  `python gui.py --editor`. In the extractor's app bundle it is the second
  executable, `Xenosaga-III-Translation-Editor`.
* **From the extractor app:** click **Translation editor** in the header.
  The page opens in a new tab at `/editor`.
* **Headless:** `python gui.py --no-browser`, then open
  `http://127.0.0.1:21389/editor`. The GUI takes port 21389 (after
  SLUS-21389) whenever it is free, because the browser keeps what the page
  remembers (disc, project, switches) per address: a new port on every
  launch would look like a first start each time. `PORT=N` or `--port N`
  pins another one. When no port at all is free, the kit says so and stops;
  it does not open `localhost:0`.
* **Terminal only:**
  `python cli.py tx-catalog --iso DISC1.iso --out catalog.json` writes the
  same list of strings as JSON;
  `python cli.py tx-build --project P.json --retail DISC1.iso --out OUT/`
  is what the Build button runs.

The first time a disc set is opened the editor reads every text object of
both discs and the code of every scene script. That takes about half a
minute, a little longer for the Japanese discs (33 s and 38 s measured on
2026-11-28). The page says so and counts the seconds. After that the list
comes from a cache (a few seconds); see [The cache](#the-cache) for where it
is and how to clear it. The **Guide** link in the header opens the
beginner's guide (`docs/TRANSLATING-GUIDE.md`) in a new tab.

## Two discs, one project

Episode III is two discs. Almost all of its text is in the X3.00 family
(chain 0, one of the three groups of files on the discs), which is the
same bytes on both discs; each disc then has its own
movie subtitles (chain 1 on Disc 1, chain 2 on Disc 2).

You give the editor **one** image, either disc. It finds the other one by
itself (`txdiscs.py`): an image of the same build with the other disc number
in the same folder, in a folder next to it (`Game (Disc 1)/`, `Game (Disc
2)/`), or one level below either. The catalog then covers both discs, and a
build writes both: chain-0 files go to both discs at the same place, each
disc's subtitles to that disc.

* If the other disc is not found, the first note of the catalog says so. The
  project then covers that one disc: the other disc's movie subtitles are not
  listed, and a build writes one image. A project started that way has a
  different retail id from one started with both discs.
* On the command line, `--disc2 PATH` names the other disc when it is
  somewhere else. The `XS3_TX_DISC2` environment variable does the same for
  the app.
* Supported bases: the USA discs (SLUS_213.89 / SLUS_214.17), the Japanese
  discs (SLPS_256.40 / SLPS_256.41) and the May 2006 prototype (one disc).

## The workflow

The page shows four numbered steps across the top; the one to do next is lit.

1. **Disc.** *Choose disc…* and pick an untouched image, Disc 1 or Disc 2.
   The picker lists the Episode III images it finds nearby, the untouched
   ones first (marked ✓). Not a patched copy: every build starts again from
   retail, and the row ids are retail paths and keys. Click a disc, then
   **Select**; a double-click opens it at once.
   * **Only a disc whose whole image is the retail one gets the ✓.** The
     retail id covers each disc's executable and indexes, so a copy with a
     texture or other same-size change inside a file keeps it. The editor
     therefore reads each such image once and compares its size and CRC-32 (a
     fingerprint of the file's bytes) with the retail disc (`txproject.RETAIL_IMAGES`: the four retail
     images, as Redump lists them). While that read runs the disc is listed
     as *checking…*; a copy that differs is listed with the changed copies
     as a *texture/data-modded copy*; an image that cannot be read is
     listed as *could not be checked*. The reads run one at a time, the
     disc you chose first, and each answer is kept in the cache folder
     (`image-check-v1.json`), so an image is read once. The May 2006
     prototype has no retail record and is listed with the copies, as
     before. The check is per image: a build from a pair whose other disc
     is a modded copy says so in its log (below).
   * The tag after each name says which disc it is (*USA Disc 1*, *Japan
     Disc 2*…), whatever the file is called. A long name is shortened, the
     tag is not.
   * Until a project exists the header says *no project yet (step 2)*; it
     names a language only once you have chosen one.
2. **Language setup & project.** **New** opens the Language setup: search
   the 382 languages or choose *My language isn't listed* and paste a
   sample sentence. Each language says what it needs **on the disc you
   opened**:
   * *ready*: the disc's fonts already draw every letter. On the USA discs
     that is Spanish, Italian, Portuguese, Dutch, Swedish, Indonesian and
     about a hundred more (Latin-1). On the Japanese discs it is Japanese,
     and Russian (the font's JIS Cyrillic row).
   * *ready · a few letters added*: the disc lacks a few letters of this
     language and the build adds them by itself. French on the USA discs is
     here (Latin-1 has no `œ Œ Ÿ`); so are German („ “), Polish, Czech,
     Turkish, and every Latin language with accents on the Japanese discs:
     123 languages on the USA discs. The letters come from DejaVu Sans, which
     ships with the kit (`fonts/`), so the result is the same on every
     machine. Nothing to choose; the Language setup lists other fonts in case
     you want another look. See [The font for a few missing letters](#the-font-for-a-few-missing-letters).
   * *a few letters from a font*: the same case when the kit's font does not
     have one of the letters; you pick a font.
   * *new script · font*: Russian, Greek, Arabic, Hebrew, Hindi, Korean,
     Chinese, Japanese on the USA discs… Every letter is drawn from the
     font, so which font is your choice.
   When you choose a font, the installed fonts that draw every letter are
   listed and the best one is picked. A font counts as named after a
   language or script only by whole words of its name (Noto Sans Cherokee
   for Cherokee; "Palatino" is not named after "Latin"). *Try it* draws a
   sentence with the game's font as it will look after Build (about 2
   seconds the first time for a new set of letters, 10 on the Japanese
   discs); until the first picture comes the box says that it is drawing.
   *Next* asks where
   the project file goes. The project is a small JSON file holding only what
   you typed:
   `{"format": 1, "language": "es", "retail_id": "...", "translations": {id: {"text", "state"}}}`.
   It saves itself 1.5 s after each edit. One project, one language.
3. **Translate.** Three columns: where in the game (by type, by speaker, or
   by file), the original lines of the selected group, and the translation
   box for the highlighted line with its checks and a picture of the line in
   the game's font.
4. **Build.** Give an output **folder**; both patched images are written into
   it under their original names. **Check project** (next to Build) runs the
   build's own checks over the whole project without writing anything, and
   Build runs it first by itself. See [Build](#build).

Saving, backups (`<project> backups/`, automatic copies, checkpoints,
restore), the spreadsheet (TSV) export and import, *Copy group for
translation* / *Paste translations*, translation memory, search and filters
work as in the Episode I editor; its
[reference](https://github.com/LinuxJessi/Xenosaga1PythonExtractor/blob/main/docs/TRANSLATION-EDITOR.md)
describes them. What changed here (2026-11-26):

* **Saving** belongs to the project it started for: a reply that comes back
  after you opened another project does not touch that one, and Open, New,
  Restore, Export and Build wait for the save in flight and stop when it
  failed (your edits stay; *Backups → Save a copy* keeps them elsewhere). The
  server no longer replaces a project file from a save that names no
  version, recreates one that was deleted or moved since it was opened, or
  restores a backup over a file another tab changed; a failed automatic
  backup is said, not hidden. A save that failed on a disk or connection
  fault tries again by itself; a project file deleted or moved while open
  offers *Save it again here*; a project made while only one disc was found
  offers *Use both discs* once the other one is next to it.
* **TSV import** checks first: *Check* says how many lines are new, how many
  would replace a translation and what is skipped; *Import* applies exactly
  that, after a checkpoint ("before TSV import") when lines are replaced.
  A line whose text is already the same is left alone (its state too).
  Export refuses a project made for another disc set.
* **New → Next → Back → Cancel** puts the open project's language back.

What changed on 2026-11-28 (fixes first made in the Episode II editor):

* **Lines typed before a project exists** are kept in the page. Leaving or
  reloading the page asks first. When a project is opened, they go into it;
  a line the project already translates differently is replaced only if you
  say so (*Use what I typed* / *Keep the project's*). They stay with the
  disc set they were typed on: opening another set puts them aside, opening
  the first set again brings them back, and a project of another set never
  gets them.
* **A project made for another disc set is read-only** while that other set
  is open: a dialog says which discs the project is for and which are open
  (*USA Disc 1 + Disc 2*, *Japan Disc 1 alone*…), the translation box does
  not take typing, nothing is saved, and the server refuses such a save
  from any caller (409). Open or make a project for the open discs, or
  choose the discs the project was made for. A project made while only one
  disc of the open set was found is not read-only: the banner still offers
  *Use both discs*.
* **Saving does not need the disc.** When the disc image a page has open is
  gone (a drive unplugged, the file moved), the project still saves and its
  backups still work; every other request about that disc is refused with
  "no such disc image".
* **TSV.** Export writes a fourth column, `state` (done or draft). On
  import a line with the same text as in the project keeps its state, a
  line whose text differs becomes a draft, and a line new to the project
  takes its state column (a draft when there is none). A file with three
  columns still imports, and rows pasted without the header line keep a
  last cell that says done or draft as the state.
* **Translation memory** does not copy a choice whose number of lines is
  not the number of options; the line under the box says so.
* **Simple mode** leaves out of the tree the categories and groups with
  nothing to translate (debug prints, script identifiers, the keyword rows,
  which follow their lines). Advanced shows the locked ones, Advanced with
  *Show hidden lines* all of them.
* **Click a code chip** in the original to put that code into your
  translation at the cursor (codes such as `⟦0C⟧` cannot be typed). With a
  Japanese source the chips of the English line are the ones to click: the
  checks compare with that line.

## What is listed

Counts are for the USA Disc 1 + 2 set: 104,003 rows from 919 text objects,
20,913 offered, 544 locked and 82,547 hidden by default. (Japan Disc 1 + 2:
120,645 rows from 1,058 objects, 23,511 offered.)

| section (By type) | category | offered, USA | offered, Japan | what it is |
|---|---|---|---|---|
| Story | Dialogue — event lines (voiced) | 4,747 | 5,116 | `talk.EvtMsg`: a line of a real-time scene, with its voice clip |
| Story | Dialogue — field boxes | 2,169 | 2,808 | `talk.Msg`: the text boxes of the field |
| Story | Dialogue — townspeople | 2,138 | 4,127 | `extalk.Msg`: what a person says when spoken to |
| Story | Choices | 693 | 873 | `talk.Sel`: the options, one per line |
| Story | Narration boxes | 27 | 45 | `talk.Think` |
| Story | System messages | 9 | 17 | `talk.Sys` ("You obtained...") |
| Story | Battle messages | 156 | 156 | `bat.msgOpen`, `robo.msgOpen` |
| Story | Battle banners | 31 | 31 | `robo.dispSkillName` |
| Story | Scene text picked from a table | 45 | 62 | strings a script reads by number at run time |
| Story | Movie subtitles | 1,427 | 1,048 | `mov\us\*.txt`, one row per cue |
| Story | Event subtitles | 1,324 | 1,011 | `evt\us\*.txt` |
| Story | Battle voice subtitles | 139 | 139 | `mov\us\bat\*.txt` |
| Story | Story recap messages | 69 | 106 | `mnu\pse\us\EP1.mes`, `EP2.mes`, one row per `#MESSAGE` |
| Menus & system | Menu text | 699 | 721 | `mnu\us\menutext.txd`, `synopsis.txd`, `devchk.txd`, `discchg.txd` |
| Database, items & battle | Database & menu tables | 3,826 | 3,786 | `mnu\us\DBC.bin`, `DBC2.bin`, `MVtext.bin`, `SegmentFileData.bin`, `njBtlText.bin`, `njDBcommon.bin`, `njDataText.bin` |
| Database, items & battle | Battle names & descriptions | 2,484 | 2,595 | `bat\us\batdat.bin` (20 tables) |
| Mini-game | HaKox mini-game | 930 | 870 | `mg1\us\Message.Dat` |

**Start of the game** (`txscreens.py`). The By type view starts with the
first screens a player meets, in play order. Each screen has its own
done/total count, and each row on one shows a *Screen* line.

| screen | rows (USA) | from |
|---|---|---|
| Power on → memory card and controller messages | 10, none seen | `devchk.txd` |
| Title screen | none: its words are pictures | `titleobj.xtx`, `title1.png` |
| New Game → Episode II clear data check | 17 seen, 6 more | `menutext.txd` |
| Settings | 15 seen | `menutext.txd` |
| Settings → Display Adjustment | 5 seen, 1 more | `menutext.txd` |
| Finish Settings | 6 seen | `menutext.txd` |
| Opening scene | 15 seen, 1 more | `evt\us\s000100.txt`, `menutext.txd` 0344, the voiced lines of `cf\us\8000.sb` |
| Continue → Load | 16 seen, 11 more | `menutext.txd` |
| Data → Load | 19 seen, 1 more | `menutext.txd` |

"Seen" rows were read off the screen in PCSX2 on a marked build of USA
Disc 1 (each candidate row carried its own number; 2026-11-28). "More"
rows belong to the same screen but the walk did not show them: other
answers, card errors. A row on several screens (Yes, No, OK) is listed
under each. The Japan discs keep the same files and row numbers under
`jp`; that mapping was read side by side, not booted. A screen is left
out of a catalog that lacks one of its seen rows.

The last node, *Not in this editor*, lists the words on these screens
that are pictures: NEW GAME, CONTINUE, DATA and DISC 1
(`mnu\us\titleobj.xtx`) and the logo with the copyright line
(`mnu\us\title1.png`). `image-export` and `image-import` can redraw
them; that was checked on disc copies, not in the game.

Episode II's editor also warns about a small header font that has Latin
letters and digits only. Nothing like it is known here, so there is no
such warning: in a French build the Settings title drew `é` and a row
label drew the added `Œ` (PCSX2, 2026-11-28). The small capital labels of
the Load screen (SELECT, NO DATA, TIME) are rows too (their marks showed);
they were not tried with new letters.

### Scene scripts: sorted by what the code does

A script's strings all sit in one pool: lines, choices, voice ids, labels and
the developers' debug prints side by side, and on the Japanese discs nothing
in the bytes tells a note from a line. The editor therefore reads the
script's code (`sbvm.py`, `dialogue.string_kinds`; every argument list of
every native call is recovered, [DIALOGUE.md](DIALOGUE.md)): a string is
offered when a native that draws text receives it, or when the script reads
it through a table of string numbers.

| | before (by the look of the string) | now (by the code) |
|---|---|---|
| USA, script rows offered | 12,012 | 10,015, plus 534 keywords that follow their line |
| USA, debug prints among them | 3,797 | 0 (73,601 debug prints, all hidden) |
| Japan, script rows offered | 96,149 | 13,235, plus 1,054 keywords |
| Japan, "Scene text without a speaker" | 85,372 rows, mostly notes | gone: 86,561 debug prints hidden, the drawn rest in its own categories |

`text-export` says the same on each `### KEY` line of a script file
(`### 0012 dialogue use:debug`); the import reads the key alone, as before.
All 715 USA and 856 Japanese scripts are read this way. A script whose code
could not be read would fall back to the old rule and be named in the notes
above the list; none does.

Hidden by default (the *Show hidden lines* switch, Advanced):

* 73,601 debug prints (USA; 86,561 on Japan): strings the scripts only ever
  hand to `deb.put`. They can still be edited; they only have to fit their
  encoding, and no font check applies since nothing draws them.
* 6,401 script identifiers (labels, voice ids, file names: strings handed to
  other natives). Changing one prints a warning at build.
* 25 strings no code uses.
* empty strings, strings with no letters, the style line that opens each
  subtitle file, the recap movies' director scripts (`mnu\pse\*.txt`), and
  four `.mes` files left in Japanese on the USA discs.

Locked:

* **534 keywords** (1,054 on Japan). A townsperson can wait for a keyword
  (`extalk.KeyWait`); the keyword's bytes are the body of a `<kWORD>` tag in
  a line of the same script (569 tag occurrences on USA; every keyword has
  at least one). You translate the word **inside the tag** of the line, and
  the build writes the keyword from it. So the two cannot drift apart:
  * a line whose number of `<k…>` tags changed is refused;
  * a keyword that two or three lines hold (33 of the 534) must be written
    the same in each; while you type the first, the editor warns and names
    the others, and the build refuses until they agree;
  * the keyword's own row shows which line it follows and cannot be typed
    into (an imported spreadsheet may carry it, if it says what the tag says).
  After every build the copies are read again and each keyword's bytes are
  compared with its tags, for new-letter languages too.

**Japanese left on the USA discs.** 16 placeholder lines in the USA scripts
are still Japanese. They are shown in Japanese, and a translation typed for
one is written in the USA build's own encoding, since that is how the game
would read it.

**On the Japanese discs** the scripts' notes are EUC-JP like everything
else; they are told apart by the code as above, not by their bytes.

### Row ids

`<family>:<in-game path with />#<key>`, for example `sb:cf/us/1210.sb#0003`.
The key is the container's own string key, the same one `text-export` writes
after `###`. For a whole text file it is `L<line>` (a subtitle cue),
`M<n>` (a recap message) or `S<line>` (a director-script line). Families:
`sb` (scene scripts), `mnu` (.txd and the mnu .bin tables), `bat`
(batdat.bin, Message.Dat), `sub` (subtitles and pse files).

### How text is shown

The same form as the text-export tree, with one change: the game's line
break, which is the two characters `\n` in the data, is a real line break in
the box.

* `[Speaker]` at the start of a dialogue line is the name box. Translate the
  name, keep the brackets.
* `<f>` ends a page, `<w30>` waits, `<l2>` gives the number of lines.
  `<kWORD>` marks a keyword: translate the word, keep the tag (see *Locked*
  above). **`<lN>` is kept right for you:** when the original's
  `<lN>` matched its line count, the build writes the translation's line
  count.
* `$col707070;` and the other `$…;` commands, `\31` `\b` codes in the menu
  text and `%d` `%s` placeholders pass through as typed.
* `⟦XX⟧` is one raw byte.

### The checks

* **Errors (the build refuses the line):** a letter the encoding cannot write
  or the disc's fonts cannot draw (for a *ready* language; the font check
  reads the code-to-cell rules from the disc's executable and the ink of its
  `font0.bin` / `font1.bin`, as `text-import` does); a control byte
  (`⟦0D⟧`…) missing or added; a subtitle that breaks the cue grammar; a
  locked string; a broken keyword link; a choice with another number of
  options; a page past a proven byte limit. Letters the original line
  already held are not checked. The build refuses the same things, on both
  of its paths (a dropped control byte used to pass a build).
* **Warnings:** tags, `$` commands, backslash codes or `%` placeholders that
  differ from the original; a dialogue line that lost its `[Speaker]`; a
  missing `<lN>`; a line wider than its box (below).
* **Lines with letters drawn from a font are measured too.** Each such
  letter counts as an `m` (a wide East Asian letter as a `W`, a combining
  mark as nothing). For a language that lacks a few letters (French `œ`,
  German `„ “`, Polish `ł`) the line gets its width, the over-guide warning
  and *Wrap to fit* like any other. For a whole new script the number is an
  estimate: it is shown as "about N px wide (estimate)", is orange at most
  and never gives the over-guide warning; *Wrap to fit* is offered for
  left-to-right scripts, and the preview shows the real width.
* **Notes (grey, not counted as warnings):** "N new letter(s): the byte
  count is an estimate until the build places them", which every line of a
  new script has.
* **A broken language setup** (a target the server cannot resolve) is
  reported on each line as "the project's language setup is not valid"; the
  line is not checked as if the language were built in.
* **Each check is for the disc of its own request.** The page sends the disc
  with every request and the server answers in a scope of that disc
  (`txcodec.disc`, a context variable: per thread). Two tabs on different
  builds do not affect each other, and a request that names no disc while two
  sets are open is refused, not answered from the other tab's disc.

### Limits: what is traced to the game's code

The numbers below are read from the USA executable (SLUS_213.89); the same
14 functions are in the May 2006 prototype and the Japanese executables with
the same instructions (only call targets and data addresses differ; the one
constant that differs is a vertical offset of the choice window, 20.0 against
5.0). Anything not in this table is **unknown**, and the editor says so.

| what | value | from |
|---|---|---|
| a message window's width | its widest line + 43 px | `FUN_00268938` measures each line (lines end only at the two characters `\n`, `FUN_00272fd8`) with the printer's own width function (`FUN_00268a28` → `FUN_00272680` → `FUN_001828a0`). `FUN_0026a878`: width = widest + 2 × 16 (the pad byte at window +0xA8), + 11 when flag 0x100 is set; `FUN_0026cc68` sets 0x108 for `talk.Msg`, `Think`, `Sys` and `EvtMsg` |
| wrapping by the game | none | the page is drawn as copied (`FUN_0026ae60` → `FUN_001826e0`); the window grows instead |
| the screen | 512 × 448 | `FUN_0026a370` skips a window outside 0…512 × 0…448; `FUN_0026e0f0` centres a window on x = 256 |
| **width guide**, field boxes, narration, system messages (and the window of an event line) | **469 px** | 512 − 43: the widest line whose window is no wider than the screen |
| **width guide**, voiced scene lines beside a portrait | **344 px**, for a speaker whose original lines in the scene all keep to it; a speaker with a wider original line there is shown without a portrait and keeps 469 px | measured on the original text, not traced in code; seen in PCSX2 2026-11-28 |
| **width guide**, choices | **480 px** | `FUN_0026d0e8` → `FUN_0026ea28`: widest option + 32, centred on 256 |
| **width guide**, townspeople | **426 px** as the editor measures | `FUN_0026c788` sets flags 1 and 4, not 0x100: widest + 32. `FUN_00272680` gives a flag-1 window a prefix with zoom 18 where the others have 16, so the line may be 480 px at zoom 18, which is 480 × 16 / 18 = 426 at the zoom-16 width the editor shows |
| a window's height | lines × 27 + 12 (16, and + 25 for the name, in a balloon); 3 lines when a field box has no `<lN>` | `FUN_0026a878` |
| a `<kWORD>` keyword in a line | the word's width + 19 px | `FUN_002730d0` measures the word and leaves a gap of that width + 0x13 for it; the editor's width and picture of a line count the word the same way |
| **byte limit** of a script string that is drawn | **16,000 bytes** | `FUN_0026ae60` and `FUN_0026ade0` copy the page (window +0x50 to +0x54) with `FUN_00272680` to 0x70000000, the PS2's 16,384-byte scratchpad, behind a 59-byte style prefix, with no length check. The longest retail string is 1,045 bytes |
| battle messages and banners | unknown | the `bat` and `robo` natives are in OV02.OVL, not read |
| scene text picked from a table | unknown | which native gets the string is decided at run time |
| menus, database, battle names, HaKox, subtitles, recap | unknown | their window code is not traced |
| reading a file | no cap of its own | `FUN_00188618(path, buffer, flags, callback, offset, size)` reads the size the disc's index gives, rounded up to 2,048, into the buffer its caller passes, and checks nothing |
| `synopsis.txd` | at most 1,046,528 bytes | `FUN_001b50d8(0x1F00000)` reads it to 0x1F00000 and puts a table at +0xFFF00; the read is in whole 2,048-byte sectors, so the file may be 0xFF800 bytes (retail: 46,700) |
| `menutext.txd` | at most 16,384 bytes | read into `gBufferArena`, a 0x4000-byte buffer at 0x3C35C0 (the upstream decomp's symbol and data carve; `FUN_002136e8` points the arena's two pointers at it). In every USA save state the kit read (PCSX2, 2026-11-30) the file sits there followed by the rest of its last disc sector, so it is read in whole sectors (retail: 15,388) |
| every other text file's buffer | unknown | the callers were not traced: `discchg.txd` (`FUN_001b45b8`) gets a buffer from its caller; scripts, the `mnu` tables, `batdat.bin`, `Message.Dat` and the subtitle files were not followed |

How the retail text sits against the guides (measured with the game's width
function on every drawn script string): on the USA discs 11 of 9,783 guided
strings are wider (one field box by 2 px, three narration boxes, seven
townspeople lines); on the Japanese discs 3 of 12,986.

What the editor does with them:

* a line wider than its guide is a **warning** with the pixels, never a
  refusal: the text is still drawn, part of the window is off the screen;
* ***Wrap to fit*** breaks such a line at spaces to the guide (a `<k two
  words>` tag is never split), and `<lN>` then follows the new line count.
  It works for a language that adds a few letters to the game font (French,
  German on the USA discs): those letters are measured as "m". A language
  in a new script has no widths to wrap with;
  **Not for a choice:** each line of a choice is one option the script acts
  on by its number, so a long option only warns, and a choice with another
  number of lines than the original is refused;
* a drawn script string over 16,000 bytes is **refused**, by the editor and by
  both build paths (checked on the bytes as written);
* rows of the families with no traced number show their width and their
  length against the original, and the older statistical warning (longer than
  the longest original text of the category); there is nothing to wrap to
  and the page says "no known width";
* growth of a file is refused only where a limit is proven (`synopsis.txd`,
  and the container rules that were always there: 64 KB tables, 1,024-byte
  battle captions on Japan). Every other grown file is allowed and listed.

## Build

**Check project** sends the saved project to `POST /tx/preflight`
(`txbuild.preflight`): the disc set, the target, ids this set does not
have, locked strings, keywords that follow their line's `<k…>` tag and,
for a language the game font draws, every family's rules with the touched
objects rebuilt in memory. Nothing is written. Each refused line joins the
*errors* filter and is a link in the list it shows. For a language with new
letters, fitting them into the font is left to the build. Build runs the
same check first and stops on a refusal, when the check could not run, or
when another project was opened meanwhile. Each check replaces the errors
the previous one added. The first check after opening the discs reads them
(about 25 s); later ones are quick.

**Build** runs `cli.py tx-build`. It:

1. finds the disc set and checks the project was made for it;
2. checks every translation again; any error stops the build before a byte
   is written, with the row ids (they are links in the log). The rules about
   the edits themselves (known ids, locked strings, keyword links) are the
   same for both kinds of build below;
3. for a *ready* language, rebuilds each changed object with the same
   functions `text-import` uses;
4. for a language that needs new letters, takes the project's font, or, for
   a language that lacks only a few letters and names none, the kit's own
   (the log says which letters and from which font); then runs the kit's
   new-script pipeline on the project: export the text tree, write the
   translations in (a keyword tag whose word has a new letter is written so
   that the encoder encodes the word; that works for text the encoder
   neither reorders nor wraps, and is refused with the reason for a
   right-to-left or wrapped target),
   `lang scan` (each new letter gets a font cell, shaped with HarfBuzz and
   drawn from your font into `font0.bin` and `font1.bin`), `lang encode`
   (shaping, right-to-left order by UAX #9, the new codes), `lang import`;
5. checks the objects it is about to write, on their bytes: no file past a
   proven buffer, no drawn script string past its byte limit, every edited
   row still there, every keyword still the `<k…>` word of its line; a
   failure here writes nothing;
6. writes everything into copies of both discs with `patch.patch_copy`
   (APFS clone or reflink where the file system has one, to a `.partial`
   name, each written byte verified, then renamed). On Windows a file that
   another program has open (an emulator) cannot be replaced: the rename is
   tried once more after a second, and if it still fails the finished,
   verified image is kept as `<name>.partial` and the message says to close
   that program and build again, or to rename the file;
7. reads the copies again: every changed object must hold the planned
   bytes, every other text object and both fonts must still be the retail
   bytes, every keyword must be the `<k…>` word of its line, no drawn script
   string may pass its byte limit, and (ready languages) every translated
   row must read back as written. A copy that fails is deleted.

The output is a folder (`OUT/<each source image's name>`), or one `.iso`
when the set is a single disc. An output that exists is refused unless
*replace if it exists* is ticked.

While it runs, a build holds `OUT.lock` next to the output. A lock whose
process has ended is taken over (on Windows the process is looked up, not
signalled); when the system cannot say, a lock older than six hours is
taken over, so a lock left by a crash does not block builds for ever.

Before it writes, the build also says in its log when one of the images is
a changed copy with retail ids (the whole-image check of step 1; the answer
comes from the cache, or the image is read once, which the log announces).
It is a note, not a refusal: the output keeps those other changes.

**Growth.** Translations get longer. The loader itself has no cap (it reads
what the index says into its caller's buffer), and which buffer each text
file gets is traced for `synopsis.txd` and `menutext.txd` only ([Limits](#limits-what-is-traced-to-the-games-code)).
The editor builds with growth allowed (`text-import --grow`): a file that
still fits its sectors is written in place, one that does not is appended at
the end of the image. The log lists every object that grew. Those are the
first screens to look at in an emulator.

### The font for a few missing letters

A language of the Latin script that lacks a few letters on the open disc
(kind `script-hybrid`) needs no font from you:

1. a font the project names (`target.font`, the Language setup) always wins;
   a named file that is missing is an error, never quietly replaced;
2. otherwise the kit's own **DejaVu Sans 2.37** (`fonts/DejaVuSans.ttf`, with
   its licence beside it) when it has every needed letter: the same glyphs on
   every machine;
3. otherwise the best installed face that has every one of them (plain, common
   sans families first, in a fixed order; the check is exact). The log then
   names the file and says another machine may pick another.

**Their size.** Added Latin letters are drawn to sit like the disc's own
(`txtarget.latin_fit`): the build reads the rows the game font's `x` takes
(USA: rows 11-18; Japan: rows 8-17) and the x-height of the font file, and
draws the letters with that x-height on that baseline. With the kit's DejaVu
Sans that is 15.5 px on row 19 on the USA discs and 19.25 px on row 18 on
the Japan discs. (Until 2026-11-28 they were drawn at 20 px on row 17, the
size for a whole new alphabet, and an added `œ` stood 3 px taller and 2 px
higher than its neighbours.) A project that names `px` or `baseline` in its
target keeps its own. Seen in PCSX2 on 2026-11-28: `Œuvre sonore` as a
Settings row and `sœur, cœur, œil, bœuf, L'Haÿ` in a help line.

The needed letters are the ones the language lacks on this disc plus any
other letter of the project the disc cannot draw. Only those get a font
cell; every letter the disc already has is written and drawn exactly as a
*ready* build does it. The editor's checks and previews use the same font,
so a French line with `œ` checks OK and previews before any font is chosen.
A project that still says `"kind": "builtin"` for such a language (made
before this, or on another build) is treated as the language really is.

Languages of another script are not given a font this way.

### Room for new letters: the kanji rows

Every new letter takes a cell in the game's font. The USA executable leaves
**174 cells free** (123 proportional and 51 wide on USA Disc 1). That is
plenty for most languages:

* Latin with a few extra letters, Cyrillic, Greek, Armenian, Georgian, Hebrew,
  Thai and Cherokee all fit.
* Arabic usually fits, since its joined forms take one cell each.

Languages with large writing systems need far more. A whole-game translation
needs well over 174 different letters in:

* Korean (around 2,000 Hangul syllables);
* Chinese (3,000 characters or more);
* Japanese on the USA discs;
* Amharic and other Ethiopic languages;
* Indic scripts with many conjuncts.

When the letters don't fit, **the build opens the font's kanji rows**. It
patches four words of the pair-gate function (FUN_00181e48) in the boot
executable of both discs so that it reads the way the Japanese release's
does (`glyphs.UNLOCKS["jp-gate"]`). That gives **193 proportional and 3,192
wide cells**: the 3,149 kanji-row cells, plus the 43 extra-kanji cells
3989-4031. Those are reachable by plain row codes (CF D4-FE), and no USA
text uses the extra lists. That is room for a full Korean translation.

If a project still has more letters than that (a whole game in Chinese can
use 3,500 characters), the build takes a third step. It also uses the
accented-letter cells (256-383) that no line of the project still draws:
41 of them on USA Disc 1 even with every line still in English, and up to
68 once the English is all translated. Untranslated lines keep their é
and ®, because a cell that any of them draws is never taken. In total that
is up to about 3,450 cells.

The cost is small. Under the Japanese gate, the USA single bytes 0xA0-0xFF
start a two-byte code, so the build re-encodes every English string that uses
one of them: é, ä, â, ®, ö, ß and the like. On USA Disc 1 that is 123
visible lines in 30 objects. The build log says when it happens, and *Check
project* says beforehand when a project has more new letters than free cells.

To refuse the unlock, a project can pin `"unlock": "none"` in its target. The
build then stops with "out of font cells" instead. Japan discs have no unlock
to offer: their gate is already the Japanese one, and their free cells are the
blank cells of the Japanese font.

**Spacing in fixed-width cells.** The kanji cells are fixed-width: the
game advances 19 px after each one. CJK characters are meant to be that
wide, but a Devanagari or Arabic letter placed there would leave gaps. So for
any script other than Han, kana, Hangul, Bopomofo and Yi, the build:

* draws the letter at the cell's left edge, where a proportional letter's
  image would be;
* writes `$xx7,N;` before it, the game's own signed per-letter spacing (the
  game uses `$xx7,-1;` itself), so that the pen moves by the letter's real
  width;
* writes `$xx7,0;` after the run.

Both the printer (FUN_00184188) and the width function (FUN_001828a0) add
`xx7` to every letter's advance, so the editor's width guide still measures
the line correctly.

Rendered by the kit, a Hindi and an Arabic line came out pixel for pixel the
same with every letter forced into fixed-width cells as with proportional
cells. Booted in PCSX2, the Hindi first-scene line is the same width as the
2026-11-21 proportional build. The cost is about 8 bytes per letter. That
only applies to the rarest letters, because the most frequent ones get the
proportional cells first.

Tested in the game on 2026-11-27 (PCSX2, USA Disc 1):

* A Korean project with 234 different syllables (193 proportional + 41
  wide cells) showed the Settings menu, the opening caption and the first
  scene's dialogue in Korean.
* An untranslated English help line in the same menu still drew its
  "DUALSHOCK®2" correctly after the re-encoding.

The editor's read-back of such a build compares every written object byte
for byte and checks the copies' executables. It doesn't parse them again,
because its readers know only the retail gate.

### Joining letters

**What the game draws.** The printer (`FUN_00184b30`) asks `FUN_00185770`
for a proportional letter's metric pair and passes the result to the draw
call `FUN_00184188`. That call shows the letter's image from column
left - 1 to column right + 1, placed at the pen, and moves the pen by the
same width, right - left + 3. A fixed-width cell is shown from column 0 to
column 18 and moves the pen 19. `$xx7` adds to the pen step only. The width
function (`FUN_001828a0`) calls the same `FUN_00185770`. So each letter is
drawn inside its own advance, and whatever its image holds outside those
columns is not shown.

A retail letter has its ink at left..right. That leaves one blank column on
each side: 2 px between any two letters. For Latin that is the letter
spacing. For Arabic, N'Ko or the Devanagari headline it is a gap in every
join.

**What the build does.** For a joining script the scan asks the font which
sides of each glyph join. Two neighbours join when, on one pixel row, the
left glyph's ink reaches the pen line between them and the right glyph's ink
starts there. On such a side the glyph's ink is put on the drawn edge column
and the advance is one column less. Every other side keeps its blank column.
So joined letters meet, and alef, dal, reh, waw, the comma and the full stop
stand 1 px or 2 px from their neighbours.

* The answer comes from the font alone. A font may draw two forms with one
  glyph: Arial draws final reh, dal and waw with the isolated glyph, and
  medial beh, meem and hah with the initial one. And a headline letter joins
  on its left only when it is not first in its word. So each cluster is also
  shaped between two letters of the script that join on both sides, after
  one, and before one (`langpack.JOIN_PARTNER`). A glyph gets every side the
  font can join it on. The preview of one line then spaces it exactly as a
  build of the whole project does.
* A glyph the font uses for two forms joins on the sides of both. Arial's reh
  joins on its right even where it stands alone; the blank column of its
  neighbour still keeps the two 1 px apart.
* A proportional image holds 18 columns of ink, 19 with one joining side and
  20 with two.
* A cluster wider than a cell is cut into strips. The strips of one cluster
  are placed by their cut columns and abut.
* A letter placed in a fixed-width kanji cell (see *Spacing in fixed-width
  cells* above) gets the same sides: its ink starts at the pen on a joining
  left side, and `$xx7` gives the same advance. A wide cell shows 19 columns.
  Ink of 19 px that joins only on its right starts at the pen with no blank
  column before it, and the 20th column of a 20 px ligature is not drawn.
* Hand-drawn cells (`lang scan --cells`): Arabic sides come from the
  presentation forms; cells of other scripts join on both sides.

**The setting.** It is the target's `"tight"`. It is on by default for
Arabic, Syriac, N'Ko, Adlam, Mandaic, Hanifi Rohingya, Mongolian, Devanagari,
Bengali and Gurmukhi (`txtarget.TIGHT_SCRIPTS`, the same list as the
Episode II kit). In Language setup, with Advanced on, the checkbox *letters
touch (joining scripts)* shows it and changes it; the project file keeps
`"tight": true` or `false` only when it differs from the default. The scan
(all three stages: as is, with the kanji rows, with the unused accented
cells), the preview and the build read the same value. On the command line
it is `lang scan --tight`. The build log says how many glyphs join on both
sides, on one side and on neither.

**Other scripts, and tight off.** They keep the font's own spacing. The
metric pair is set to the glyph's advance box, columns 1 to advance of its
image, so the glyph's origin sits on the pen and the pen moves by the font's
advance. Ink that hangs outside the box widens the drawn columns to hold it.
Until 2026-11-28 the pair was one column to the left of that, so the game
did not draw the last column of each box, and the two strips of a wide
letter (Ш, Ж, Щ, Ю at 20 px) lost a column between them. That is worked out
from the draw call; the 2026-11-21 Arabic capture shows the same missing
column at each join. A glyph set made before that date keeps its pairs when
it is extended.

**The preview.** *Try it* and the row preview draw each letter's image only
between the columns the game shows. A font built by the editor and its
preview give the same picture, and so does the game.

Checked on 2026-11-28 (PCSX2 2.9.175, USA Disc 1, New Game; each disc built
by the editor's own build):

* Arabic (Arial): the Settings screen (heading, four rows, the help line,
  *Finish Settings*), the opening caption and the first dialogue box. Every
  join is continuous. Alef, dal, reh, waw, hamza, the comma and the full
  stop keep their gap.
* N'Ko (Noto Sans NKo): the same three places, with the Arabic comma and
  question mark that N'Ko writes with, drawn from the N'Ko font.
* Arabic with every letter of the dialogue line forced into fixed-width
  cells (126 other new letters took the proportional cells): the line in the
  game is the same picture as the proportional one. In seven captured
  frames no pixel of the text differs from the proportional capture by more
  than a tenth of full brightness.
* Russian (Arial, font spacing): Settings, caption and dialogue. Ш, Ж, Щ
  and Ю, each drawn as two strips, are whole.

![The same Arabic line in the first dialogue box: the 2026-11-21 build above, with a gap at every join, and the 2026-11-28 build below, joined](images/editor/xs3-ingame-editor-arabic-join-before-after.png)

Whole frames: [Arabic dialogue](images/editor/xs3-ingame-editor-arabic-joined-dialogue.jpg),
[Arabic Settings](images/editor/xs3-ingame-editor-arabic-joined-settings.jpg),
[N'Ko dialogue](images/editor/xs3-ingame-editor-nko-dialogue.jpg).

For the Arabic, N'Ko and Russian builds, every translated row read back
from the built disc (14, 8 and 9 rows) draws the same picture three ways:
the kit's render of the disc's own font, a second render written for this
check from the decompiled draw call alone, and the editor's preview of that
row. For the forced-wide build the dialogue line was compared the same way.

Not seen in the game: Devanagari, Bengali, Gurmukhi, Syriac, Adlam, Mandaic,
Hanifi Rohingya and Mongolian with the setting on; a 19 or 20 px glyph whose
ink sits on image column 0 or 19; tight off for Arabic; any of this on a
Japan disc. For those eight scripts one check was run by hand with an
installed font: three of the script's partner letters in a row join as
final, medial and initial. A Hindi line (Kohinoor) renders with its headline
unbroken. The kit's self-test covers Arabic, N'Ko and Devanagari.

Limits:

* Menu rows are drawn from the left edge of their box in right-to-left
  builds too. Two rows of `menutext.txd` start with `$rx-32;` (0025 *Normal
  Mode*, 0026 *Auto Mode*): a fixed shift to the left, kept as typed.
* In the opening caption (`evt/us/s000100.txt`) a full stop that is the
  first character of the drawn line did not appear, in the Arabic and in the
  N'Ko build. A right-to-left sentence that ends with a full stop puts it
  there. The same line in the dialogue box shows it. The cause has not been
  read from the code.

## Play in PCSX2

**▶ In game** (on a line) and **▶ Play in PCSX2…** (in the Build drawer)
start PCSX2 on the patched discs at a *checkpoint* near the line, so you see
the translation in the game in a few seconds instead of playing up to it.
When the project changed since the last build, Build runs first and PCSX2
starts when it is done (`playtest.py`; `cli.py tx-play`).

**A scene line needs no checkpoint at all.** A scene script's number is its
map's number (`cf\us\8010.sb` is map 8010), and the game still has the
developers' start-at-map path: `gGameBootMode` 2 makes `gameRuntimeFullReset`
start `func_001BC808`, which loads the map in the request at `0x3E46A8`
(retail's title reaches it only through a hidden item, type 2, that opens the
developer front-end). Play boots the patched disc and, over PINE while the
intro plays, writes that request, boot mode 2, and a four-instruction "return
game main" (`0x021BAFB8`) over the title's entry (`0xA81718` in OV01). The game
skips the title and starts in the line's map, its scene playing from the
beginning; the panel says how many lines of the scene come before yours.
Every line's facts say where Play lands for it ("In game"), scene groups in
the tree carry a ▶, and [LOAD-POINTS](LOAD-POINTS.md) lists all 434 load
points (map, scene file, lines, speakers, first line) for planning. Once
the map is up, the title code and the boot mode are put back. Seen
2026-11-30 (PCSX2 v2.9.175, USA Disc 1): map 8010's scene was on screen about
20 s after the click. Not tried yet: a Disc 2 map, and maps whose scene waits
for a story point (the game starts them with a fresh New Game's state).

**Checkpoints** are PCSX2 save states taken on your own retail disc. They stay
on your computer, in `PCSX2 checkpoints/` next to the retail image, and are
never part of a patch (a state holds the game's code). Three ways to make them,
all in the **Play** panel:

* **Record while playing.** Turn on PINE in PCSX2 (*Settings → Advanced →
  Enable PINE*), start the game, press *Record*, and play. The kit saves a
  checkpoint each time a new map has settled (the map id at `0x003E46B8`).
  It saves through PCSX2's slot 10 and copies the file into the library.
* **Checkpoint now**: one checkpoint, wherever you are.
* **Import from PCSX2**: the states you saved with PCSX2's own slots (F1) for
  this game.

**Which checkpoint.** A state holds the game's memory as it was, with the
retail text that was loaded at that moment, so a state alone never shows a new
translation. For the line you test, the kit looks for its text in each
checkpoint's memory, in the order they were taken, and picks the newest
checkpoint *without* it that comes right before one *with* it: the place just
before the scene loads. From there you play on, and the game reads the scene
from the patched disc. When every checkpoint already has it, the newest is used
and the new text is swapped in where that is safe (below). You can also pick a
checkpoint yourself (*▶ here*) or boot the patched disc from the start.

**What is brought up to date** in a copy of the checkpoint (the checkpoint
itself is never changed):

| what | how |
|---|---|
| the disc indexes X3.00 / X3.10 / X3.20 | they sit in memory verbatim (X3.00 at 0x867580, X3.10 at 0x882800 in every USA state read) and the game finds every file through them; the patched disc's sizes and places are written over them, so a grown file is read whole and from its new place |
| the boot executable | each changed run, where memory still holds the retail bytes |
| a text file already in memory | the whole file, when memory holds it verbatim with the rest of its last disc sector after it (the loader reads whole sectors, so the buffer is that big) or it is `menutext.txd` in its 16 KB buffer; else its changed runs, when every one keeps its length and is found exactly once (all or none: a longer line also changes a length field elsewhere, and patching that alone would leave a broken script) |

A file already in memory whose new text is longer and is not one of those is
left as it was, and the panel says which: leave the area and come back (the
game then reads it from the patched disc), or record a checkpoint before that
scene.

**PCSX2 versions.** PCSX2 refuses a state whose format changed between
versions. The library keeps the version that made each checkpoint and skips the
others in the automatic choice (they are marked ⚠ in the panel).

Measured, 2026-11-30, PCSX2 v2.9.175 on macOS: a checkpoint taken over PINE
at the title on the retail Disc 1, then Play for a French menu line: PCSX2
loaded the rewritten state on the patched copy, and the game's memory held the
patched `menutext.txd` and X3.00 (read back over PINE). The swapped text was not
looked at on screen; a checkpoint from before a translated scene was not played
through yet.

## The cache

Reading every string of a disc set takes about half a minute (a little
longer on the Japanese discs), because the scripts' code is disassembled; pairing the
Japanese text takes about as long. Both results are kept between runs by
`txcache.py`:

| | |
|---|---|
| where | the `xs3-txeditor` sub-folder of `$XS3_TX_CACHE` when that is set; else `~/Library/Caches/xs3-txeditor` (macOS), `%LOCALAPPDATA%\xs3-txeditor\Cache` (Windows), `$XDG_CACHE_HOME/xs3-txeditor` or `~/.cache/xs3-txeditor` (elsewhere). Never inside the kit's folder (such a setting is refused) and never in a folder that holds one of the disc images being read (nothing is then stored) |
| what | `catalog-<retail id>-<code stamp>.json.gz` per disc set (about 3 MB; it was 43 MB uncompressed), `source-<key>.json.gz` per pairing, `fonts-v1.json` (the installed-font index), `image-check-v1.json` (which images were compared with the retail discs, per path, size, time and inode) |
| which disc | an entry is named by the retail id (a hash over each disc's boot executable and every index) and by a hash of the code that made it, and repeats both inside; a different disc set, a patched copy or another version of the kit never reads it. A truncated or foreign file is a miss and is removed |
| how much | pruned after every write: entries made by another version of the code, then anything unused for 60 days, then the least recently used, down to 6 disc sets, 6 pairings and 300 MB |
| what is deleted | only files with those names; other files in the folder are never touched, and no folder is removed unless empty |

The page shows the folder and its size under **Bulk ▾ → Clear the editor's
cache** (click twice to clear). `python cli.py tx-cache` prints the same and
`tx-cache --clear` deletes it. Projects and backups are never in the cache.
The first run also removes what earlier versions left in
`~/.cache/xs3-txeditor` (86 MB of uncompressed entries in an older format).

## Translating from Japanese

For a project on the USA discs, *Translate from: Japanese* (Language setup,
Advanced) shows the Japanese line above each English one. Pick either
Japanese disc; the other is found next to it. The rows stay keyed to the USA
discs. Pairing is `align-export`'s (`txsource.py`):

| family | method | offered rows with Japanese |
|---|---|---|
| scene scripts (`sb`) | same file name on both builds: index for index when the pools have the same number of strings (567 files), else aligned on identifiers and speakers (148 files; 651 USA strings left unpaired) | 11,440 of 12,012 |
| menus and tables (`mnu`) | `.txd`: index for index. `njBtlText.bin`, `SegmentFileData.bin`: key for key (the keys are the same on both builds). **Not paired:** `DBC.bin`, `DBC2.bin`, `MVtext.bin`, `njDataText.bin`, `njDBcommon.bin`, whose key lists differ between the builds (the database is sorted by name) | 831 of 4,535 |
| battle text (`bat`) | `batdat.bin`: key for key. **Not paired:** `Message.Dat` (933 strings against 871) | 2,429 of 3,414 |
| subtitles and recap (`sub`) | movie and event subtitles by time overlap (2,788 cues; a cue that shares its Japanese with another is marked); recap messages by number (69) | 2,848 of 2,959 |

The *By speaker* view shows a Japanese name under the English name the USA
discs give the same speaker (`txspeakers.json`: 268 names, generated by
`txspeakers.py` from the two disc sets, not typed in).

To translate **into** another language **on** the Japanese discs, open a
Japanese disc in step 1 instead: the original is then the Japanese text and
the build writes the Japanese discs. (The page's labels still say "English"
for the original in a few places.)

## Modules

Game-independent, taken from the Episode I kit:

| module | state |
|---|---|
| `txbackup.py`, `txlangs.py` | identical files |
| `txproject.py` | identical except `retail_id` (the disc set's executables and X3.x0 indexes, through `txdiscs`) and, since 2026-11-28, the TSV `state` column and `image_check` (below) |
| `txcatalog.py` | identical except the family list, the cache (through `txcache`), the `use` column and one note line |
| `txserver.py` | identical except: the sample catalog, the family names, disc detection through `txdiscs`, four hooks into `txcodec` (active disc, line splitting, drawing), messages, and the disc half of the self-test |
| `txeditor_page.py` | identical except 51 strings (the title, the sidebar sections, the highlighted codes, `ja-jp` for the Japanese source, the output folder, wording) and, since 2026-11-28, the fixes taken from the Episode II page (below) |
| `txtarget.py` | the language table, registry, `normalise_target`, `resolve_target`, `coverage` and the font index are the same code (10 small edits); the build half is new (`langpack`) |

Episode III's own:

| module | does |
|---|---|
| `txdiscs.py` | the disc set: the other disc, build, retail id |
| `txcache.py` | the cache on disk: where, how much, pruning, `tx-cache` |
| `txcodec.py` | display form and checks on `textcodec` / `textpack.FontCheck` / `font.Measurer`; same function names as Episode I's |
| `txfam_core.py` | rows (script strings by code use), keyword links, the traced guides and limits, validation and rebuild of all four families on `textpack.KINDS` |
| `txfam_sb.py`, `txfam_mnu.py`, `txfam_bat.py`, `txfam_sub.py` | the four families (thin) |
| `txsource.py` | the Japanese original, on `align.py` |
| `txspeakers.py`, `txspeakers.json` | Japanese speaker → USA speaker |
| `txscreens.py` | the first screens of a new game in play order, with the rows seen on each (the *Start of the game* group) |
| `txbuild.py` | the build, `tx-build` / `tx-catalog` / `tx-selftest`, the self-tests |

A family returns its change set (`plan`) instead of patching an image
(`apply` on Episode I), because Episode III's objects are written in one
`patch_copy` over both discs.

**Changes to the shared modules since the port (2026-11-21), to fold back
into the Episode I and II editors.** None is specific to this game:

| module | change |
|---|---|
| `txcache.py` (new) | the whole cache: folder, keys, gzip, pruning, clear. Only the folder name and the environment variable are per game |
| `txcatalog.py` | caches through `txcache` under a content hash (`content_id`), not the retail id alone; `use_cache=False` neither reads nor writes; one more dictionary column (`use`) |
| `txsource.py` | caches through `txcache`; changes no ambient disc |
| `txserver.py` | every request runs in the scope of the disc it names, or of the only disc open (`_scope`, `_sole_iso`); `_current()` refuses when two catalogs are loaded, where it used to answer from the last one opened; the in-memory catalog is keyed by the whole set, so a second disc that appears is seen; `GET /tx/project` reads the project and its version under the lock a save holds; `check_one`, the length guides and *Wrap to fit* pass the row's own disc; `_family_rules` calls a family's `check_row` when it has one; *Wrap to fit* keeps a `<…>` tag whole; `GET /tx/cache`, `POST /tx/cache/clear`; `/tx/languages?iso=`; the automatic font in `_target_row_check`, `preview_png` and `target_preview` (each only when `txtarget` has `with_font`) |
| `txtarget.py`, shared half | the language table is computed without looking at any open disc; `native_predicate` keeps the disc it was made for; `auto_font`, `with_font`, `readiness`; `resolve_target` treats a stale `builtin` as the profile's `script-hybrid` and carries `lacking`; the preview pack is keyed by the font file's time and, for scripts whose letters change shape, by the text; the font index is written through `txcache` |
| `txeditor_page.py` | the language list is asked for the open disc and kept per disc; `iso` goes with the custom-language and font requests; the *ready · a few letters added* badge; the setup does not write a font path into the project when the kit's font does the job; the cache item of the Bulk menu; the wording of the limits |
| `txcodec.py` (per game, but the same shape in each) | the open disc and the glyph-code permission are context variables (`disc`, `use_disc`, `set_active`, `glyph_codes`), no longer module globals; `control_errors` (the control-byte rule as a function, so a build can apply it) |
| `txbuild.py` | the rules about the edits run on both build paths (`edit_errors`), the objects are checked before the write (`planned_errors`) and a missing row after it on both paths; two source images with one file name are refused, since the copies are named after them |
| `txdiscs.py` | a remembered pair is checked against both images' size and time; a lone disc is looked for again after ten seconds; a second disc named by hand that is missing, or is the first, is an error |

**2026-11-28, taken from the Episode II editor** (`txserver.py`,
`txeditor_page.py`, `txproject.py`, `txbuild.py`, `txfam_core.py`, `patch.py`,
`gui.py`, `txtarget.py`, `txcodec.py`, `txdiscs.py`, `txcache.py`): the
measuring of lines with new letters (`check_one`, `_stand_in`,
`txcodec.width_warning`), the whole-image check (`txproject.RETAIL_IMAGES`,
`image_check`, keyed here by `txdiscs.own_id` because a retail id covers
both discs; `txserver._classify_discs` and its one-at-a-time read queue),
the read-only rule for a project of another set (`txserver._open_set`, the
page's `projMismatch`), `_NO_DISC_NEEDED`, the TSV state column,
`_named_after`, the lock and `.partial` rules of the build, the per-set read
lock of `txfam_core.load_set` (a cold read no longer makes the lookups of a
set already read wait), longest-prefix language codes (`pa-Arab-PK`), and
the page's own self-test (`txeditor_page.selftest`: the script parses and
its rules hold, run in node). The list is in UPDATES.md.

Not ported: `pseudoloc.py` (it respells Episode I executable-string files
for a pipeline test; Episode III has no such files), the battle-font target
(Episode III's battle HUD letters are pictures, `statfont`), the capital
accent font fix (not needed). Text that is not in the text-export tree is
not in the editor either: strings in the executable, `.xep` files, text
inside pictures (`image-export`), the battle HUD letters.

## What was tested

`python cli.py tx-selftest --iso DISC1.iso [--jp JPDISC.iso] [--scratch DIR]`
runs all of it on your own discs (builds go to clones in the scratch folder,
are read back and deleted). `python cli.py self-test` runs the part that
needs no disc, and the read-only disc checks when `XS3_D1` / `XS3_JP1` are
set; `build.py` runs that from the finished bundle.

Results on the real images, 2026-11-21 (after the five fixes of that day;
`tx-selftest` passes all 13 steps on the USA pair with `--jp`, 194 checks, and
all 11 on the Japan pair, 176 checks):

| check | USA Disc 1 + 2 | Japan Disc 1 + 2 |
|---|---|---|
| rows read, ids unique | 104,003 | 120,645 |
| every script's code read; only strings a show native draws are offered | 715 scripts; 10,015 offered, 73,601 debug prints hidden | 856 scripts; 13,235 offered, 86,561 hidden |
| every keyword's bytes are the `<k…>` word of its line (the retail set against its own links) | 534 keywords, 569 tags | 1,054 keywords, 1,113 tags |
| every offered original encodes back to its own bytes | yes (the 16 Japanese placeholder lines aside) | yes |
| unedited project (25 rows, every family) built | both copies byte-identical to retail, whole-image sha1 | both copies byte-identical |
| builtin-language build, rows of every family and both discs' own chains, one translated keyword tag | 26 of 26 rows read back; the keyword follows its tag; only the 14 planned objects differ, 907 others identical | same checks pass |
| refusals, nothing written: undrawable letter, unknown id, another disc set, a keyword row changed by hand, a removed `<k…>` tag (on both build paths) | all refused | all refused |
| new-letter build with a chosen font | Russian with Arial: text and both fonts written, read back, a line drawn from the patched disc's own font | French with Arial (é, à, ô drawn) |
| **a language that lacks a few letters, no font chosen** | French: `Œuvre, cœur, L'Haÿ, Ÿ` built with DejaVu Sans; the three letters took five new font cells (Œ and œ are two cells wide), each with ink and an advance, read from the patched disc's own font; a keyword `<kœuf>` and its KeyWait string hold the same bytes on the disc | Spanish (ñ ¿ é …) the same way |
| a page past the 16,000-byte limit; a line past its width guide; *Wrap to fit* | refused; warned; a 2,335 px line wrapped to 463 px (guide 469) | refused; warned; 2,575 px to 468 px |
| the app's own server, page → languages → check → wrap → preview → project → Build job → read-back → cache | French with no font, 9 rows of every family and a keyword | Japanese, 9 rows and a keyword |
| two disc sets in one server | 40 interleaved rounds of check / languages / preview per tab over HTTP, and 40 rounds of two threads inside different disc scopes at the same moment: every answer for its own disc; a request naming no disc is refused while two sets are open | (the other tab of the same test) |
| Japanese original paired | 16,024 of the 21,456 rows that are not hidden | — |
| the bundle (`build.py`, macOS) | built with `fonts/` inside; its own `xeno-cli self-test` and `gui --self-test` exit 0 | — |

2026-11-26, after the parity review (docs/panel/xs3-editor-parity-2026-11-26 in
the workspace): `txserver selftest` (fake and USA pair), `selftest-two` (USA +
Japan) and `gui --self-test` pass, with new checks for the project-save
refusals and the whole-project check; in Chrome, a French project created with
no font chosen, a line with œ wrapped, Check project, and a Build of both discs
(119 s; 3 objects changed and read back, 918 untouched). A cold disc read no
longer holds the server lock: a cached set answered in 0.13 s while another
set was being read, and two requests for the set being read shared one read.

The stand-alone package (`python build.py --editor`, macOS, 2026-11-26): an 81 MB
`Xenosaga-III-Translation-Editor.app`; its `xeno-cli self-test` and
`--self-test` exit 0; started through LaunchServices it serves the editor and
sends `/` there, with no extractor link; a French Build of both discs from
inside the app finished in 129 s and read back. First start takes about 16 s
before the page answers.

Also run once by hand: the May 2006 prototype opens and its four families
pass their read checks (101,902 rows; all 715 scripts read by their code,
10,002 script rows offered, 534 keywords; no build was made from it), and a
lone copy of USA Disc 1 in a folder of its own builds as a one-disc project
(11 objects, one image). `patch` warns on such a build that the other disc's
X3.00 no longer matches: translate with both discs present.

In the game (PCSX2 2.9.175, USA Disc 1, New Game): 2026-11-21, one project
each in Hindi, Traditional Chinese, Cherokee and Arabic, built by the editor;
the caption `evt/us/s000100.txt` (about 10 s in) and the first dialogue box
`cf/us/8000.sb#0114` (Blue Testament, about 2 min 25 s in) drawn in each, the
Arabic right to left. The Chinese line showed thin vertical lines between
characters: Han glyphs were drawn at the default px 20, which fills the 20 x 24
cell edge to edge (rows 0-18, columns 0-19), and the game's filtered draw
picked up the neighbouring cells. The Japanese retail font keeps its kanji in
rows 4-18 and columns 1-18. Han, kana and Hangul now default to px 17 on
baseline 17 (`txtarget.RENDER`); rebuilt and booted 2026-11-27, the lines are
gone.

2026-11-28, after the fixes taken from the Episode II editor: `txserver
selftest` (sample catalog, USA pair, Japan pair), `selftest-two`, `txproject
selftest`, `txeditor_page selftest`, `gui --self-test`, `cli self-test` and
`tx-selftest` pass with new checks for each fix. The CRC-32 and size of the
four retail images were computed from the images and are the ones Redump
lists. In Chrome, on the USA and Japan pairs: the picker (✓ only for the
four retail images, two same-size translated copies listed as modded, the
disc tag visible next to a shortened name), the first-read message with its
seconds, a French line with `œ` measured, warned and wrapped, a Greek line
with an estimated width, the grey new-letter note, translation memory and a
two-option choice, a project of the other set opened read-only with its
dialog, a project with a lone-disc id moved with *Use both discs*, lines
typed before a project (put aside, brought back, asked about), the TSV
import of one row with its state, and a code chip clicked into the box. The
Windows rules (a held output, the lock of a process that has ended) were
tested with stand-ins on macOS, not on Windows.

2026-11-28, same route, four projects built by the editor: Arabic and N'Ko
with joining letters closed (Settings screen, caption, first dialogue box),
Arabic with the dialogue line forced into fixed-width cells, and Russian
with the font's own spacing. What each showed, and what was compared, is
under *Joining letters* above. The 2026-11-21 Arabic capture has a gap at
every join; the 2026-11-28 one has none.

Not tested: Disc 2 and the disc swap, the Japanese discs and the prototype in
an emulator; Windows and Linux (the shared modules are the Episode I ones,
which run there, but this port ran on macOS only).
