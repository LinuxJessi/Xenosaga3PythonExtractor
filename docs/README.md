# Documents

Every page in this folder, grouped by what you want to do. Each page starts
with a plain explanation and keeps the technical detail further down. The
kit's front page is [../README.md](../README.md); what changed and what to
re-run is in [UPDATES.md](UPDATES.md).

**What has been tried in the game.** Four kinds of disc written by the kit
have been booted in PCSX2, the PS2 emulator (2026-11-20: a same-size text
edit, Arabic, Japanese on the USA disc, a grown file), and the translation
editor's builds since then in more languages ([LANGKIT.md](LANGKIT.md)).
Everything else on the write side is tested on disc copies and in previews
only. [MODDING.md](MODDING.md) has the table; each page says what is and is
not verified.

## Get started

| Document | What it covers |
|---|---|
| [INSTALL.md](INSTALL.md) | Install the kit on Windows, macOS or Linux, and what to do when Windows warns |
| [MANUAL-PIPELINE.md](MANUAL-PIPELINE.md) | The older 7-Zip pipeline, step by step |

## Look at the game

| Document | What it covers |
|---|---|
| [BROWSING.md](BROWSING.md) | Turn your discs into pictures, music, movies, models and text you can open, and which folders to look in first |
| [BLENDER.md](BLENDER.md) | Look at the game's 3D models in Blender, with a ready-made `.blend` in one step, and fixes for common surprises |
| [MOTION.md](MOTION.md) | The characters' animations in Blender, and how the kit decodes them |
| [MUSIC.md](MUSIC.md) | The soundtrack as WAV files with its loop points, plus voices and sound effects |
| [DIALOGUE.md](DIALOGUE.md) | Read and listen to the whole script, scene by scene, with each line's voice clip |
| [MODELS.md](MODELS.md) | How the game stores its 3D models, in plain words and then in full detail |
| [disc-catalog.md](disc-catalog.md) | Every kind of file on the discs: what it is and where the game uses it |
| [chr-txy-format.md](chr-txy-format.md) | The texture format inside character packages and effect files, byte by byte |
| [FORMATS.md](FORMATS.md) | The byte layout of every format the kit reads or writes, for people writing their own tools |

## Translate and add new alphabets

| Document | What it covers |
|---|---|
| [TRANSLATING-GUIDE.md](TRANSLATING-GUIDE.md) | A beginner's guide to the translation editor, from the first double-click to your translation running in the game |
| [LANGKIT.md](LANGKIT.md) | The translation editor in pictures, and the languages already seen in the game |
| [TRANSLATION-EDITOR.md](TRANSLATION-EDITOR.md) | The full reference for the translation editor: every list, check and build step |
| [TRANSLATING.md](TRANSLATING.md) | Translate with the command line (`text-export` / `text-import`), and the rules the kit follows when it writes text back |
| [SCRIPTS.md](SCRIPTS.md) | Put a new alphabet into the game from the command line: Arabic, Hindi, Japanese on the USA disc, and others |
| [FONT.md](FONT.md) | The game's fonts: take them out as pictures, put them back, and how new letters are added |

## Mod and write back

| Document | What it covers |
|---|---|
| [MODDING.md](MODDING.md) | Start here: everything the kit can change, which page explains it, and how far each has been checked in the game |
| [REPACK.md](REPACK.md) | Put changed files back onto copies of your discs with `patch`, and how the kit keeps them bootable |
| [MODDING-CHARACTERS.md](MODDING-CHARACTERS.md) | Recolour or repaint a character, from three commands to a hex editor |

## Cutscenes

| Document | What it covers |
|---|---|
| [FMV-HD-SCHEME.md](FMV-HD-SCHEME.md) | Repackaging upscaled `.sfd` cutscenes so the PS2 engine plays them |
| [FMV-RELOADER.md](FMV-RELOADER.md) | Design of an external HD cutscene player for PCSX2 (scaffold; blocked on the FMV-active signal) |

## The discs' story

| Document | What it covers |
|---|---|
| [FINDS.md](FINDS.md) | Leftovers on the discs: debug switches, cheat codes in the mini-game, test files, what the prototype has that retail lost |
| [HISTORY.md](HISTORY.md) | When each disc was built and mastered, the three builds, and what changed from Episode I to III |

## Kit

| Document | What it covers |
|---|---|
| [CODEBASE.md](CODEBASE.md) | How the code is organized, for people who want to read or change it |
| [UPDATES.md](UPDATES.md) | Change log, newest first, with what to re-run |
| [security.md](security.md) | Why Windows SmartScreen warns about the pre-built `gui.exe`, and how to check it |
