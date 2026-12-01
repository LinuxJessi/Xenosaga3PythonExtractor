"""txscreens.py — the start of the game, screen by screen, for the translation editor.

A translator who boots a build sees the first few screens long before any
dialogue of their own choosing. Every line on them is in the catalog, spread
over the menu file, one event caption and one scene script. This table lists
them in play order, so the editor can show a "Start of the game" group. It
also names the words on these screens that are pictures, not text.

How it was checked (USA Disc 1, PCSX2 2.9, 2026-11-28, one boot):

* A marked build (the editor's own build path, ``cli.py tx-build``) put its
  row number into every candidate row of ``mnu\\us\\menutext.txd`` (0030-0045,
  0116, 0117, 0158-0160, 0410-0440, 0449, 0600-0671, 0820-0834), into the
  opening caption and into the voiced lines of ``cf\\us\\8000.sb``. Each screen
  below was walked on it; a row is in a screen's first list only if its number
  was read off that screen. Two exceptions, read by their text: the pause box
  (0344, the only row with these words) and Display Adjustment (0320-0324, one
  block of the file: 0320 and 0324 are the only rows with their words, and its
  Cancel and Default did not carry the marks of 0604 and 0416).
* That build answered: Yes / No is 0116 / 0117 on all three prompts (clear
  data, Quit settings, Load the game); OK is 0030 and Skip is 0158; the Load
  list says 0619 for "Unable to load." (0621, the same words, was not seen and
  is not listed).
* The opening: the caption was read with its mark; of the thirteen voiced lines,
  0114, 0116, 0118, 0120, 0126, 0128, 0130, 0133, 0135 and 0137 were read off
  their boxes (each waits for ○); 0122, 0124 and 0131, between them in the
  same scene, passed between two captures.
* The Settings screen of a new game has four rows (0410, 0411, 0412, 0414).
  Cursor Memory, Default, Game Controls and Message Skip (0413, 0416-0418 and
  their help lines) were not on it, so they are not listed.
* NEW GAME, CONTINUE, DATA and DISC 1 did not change although 0617 "DATA" was
  marked: they are the picture ``mnu\\<lang>\\titleobj.xtx`` (read from the
  disc: it holds exactly these words and DISC 2; docs/UPDATES.md names the
  code that draws it, OV01.OVL FUN_00a810a0). The logo and the copyright line
  are ``mnu\\<lang>\\title1.png``.

Not seen, so in the second list ("more") of their screen, or left out:

* the power-on messages of ``devchk.txd`` (no memory card, no room, no
  controller, progressive display): the walk had a card and a controller;
* the other outcomes of the clear data check and of loading (data found,
  card missing or unformatted, load failed);
* what DATA on the title screen is for. It opens the same Load screen with
  Skip in place of Cancel; the walk did not load a file from it.

The Japan discs keep the same files under ``jp`` with the same row numbers
(read side by side, not booted). A screen is left out of a catalog that lacks
one of its seen rows or files, so nothing is mapped by guess.
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

# ``xx`` is the language folder (the engine's own token, region.lpath): us or jp
M = "mnu:mnu/xx/menutext.txd#"
D = "mnu:mnu/xx/devchk.txd#"
CAPTION = "@sub:evt/xx/s000100.txt"          # every shown row of the file
VOICED = "@sb:cf/xx/8000.sb?event"           # every shown voiced line of the file


def _mm(*nums: int) -> List[str]:
    return [f"{M}{n:04d}" for n in nums]


def _dc(*nums: int) -> List[str]:
    return [f"{D}{n:04d}" for n in nums]


# (key, screen name as the editor shows it, how to get there, rows seen on it in
#  the game, rows of the same screen that the walk did not show: other answers,
#  errors — inferred from their text)
SCREENS: List[Tuple[str, str, str, List[str], List[str]]] = [
    ("power", "Power on → memory card and controller messages",
     "before the title, only when no memory card (or no room on it) or no controller is found; "
     "not seen in the walk",
     [], _dc(1, 2, 3, 4, 0, 6, 5, 15, 10, 11)),
    ("title", "Title screen",
     "after the logos. NEW GAME, CONTINUE, DATA and DISC 1 are a picture (see Not in this editor)",
     [], []),
    ("clear", "New Game → Episode II clear data check",
     "NEW GAME on the title screen; Yes opens Data Check",
     _mm(820, 821, 822, 824, 116, 117, 825, 30, 158,
         827, 607, 602, 603, 604, 826, 31, 828),
     # clear data found; the card messages of a slot with no card or an unformatted one
     _mm(829, 830, 834, 657, 652, 654)),
    ("settings", "Settings",
     "after the clear data check (No, or Skip)",
     _mm(833, 410, 433, 432, 411, 430, 431, 412, 414, 420, 421, 422, 424, 30, 43),
     []),
    ("display", "Settings → Display Adjustment",
     "○ on Display Adjustment",
     _mm(324, 320, 30, 322, 323),
     _mm(321)),
    ("begin", "Finish Settings",
     "× on the Settings screen; Yes starts the game",
     _mm(831, 116, 117, 832, 30, 31),
     []),
    ("opening", "Opening scene",
     "after Finish Settings: the caption after a few seconds, the first voiced line after about "
     "2 min 20 s; START shows the pause box",
     [CAPTION] + _mm(344) + [VOICED],
     _mm(343)),
    ("load", "Continue → Load",
     "CONTINUE on the title screen; ○ on an empty file says there is no save data",
     _mm(601, 607, 602, 603, 604, 651, 30, 31, 32, 606, 609, 610, 611, 619, 659, 671),
     # "Load the game?" was read on this screen reached through DATA (below); then the card messages
     _mm(624, 116, 117, 662, 657, 652, 654, 664, 666, 668, 670)),
    ("data", "Data → Load",
     "DATA on the title screen: the same Load screen, with Skip in place of Cancel; ○ on a saved file asks to load it",
     _mm(601, 607, 602, 603, 158, 651, 30, 32, 606, 609, 610, 611, 619, 659, 31, 624, 116, 117, 662),
     _mm(671)),
]

# Words on these screens that are pictures. Each is a file imagetext.collect()
# finds (image-export / image-import; MODDING.md: checked on disc copies, not booted).
# (screen key, disc path with the language token, what is seen on this screen)
PICTURES: List[Tuple[str, str, str]] = [
    ("title", "mnu\\xx\\titleobj.xtx", "NEW GAME, CONTINUE, DATA, DISC 1 (the same picture holds DISC 2)"),
    ("title", "mnu\\xx\\title1.png", "the Xenosaga EPISODE III logo with its subtitle, and the copyright line"),
]

_LANG_RE = re.compile(r"^mnu:mnu/([^/]+)/menutext\.txd#")


def lang_of(rows) -> Optional[str]:
    """The language folder of this catalog (us, jp), read off its menu rows;
    None when it has no menutext.txd (the sample catalog, another game)."""
    for r in rows:
        m = _LANG_RE.match(r["id"] if isinstance(r, dict) else r)
        if m:
            return m.group(1)
    return None


def _expand(ids: List[str], index: Dict[str, dict], lang: str, strict: bool) -> Optional[List[str]]:
    """Row ids for this catalog. ``@fam:path`` stands for every shown row of
    that file (no hide reason, not locked), ``@fam:path?use`` for those whose
    ``use`` is that word, in catalog order. ``strict``: None when a listed id
    or a whole file is not in the catalog (the screen is then left out)."""
    out: List[str] = []
    for i in ids:
        i = i.replace("/xx/", f"/{lang}/")
        if i.startswith("@"):
            path, _, use = i[1:].partition("?")
            got = [rid for rid, r in index.items()
                   if rid.startswith(path + "#") and not r.get("hide") and not r.get("lock")
                   and (not use or r.get("use") == use)]
            if strict and not got:
                return None
            out += got
        elif i in index:
            out.append(i)
        elif strict:
            return None
    return out


def screens_for(rows: List[dict]) -> List[dict]:
    """[{key, name, how, ids, more}] for this catalog, in play order: ``ids``
    were seen on the screen in the game, ``more`` are inferred. A screen that
    lacks one of its seen rows here is left out; so is one with no rows and no
    picture. Used by the server (decorate) and sent to the page."""
    lang = lang_of(rows)
    if not lang:
        return []
    index = {r["id"]: r for r in rows}
    with_pictures = {k for k, _, _ in PICTURES}
    out = []
    for key, name, how, seen, more in SCREENS:
        ids = _expand(seen, index, lang, True)
        if ids is None:
            continue
        extra = _expand(more, index, lang, False) or []
        if not ids and not extra and key not in with_pictures:
            continue
        out.append({"key": key, "name": name, "how": how, "ids": ids, "more": extra})
    return out


def pictures(rows: List[dict]) -> List[dict]:
    """The picture text of the start-up screens: [{screen, file, seen}]."""
    lang = lang_of(rows)
    if not lang:
        return []
    names = {k: n for k, n, *_ in SCREENS}
    return [{"screen": names[key], "file": path.replace("\\xx\\", f"\\{lang}\\"), "seen": seen}
            for key, path, seen in PICTURES]


def decorate(rows: List[dict]) -> List[dict]:
    """Set ``screen`` (the first start-up screen a row is on) on the catalog's
    rows, in place. Returns the screens table."""
    table = screens_for(rows)
    index = {r["id"]: r for r in rows}
    for s in table:
        for rid in s["ids"] + s["more"]:
            index[rid].setdefault("screen", s["name"])
    return table


def wire(rows: List[dict]) -> dict:
    """What the page gets with the catalog: the screens and the picture list."""
    return {"screens": screens_for(rows), "pictures": pictures(rows)}


def _fake_rows(lang: str = "us") -> List[dict]:
    rows = [{"id": i.replace("/xx/", f"/{lang}/")} for s in SCREENS for i in s[3] + s[4] if not i.startswith("@")]
    seen, out = set(), []
    for r in rows:
        if r["id"] not in seen:
            seen.add(r["id"])
            out.append(r)
    out += [{"id": f"sub:evt/{lang}/s000100.txt#L0", "hide": "style line"},
            {"id": f"sub:evt/{lang}/s000100.txt#L1"},
            {"id": f"sb:cf/{lang}/8000.sb#0001", "use": "box"},
            {"id": f"sb:cf/{lang}/8000.sb#0113", "use": "resource", "hide": "identifier"},
            {"id": f"sb:cf/{lang}/8000.sb#0114", "use": "event"},
            {"id": f"sb:cf/{lang}/8000.sb#0116", "use": "event"}]
    return out


def selftest(iso: Optional[str] = None, isos: Optional[List[str]] = None) -> int:
    """The table's own checks (no disc), then the disc checks for ``iso`` (and
    every image of ``isos``)."""
    fails = 0

    def chk(cond, what):
        nonlocal fails
        print(("ok   " if cond else "FAIL ") + what)
        fails += 0 if cond else 1

    keys = [s[0] for s in SCREENS]
    chk(len(keys) == len(set(keys)), "screen keys are unique")
    chk(len({s[1] for s in SCREENS}) == len(SCREENS), "screen names are unique (the page keys its nodes by name)")
    for key, path, _ in PICTURES:
        chk(key in keys, f"picture {path} names a screen ({key})")
    clear = next(s for s in SCREENS if s[0] == "clear")
    chk(M + "0116" in clear[3] and M + "0117" in clear[3] and M + "0030" in clear[3] and M + "0158" in clear[3],
        "clear data check: Yes/No 0116/0117, OK 0030, Skip 0158")
    sett = next(s for s in SCREENS if s[0] == "settings")
    chk(not {M + "0413", M + "0416", M + "0417", M + "0418"} & set(sett[3] + sett[4]),
        "Settings lists the four rows of a new game, not the rows only the Options menu has")
    for lang in ("us", "jp"):
        fake = _fake_rows(lang)
        table = decorate(fake)
        by = {r["id"]: r for r in fake}
        m = M.replace("/xx/", f"/{lang}/")
        chk([s["key"] for s in table] == keys, f"{lang}: every screen is kept, in play order")
        op = next(s for s in table if s["key"] == "opening")
        chk(op["ids"] == [f"sub:evt/{lang}/s000100.txt#L1", m + "0344", f"sb:cf/{lang}/8000.sb#0114",
                          f"sb:cf/{lang}/8000.sb#0116"],
            f"{lang}: the opening is the shown caption, the pause box, then the voiced lines only ({op['ids']})")
        chk(by[m + "0116"]["screen"] == "New Game → Episode II clear data check",
            f"{lang}: a row on several screens is labelled with the first one in play order")
        w = wire(fake)
        chk(len(w["pictures"]) == len(PICTURES) and all(f"\\{lang}\\" in p["file"] for p in w["pictures"])
            and all(p["screen"] == "Title screen" for p in w["pictures"]),
            f"{lang}: wire() carries the pictures with this disc's paths")
    # leave a screen out rather than guess
    fake = [r for r in _fake_rows() if r["id"] != M.replace("/xx/", "/us/") + "0833"]
    got = [s["key"] for s in screens_for(fake)]
    chk("settings" not in got and "clear" in got, "a screen that lacks one of its seen rows is left out, the others stay")
    fake = [r for r in _fake_rows() if not r["id"].startswith("sub:evt/")]
    chk("opening" not in [s["key"] for s in screens_for(fake)], "a screen whose file is not on the disc is left out")
    chk(wire([{"id": "sb:cf/us/fake.sb#0001"}]) == {"screens": [], "pictures": []},
        "a catalog without menutext.txd gets no table")
    for one in ([iso] if iso else []) + list(isos or []):
        _disc_checks(one, chk)
    print(f"{'FAIL' if fails else 'ok'}: txscreens selftest ({fails} failed)")
    return 1 if fails else 0


def _disc_checks(iso: str, chk) -> None:
    import txcatalog
    cat = txcatalog.build_catalog(iso)
    rows = cat["rows"]
    index = {r["id"]: r for r in rows}
    lang = lang_of(rows)
    chk(bool(lang), f"the catalog's language folder is found ({lang})")
    if not lang:
        return
    listed = [i.replace("/xx/", f"/{lang}/") for s in SCREENS for i in s[3] + s[4] if not i.startswith("@")]
    missing = [i for i in listed if i not in index]
    chk(not missing, f"every listed row is in the disc's catalog ({missing[:5]})")
    closed = [i for i in listed if index.get(i, {}).get("hide") or index.get(i, {}).get("lock")]
    chk(not closed, f"no listed row is hidden or locked ({closed[:5]})")
    table = screens_for(rows)
    got = [s["key"] for s in table]
    chk(got == [s[0] for s in SCREENS], f"every screen is kept on this disc, in play order ({got})")
    with_pictures = {k for k, _, _ in PICTURES}
    empty = [s["key"] for s in table if not (s["ids"] or s["more"]) and s["key"] not in with_pictures]
    chk(not empty and all(s["ids"] for s in table if s["key"] not in ("power", "title")),
        f"every screen has rows (the title has pictures, the power-on messages are inferred) ({empty})")
    op = next((s for s in table if s["key"] == "opening"), {"ids": []})
    chk(len(op["ids"]) >= 14 and op["ids"][0].startswith(f"sub:evt/{lang}/s000100.txt#")
        and f"sb:cf/{lang}/8000.sb#0114" in op["ids"],
        f"the opening has its caption and the voiced lines of 8000.sb ({len(op['ids'])} rows)")
    copy = [dict(r) for r in rows]
    decorate(copy)
    n = sum(1 for r in copy if r.get("screen"))
    chk(n == len({i for s in table for i in s["ids"] + s["more"]}), f"decorate() labels each listed row once ({n} rows)")
    try:
        import imagetext
        from disc import Disc
        with Disc(iso) as d:
            have = {it.path for it in imagetext.collect(d, lang) if it.kind in ("xtx", "png")}
        lost = [p["file"] for p in pictures(rows) if p["file"].lower() not in have]
        chk(not lost, f"every listed picture is a file image-export finds on this disc ({lost})")
    except Exception as exc:                # noqa: BLE001 - the picture reader is another module's
        chk(False, f"the picture files could not be checked: {type(exc).__name__}: {exc}")


def self_test() -> int:
    """cli.py ``self-test``: the table's own checks, then the disc checks for
    the images named by XS3_D1 / XS3_JP1 (SKIP when unset)."""
    import os
    isos = []
    for label, var in (("USA", "XS3_D1"), ("Japan", "XS3_JP1")):
        if os.environ.get(var):
            isos.append(os.environ[var])
        else:
            print(f"SKIP txscreens disc checks ({label}): {var} is not set")
    return selftest(None, isos)


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    if args[:1] == ["selftest"]:
        iso = args[args.index("--iso") + 1] if "--iso" in args else None
        sys.exit(selftest(iso))
    print(__doc__)
