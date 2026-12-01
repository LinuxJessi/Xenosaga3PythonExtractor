# Translate Xenosaga Episode III into your language

A beginner's guide to the translation editor. No programming needed. If
you can use a web browser and a spreadsheet, you can do this.

You type your translation next to the original text, the editor checks
each line as you go, and one button makes new copies of both game discs
with your text in them. Your original disc images are only ever read.

![The editor translating the opening scene into French: the places in the game on the left, the original lines in the middle, the translation with its preview in the game's font on the right](images/editor/editor-translate-french.jpg)

**In this guide**

1. [What you need](#1-what-you-need)
2. [Start the editor](#2-start-the-editor)
3. [The three kinds of file](#3-the-three-kinds-of-file)
4. [The four steps](#4-the-four-steps)
5. [Translating a line](#5-translating-a-line)
6. [How long can a line be?](#6-how-long-can-a-line-be)
7. [Codes you must keep](#7-codes-you-must-keep)
8. [Saving and backups](#8-saving-and-backups)
9. [Build and test your discs](#9-build-and-test-your-discs)
10. [Two discs, one project](#10-two-discs-one-project)
11. [Working faster](#11-working-faster)
12. [Languages with other alphabets](#12-languages-with-other-alphabets)
13. [The Japanese discs](#13-the-japanese-discs)
14. [Good habits](#14-good-habits)
15. [When something goes wrong](#15-when-something-goes-wrong)
16. [Words used in this guide](#16-words-used-in-this-guide)

Pictures of the editor and of translated builds running in the game are
on the [langkit page](LANGKIT.md). The full reference, with every detail,
is [TRANSLATION-EDITOR.md](TRANSLATION-EDITOR.md). Read this guide first.

---

## 1. What you need

| | |
|---|---|
| **The game** | Your own disc images of *Xenosaga Episode III: Also sprach Zarathustra*, **USA version**: Disc 1 (`SLUS_213.89`) and Disc 2 (`SLUS_214.17`). Each is one `.iso` file of about 4 GB. They must be untouched copies. The kit contains no game data. |
| **A computer** | Windows, macOS or Linux. |
| **Python** | Only if you run the kit from its source instead of the app: version 3.9 or newer, from [python.org](https://www.python.org/downloads/). On Windows, tick **Add Python to PATH** in the installer. |
| **Free disk space** | About 10 GB for each pair of discs you build. On a Mac, or on a Linux drive that can clone files (Btrfs or XFS), building next to the original images takes almost no space. |
| **An emulator** | [PCSX2](https://pcsx2.net/), to look at your translation in the game. |
| **Internet, once** | Only from the source: the first start downloads a few small helper packages. |

The Japanese discs also work as the base; see
[section 13](#13-the-japanese-discs).

## 2. Start the editor

**From the source (any system).** This needs Python (see the table
above).

1. On the kit's GitHub page press the green **Code** button, then
   **Download ZIP**, and unpack it.
2. Open the kit's folder and double-click the translation launcher for
   your system:

   | System | Double-click |
   |---|---|
   | Windows | `translate.bat` |
   | macOS | `translate.command` (first time: right-click, then **Open**) |
   | Linux | `translate.sh` |

3. A text window opens, and then the translation editor opens in your web
   browser. **Leave the text window open** while you work. It is the
   program; the browser page is only its screen. The first start takes a
   minute because it installs its helper packages.

**The app (Windows).** The editor also comes as a download of its own,
`Xenosaga3-Translation-Editor-<version>-win64.zip`, on the kit's
[releases page](https://github.com/LinuxJessi/Xenosaga3PythonExtractor/releases):
unzip it and double-click **Xenosaga-III-Translation-Editor**, with
nothing else to install. The editor is new: the releases up to v0.2.4 do
not have it yet, so use the source until a newer release is out.

To come back another day, double-click the same icon again. The editor
opens at the same address each time (`http://localhost:21389/editor`),
so it remembers your discs and your project. If another program already
uses that port (the number in the address), the editor takes another
one and opens empty. Then pick
the disc again and use **Open…** in step 2 to load your project file;
nothing is lost.

![The editor the first time it opens: four numbered steps across the top and a box that asks for a disc](images/editor/editor-first-run.jpg)

## 3. The three kinds of file

It helps to know which file is which before you start.

| File | Example name | What it is |
|---|---|---|
| **The original discs** | `Xenosaga Episode III (USA) (Disc 1).iso` and `… (Disc 2).iso` | Your untouched game. The editor only reads them. |
| **The project** | `Xenosaga Episode III (USA) (FR).json` | Your translation. A small text file holding what you typed and your language setup. **This is the file to protect and back up.** |
| **The built discs** | a folder such as `Translated (FR)` with both `.iso` files in it | The game with your translation. You can delete the folder and build it again at any time from the files above. |

One project holds one language and covers both discs. For a second
language, make a second project.

## 4. The four steps

The top of the page always shows four numbered steps. The one to do next
is lit.

### Step 1: Disc

Keep both disc images in one folder, or in two folders side by side.
Click **Choose disc…** and pick either one. The editor finds the other
disc by itself, so your project covers both.

The picker lists the Episode III images it finds on your computer, the
untouched ones first, and says which build each one is (USA or Japan). You
can also browse to the file or paste its path. A click on a disc in the
list only selects it. Press **Select**, or double-click the disc, to open
it.

The first time, reading the discs takes about half a minute. After that
the list comes from a cache and opens in a few seconds.

Always pick the originals, never discs you built earlier. Every build
starts again from the originals.

### Step 2: Language setup

Click **New**. Pick your language from the list (you can search by its
English name or its own name). Each language shows one of these labels:

| Label | Meaning |
|---|---|
| **ready** | The game's own font already has every letter you need. Nothing else to do. Spanish, Italian, Portuguese, Dutch, the Nordic languages and many more. |
| **ready · a few letters added** | The game lacks a few letters: French lacks only `œ Œ Ÿ`, German its `„ “` quotes, Polish more (ą ę ł…). The build draws them from DejaVu Sans, a font that comes with the kit, at the size of the game's own letters. Nothing to choose. |
| **new script · font** | The game has none of the letters (Russian, Arabic, Hindi, Korean, Chinese…). The editor draws all of them from a font on your computer. It lists the fonts that have every letter and picks one for you. |

The **Try it** box shows a sentence drawn the way the game will draw it.

![Language setup with Arabic chosen: a list of fonts that have every letter, and a test line drawn right to left with the game's font](images/editor/editor-language-setup-arabic.jpg)

If your language is not in the list, choose **My language isn't listed**
and paste a sentence written in it.

Then press **Next: create the project** and choose where to keep the
project file. The suggested place, next to the discs, is fine.

**The language is locked once you have translated a line.** If you open
Set up… later you can still change the font, but not the language. To
translate into another language, press **New** and make a separate
project. (If you picked the wrong variant by mistake, such as Portuguese
instead of Brazilian Portuguese, switch **Advanced** on at the top right:
the setup then offers to change it anyway and makes a backup first.)

### Step 3: Translate

This is where you spend your time. See the next section.

### Step 4: Build discs

Makes the playable discs. See
[section 9](#9-build-and-test-your-discs).

## 5. Translating a line

The page has three columns.

* **Left: where in the game.** Story (voiced scenes, field dialogue,
  townspeople, choices, narration, system and battle messages, movie and
  event subtitles, the Episode I and II recap), menus, the database, battle
  names and descriptions, and the HaKox mini-game. Click a group to open
  it. The numbers show how many lines are done, for example `3/4,747`.
  You can also list the lines **By speaker**, to do everything one
  character says, or **By file**.
  At the top is **Start of the game**: the first screens a new player
  meets, in the order they come (the Episode II clear data check,
  Settings, the opening scene, the Load screen). Each screen has its own
  count. Translate these first: they are the first lines a test build
  shows you.
* **Middle: the original lines.** Click one. Your translation, once you
  have typed it, appears under the original with an arrow.
* **Right: the line you are working on.** The original at the top, then
  the box where you type, then a picture of both drawn with the game's
  real font. The dashed line in the picture is the edge of the screen for
  that kind of box (for a voiced scene line: where the speaker's portrait
  begins).

Type your translation in the box. Use your normal keyboard: accents,
ñ, ç, « », ¿ and ¡ all work, and the editor stores them the way the game
needs.

| Key | What it does |
|---|---|
| **Enter** | On a one-line original: finished, go to the next line. On an original of several lines: a new line. |
| **Shift+Enter** | A new line inside a one-line text |
| **Ctrl+Enter** (Mac: **Cmd+Enter**) | Finished, go to the next line |
| **Alt+↑ / Alt+↓** | Previous / next line |
| **Esc** | Back to the list. The right side keeps showing the line it showed. Press ↑ / ↓ to move in the list. |
| **↑ / ↓**, then **Enter** | In the list: move, then start typing |

The line under the box always says which keys do what for the open line.

Every line in the list has a coloured dot:

| Dot | Meaning |
|---|---|
| ○ empty | Not translated yet |
| ● green | Translated, no problems |
| ◐ half | A draft filled in for you (see [Working faster](#11-working-faster)) |
| ● orange | Translated, with a **warning**. The discs can still be built. Read the warning. |
| ● red | Translated, with an **error**. The discs cannot be built until you fix it. |
| ▢ locked | Not for typing into. It follows another line (see keywords in [section 7](#7-codes-you-must-keep)). |

Use the search box above the list to find any line by a word in it, and
the drop-down next to it to show only untranslated lines, or only lines
with problems.

**Simple and Advanced.** The page starts in Simple mode, which shows only
what you need to translate. The **Advanced** switch at the top right adds
ids, fonts, byte limits, the spreadsheet (TSV) export and import, the
hidden lines, and the Japanese original beside each line.

## 6. How long can a line be?

Translations are usually longer than the English. Under the box the
editor shows numbers that tell you how you are doing:

| You see | Meaning | What to do |
|---|---|---|
| `38 bytes` | How much room the text takes on the disc. | Nothing. |
| `303 / 469 px wide` | How wide the line is drawn (303), against the widest line that still fits the screen in that kind of box (469, its guide). | Nothing while it fits. |
| a warning that the line is wider than its guide | The game does not wrap dialogue. A wider line makes its window wider than the screen. | Press **Wrap to fit**, or shorten it. |
| `about 480 / 469 px wide (estimate)` | The line is in a new alphabet. Each letter is measured with a stand-in (an `m`; a `W` for Chinese, Japanese and Korean), so the number is rough. | Look at the preview under the box: it shows the real width. |
| `168% of the original's length` | How long your text is when drawn, next to the original. 100% is the same length. | Up to about 150% is normal. Much more: check that screen in the game. |

**Dialogue does not wrap by itself.** Each line is drawn as you typed it,
and the window grows to fit the widest line. Most voiced scene lines have
a guide of 344 px, because the speaker's portrait covers the end of a
wider line. (A speaker shown without a portrait keeps the window's 469 px.)
The guides are 469 px for field boxes and narration, 480 px for choices
and 426 px for what townspeople say. When a
line is wider, a **Wrap to fit** button
appears. It breaks the line at a space so each part fits. (Undo with
Ctrl+Z / Cmd+Z in the box.) You can also break lines yourself, wherever
it reads best.

**Choices are different.** Each line of a choice is one option. A long
option only gets a warning; it is never wrapped, because a new line would
be a new option.

**Menus, the database, battle names and subtitles** have no known width.
The editor shows how long your text is next to the original and warns when
it is much longer. Look at these screens in the emulator.

The honest rule: the editor checks what can be measured, but **only the
game shows what really fits**. Look at long lines in the emulator.

## 7. Codes you must keep

Some lines contain codes that the game reads, not the player. The editor
shows them as small coloured chips in the original text. Your translation
must contain the same codes.

| Looks like | What it is |
|---|---|
| `<f>` | The end of a page of dialogue |
| `<w30>` | A short wait |
| `<l2>` | The number of lines. The build keeps it right for you. |
| `<kWORD>` | A keyword a townsperson waits for (see below) |
| `$col707070;` and other `$…;` | Colour and other settings |
| `%d`, `%s` | A number or a word the game fills in |
| `\31`, `\b` | Codes in menu text |
| `⟦0C⟧` and similar | A control code |

The easy way: **click a chip** in the original text. The code is typed
into your box at the cursor. This also works for codes you cannot type on
a keyboard, such as `⟦0C⟧`.

Or press **Use original**. It copies the original into your box, codes
included. Then replace the words around the codes with your own. You may
move a code to where it belongs in your sentence; do not delete or change
it. If one is missing, the editor tells you which. **Use original** marks
the line as translated (green dot) even though it is still in English.
Replace the English before you build, or press **Clear** if you want to
leave the line for later.

Three more things in dialogue:

* **The speaker's name**, such as `[Blue Testament]` at the start of a
  line. The game shows it in the name box. Translate the name and keep the
  brackets.
* **Keywords.** Some townspeople wait for a word you pick in their line.
  It is written as `<kWORD>`. Translate the word **inside the tag**. The
  build then writes the keyword itself to match, so the two always agree.
  The keyword has its own locked row in the list; you never type there.
  When the same keyword is in two or three lines, write it the same way in
  each; the editor names the other lines while you type.
* **Choices.** Each line of a choice is one option. Keep the same number
  of lines: the game acts on the number of the option picked. A choice with
  another number of lines is an error.

## 8. Saving and backups

* **It saves by itself**, a moment after every change. The top of the
  page says `saved` with the time. You can also press **Save** or Ctrl+S
  (Mac: Cmd+S).
* If it ever says **save failed**, read the message (see
  [section 15](#15-when-something-goes-wrong)). The editor tries again
  by itself, first after a few seconds, then about once a minute. Your
  work stays on the page meanwhile. The editor will not open another
  project while your last change is not saved.
* If the project file was moved or deleted while it was open, the editor
  says **file gone** and asks. **Save it again here** writes it back
  where it was.
* **Backups** (top right) keeps older copies of your project in a folder
  next to it, named `<project> backups`:
  * an **automatic** copy about every ten minutes while you work;
  * a **checkpoint** whenever you ask, with a name you choose, such as
    "End of chapter 2". Checkpoints are never deleted.
  * **Restore…** brings an old copy back. It first keeps a copy of how
    things are now, so you can undo a restore.
* These backups live on the same drive as the project. For real safety
  use **Save a copy elsewhere…** now and then, to a USB stick or a
  cloud folder.

## 9. Build and test your discs

1. Click **Build…** (step 4). A panel opens at the bottom.
2. Check the output folder. The suggestion, a new folder next to the
   original images, is fine. Both new discs are written into it under
   their original names.
3. Click **Check project** if you like. It runs the build's own checks
   over the whole project and writes nothing. Each line it refuses is a
   link you can click.
4. Click **Build** and watch the log. Build runs the same check first.
   Both discs take about two minutes.

If any line has an error, nothing is built and the log lists the lines.
Click a line in the log to jump to it. Warnings do not stop a build.

When the build ends, the editor reads every changed file back out of the
new discs and compares it with what it meant to write, so you know the
text went in correctly. A build that is refused or fails leaves no
half-made file behind. (One case keeps files: finished discs that could
not take their names because another program had the old ones open. The
message says which file to rename; check that both discs are the new
ones before you play.)

**Then look at it in the game.** Open the new Disc 1 in PCSX2 and visit
a few screens you translated. PCSX2 needs its own setup once; its site
explains it. Then choose **System ▸ Start File** (or drag the file onto the
PCSX2 window) and pick the Disc 1 in your **output folder**, not the
original. The editor proves the text is on the discs; only the game shows
how it looks. Build early and look often.
Don't wait until everything is translated.

The quickest lines to see are in **Start of the game**, at the top of
the left column. It lists the first screens in the order you meet them.
Choose NEW GAME on the title screen: the Episode II clear data question
comes first (answer **No** unless you have a finished Episode II save),
then Settings, then the opening scene, whose first voiced line comes a
little over two minutes in. The Load screen is the other way in, through
CONTINUE. The words NEW GAME, CONTINUE and DATA on the title screen are a picture,
so they stay as they are.

To change something, fix it in the editor and build again. Tick
**replace if it exists** to reuse the same folder.

## 10. Two discs, one project

Almost all of the text is the same on both discs. Each disc also has its
own movie subtitles. One project covers all of it, and one build writes
both discs.

If the editor finds only one disc, it says so above the list. The project
then covers that disc alone. When you later put the other disc next to it
and open the set, the editor offers **Use both discs**, and the project
carries on with both.

A project belongs to the discs it was made for. If you open it with
another set (the Japanese discs instead of the USA ones, for example), it
is read only: you can look and export, and nothing is changed or saved.

## 11. Working faster

**Translation memory.** Many lines repeat ("Yes", "No", item names).
When you finish a line, the editor copies your text to every untranslated
line with the same original, as a **draft** (half dot). This includes
lines in other groups and other kinds of text. Drafts are built into the
discs like any translation. Open one and press **Accept draft** when you
have checked it fits there too. You can turn this off in the **Bulk**
menu.

**Translate a whole group outside the editor.** In the **Bulk** menu:

1. Pick a scene, a file or a table inside a category.
2. **Copy group for translation** puts the untranslated lines of the
   open group on your clipboard, numbered: `[1] text`, `[2] text`… A `⏎`
   marks a line break.
3. Paste them into any other tool, translate, and keep the numbers.
4. **Paste translations into group** reads them back and shows each line
   before it is applied.

Paste back into the same group, **before** you translate other lines of
that group by hand. The numbers count the untranslated lines, so they
shift when you do.

**Spreadsheets.** With **Advanced** on, the Bulk menu can export the
whole project as a TSV file (open it in Excel, LibreOffice or Google
Sheets) and import it again. Each line carries its own id, so this is
the safest way for long work outside the editor.

**Import TSV…** works in two steps. **Check** reads the file and says
how many lines are new and how many would replace a translation you
already have. Nothing is changed yet. The button then says **Import N
rows**. Before it replaces any of your lines, the editor makes a
checkpoint named "before TSV import", so you can go back.

The file has four columns: id, source, translation and state (done or
draft). A file with three columns works too, and anything after the
fourth column (your own notes) is left out. On import, a line with the
same text as in the project takes the state written in its row, so you
can mark checked drafts `done` in the spreadsheet; with no state column
it keeps its state. A line you changed in the
spreadsheet becomes a draft: check it in the editor and press **Accept
draft**.

## 12. Languages with other alphabets

The editor handles Cyrillic, Greek, Arabic, Hebrew, Hindi, Thai, Korean,
Chinese, Japanese, Cherokee, Georgian and many more: 382 languages are
listed.

* **You need a font file** on your computer that has your letters. The
  setup finds suitable ones. Free
  [Noto fonts](https://fonts.google.com/noto) cover almost every script.
* **Keep that font.** The project remembers where the font file is. If
  you move to another computer, install the same font there and pick it
  again in Set up….
* **Large alphabets have room.** The game's font has 174 free places for
  new letters. An alphabet or a syllabary fits. When a project needs more
  (Korean, Chinese, Japanese, Amharic, a whole game in Hindi), the build
  opens the part of the font the Japanese release keeps its kanji in,
  which gives about 3,400 places. You don't need to do anything: **Check
  project** tells you ahead of time, and the build log says so.
* **Joining letters touch.** In Arabic, N'Ko, Syriac and the other
  scripts whose letters join, each letter is drawn up to the edge of its
  neighbour, so a word reads as one stroke. Letters that do not join the
  letter after them (alef, dal, reh, waw) keep a small gap there, as in
  print. The
  preview shows what the game shows. This is on by itself; with
  **Advanced** on, Set up… has a **letters touch (joining scripts)** box
  to switch it off.
* **Right-to-left languages** (Arabic, Hebrew, Persian…) are put in the
  right order when you build.
* **Widths are estimates** for letters drawn from a font, until the
  build. The preview under the box shows the real shape and width.

Pictures of Hindi, Chinese, Arabic, Cherokee and Korean running in the
game are on the [langkit page](LANGKIT.md#new-alphabets).

## 13. The Japanese discs

You can pick the Japanese discs (`SLPS_256.40` / `SLPS_256.41`) in step 1
instead of the USA ones. The editor then translates from the Japanese
text, and it says so at the top.

* **The Japanese font has no accented Latin letters.** Spanish, French or
  German on the Japanese discs are "ready · a few letters added": the
  build draws the accents from DejaVu Sans, as it does for French on the
  USA discs.
* A project made for the Japanese discs belongs to them, and one made for
  the USA discs belongs to those.

For most languages, the USA discs are the easier base.

**The Japanese text as a help.** With the USA discs as the base, Advanced
can show the Japanese original above each English line. In Set up…,
under **Translate from**, choose a Japanese disc. The first time, pairing
the two sets takes a moment. It is then saved, so the next start is quick.

## 14. Good habits

* **Make the project before you type.** Lines typed before a project
  exists live only in the browser tab. The editor warns you if you try
  to leave the page with such lines. When you then make or open a
  project, they go into it, and if the project already has a different
  translation of a line, the editor asks which one to keep.
* **Use one browser tab** for a project.
* **Wait for `saved`** before you close the tab or switch projects.
* **Name a checkpoint** before any big step: a paste, an import, a
  restore.
* **Build small and look in the emulator** early.
* **Never use built discs as the "originals"** in step 1.
* After you switch to a different project, check the output folder and
  the **replace if it exists** box before you build, so you don't
  replace another language's discs.

## 15. When something goes wrong

| What you see | What to do |
|---|---|
| The launcher window closes at once, or says Python is missing | Install Python 3.9 or newer, then run the launcher again. On Windows, tick **Add Python to PATH**. |
| "Could not install the requirements automatically" | The first start needs internet. On Ubuntu/Debian also run `sudo apt install python3-venv`. |
| The browser page says it cannot connect | The text window was closed. Run the launcher again. |
| The editor opens empty | It got a different address this time (another program used port 21389). Pick the disc again and **Open…** your project. |
| My disc is not in the list | Click **Choose disc…** and browse to the file, or paste its full path into the path box. |
| The note above the list says the other disc was not found | Put both images in one folder (or in two folders side by side), then choose the disc again. |
| The banner says the project is for other discs, and nothing saves | The project is read only on these discs. Open the discs it was made for ([section 10](#10-two-discs-one-project)). |
| "the game's font has no letter for …" under a line | The game cannot draw that letter in your language setup. Use another letter, or open Set up… and choose a font that has it. |
| A warning that tags or codes differ from the original | A code is missing or changed. Click its chip in the original, or press **Use original** and translate around the codes ([section 7](#7-codes-you-must-keep)). |
| A keyword warning that names other lines | Write the word inside `<k…>` the same way in each of the lines it names. |
| "this choice has N options, one per line" | Keep one line per option, as in the original. |
| A line is wider than its guide | A warning only. Press **Wrap to fit** or shorten it, then look at it in the game. |
| "save failed" | Your work is still on the page. Do not close or reload it. Check that the drive is connected and not full; the editor tries again by itself. If it keeps failing, use **Backups ▸ Save a copy elsewhere…**. |
| "file gone" next to Save | The project file was moved or deleted. Press **Save it again here** in the box that opens. |
| "not enough free space" | A build needs about 10 GB unless the output is on the same drive as the originals and that drive can clone files (APFS on a Mac; Btrfs or XFS on Linux). Free some space, or build onto another drive. |
| The Build says 1 error but the list is empty | The line is a hidden one. Switch **Advanced** on, tick **Show hidden lines** in the Bulk menu, then filter by **Errors only**. |
| The text looks wrong in the game | Text runs out of its box: shorten it. A letter is missing or odd: tell us which line, in a GitHub issue. |

If you are stuck, open an issue on the kit's
[GitHub page](https://github.com/LinuxJessi/Xenosaga3PythonExtractor/issues).
Say what you clicked, and copy the exact message.

## 16. Words used in this guide

| Word | Meaning |
|---|---|
| **ISO, disc image** | One big file that is a copy of a game disc. |
| **Retail, original** | Your untouched copy of the discs. |
| **Disc set** | Disc 1 and Disc 2 of the same version of the game. |
| **Project** | The small `.json` file with your translation. |
| **Build** | Make new disc images with your translation in them. |
| **Line, row** | One piece of game text: a sentence of dialogue, an item name, a menu word. |
| **Group** | Lines that belong together: one scene, one file, one table. |
| **Bytes** | How much room text takes on the disc. A plain letter is one byte. |
| **px (pixels)** | Dots on the screen. Used to measure how wide a line is drawn. |
| **Guide** | The widest a line can be and still fit the screen in its kind of box. |
| **Draft** | A line filled in for you from the same original elsewhere. Check it, then accept it. |
| **Code, tag** | Instructions for the game inside a line. Keep them. |
| **Keyword** | A word in a townsperson's line that the game waits for you to pick. |
| **Font** | The shapes of the letters. The game has its own; other alphabets borrow one from your computer. |
| **TSV** | A spreadsheet saved as plain text, one line per row. |
| **Emulator** | A program (PCSX2) that plays PlayStation 2 games on a computer. |
