"""txproject.py — the translation editor's project file, TSV and paste formats.

A translation project is a small JSON file that holds ONLY what the
translator typed, keyed by the catalog row ids (which are retail-relative:
in-game path + the container's own string key, see txfam_core). It never stores an encoded
or re-exported tree, because re-exporting a patched disc gives misleading
budgets and moved keys; every build starts again from the retail image the
project is pinned to (``retail_id``).

    {"format": 1, "language": "fr", "retail_id": "<sha1>",
     "translations": {id: {"text": str, "state": "draft"|"done"}},
     "target": {...}}            # optional, see txtarget.normalise_target

Three text interchange formats live here so the server and the page agree
on one definition:

* TSV: ``id <TAB> source <TAB> translation <TAB> state`` with ``\\n``, ``\\t``
  and ``\\\\`` escapes, for spreadsheets and CAT tools (three columns are read too).
* The numbered "group paste" block used by the editor's "Copy group for
  translation" / "Paste translations into group" buttons: one line per
  string, ``[n] text``, with internal line breaks written as ``⏎``. Machine
  translators and chat assistants keep ``[n]`` markers and a symbol like ``⏎``
  far more reliably than they keep blank-line structure, and when they do
  re-wrap a long line the continuation is simply joined back with a space.

Run ``python3 txproject.py selftest --iso RETAIL`` to check the formats
round-trip and that the retail id can be computed (read-only).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

FORMAT = 1
STATES = ("draft", "done")
NEWLINE_MARK = "\u23ce"          # ⏎
BOOT_ELF = "SLUS_213.89"         # Xenosaga Episode III (USA) Disc 1; any build txdiscs knows is accepted


class ProjectError(ValueError):
    pass


# ---------------------------------------------------------------------------
# retail id
# ---------------------------------------------------------------------------

def retail_id(iso_path: str) -> str:
    """sha1 over the disc set ``iso_path`` belongs to (``txdiscs.pair``: Disc 1
    + Disc 2 when the other disc is found): per disc its number, the boot
    executable's name and sha256, and the sha1 of every X3.x0 index.

    An index entry records each object's sector and size, so a kit import
    that moves an object or changes its length shows up here, as does a
    patched executable. A same-length, in-place replacement of an object is
    still invisible; nothing short of hashing the whole image catches that.
    Either disc of a pair gives the same id; a disc opened alone gives
    another (its catalog lacks the other disc's subtitles). Read-only.
    ``image_check`` reads a whole image once to catch the in-place change.
    """
    import txdiscs
    try:
        return txdiscs.retail_id(iso_path)
    except (txdiscs.DiscError, OSError) as exc:
        raise ProjectError(str(exc)) from None


# ---------------------------------------------------------------------------
# untouched or not: the whole image against the retail disc
# ---------------------------------------------------------------------------

# An image's own id (``txdiscs.own_id``: the id a disc has when it is found alone)
# -> (image size, whole-image CRC32, name) of the untouched retail Episode III discs.
# Computed here from each image on 2026-11-28; size, CRC-32, MD5 and SHA-1 are the ones
# Redump lists (redump.org/disc/754, 755, 3546 and 3547). retail_id alone cannot tell a
# texture mod from retail: an in-place, same-length change of an object leaves it as it
# was. The May 2006 prototype is not a retail disc and has no entry.
RETAIL_IMAGES = {
    "e22e583c46000ff652c2f3fcb4b3fa615fdfcfb2": (3923804160, 0xCFD0D722, "USA Disc 1"),
    "bfb5226046c295dfecbe9b831194d25b0668715c": (4515954688, 0x1855B442, "USA Disc 2"),
    "e9c8e91e48efc3026d816d5ffddd966f547eb362": (4064051200, 0x10754B23, "Japan Disc 1"),
    "cc23b4a484221f9336eb5cd9f80b225e2962ec9a": (4627333120, 0xAE733DB6, "Japan Disc 2"),
}
IMAGE_CHECK_FILE = "image-check-v1.json"       # in the editor's cache folder (txcache)
IMAGE_CHECK_CACHE: Optional[Path] = None       # a path here replaces it (the self-tests)
_IMAGE_CHECKS: Dict[str, dict] = {}
_IMAGE_LOCKS: Dict[str, threading.Lock] = {}
_IMAGE_LOCKS_GUARD = threading.Lock()
_IMAGE_SAVE_LOCK = threading.Lock()          # the cache file's read-modify-write (a small JSON)


def _image_check_path() -> Path:
    if IMAGE_CHECK_CACHE is not None:
        return Path(IMAGE_CHECK_CACHE)
    import txcache
    return txcache.plain_path(IMAGE_CHECK_FILE)


def _image_stamp(path: str) -> str:
    """path|size|mtime_ns|inode: a file changed in place, or replaced, gets a new stamp."""
    p = Path(path).expanduser().resolve()
    st = p.stat()
    return f"{p}|{st.st_size}|{st.st_mtime_ns}|{st.st_ino}"


def image_crc32(path: str, progress=None) -> int:
    """CRC32 of the whole image (read-only; 0.9 s measured for a 3.9 GB image already
    in the file cache, a few seconds from an SSD, minutes from a slow disk).
    ``progress(done, total)`` is called every 256 MB."""
    import zlib
    total = os.path.getsize(path)
    crc, done, step = 0, 0, 8 << 20
    with open(path, "rb") as fh:
        while True:
            b = fh.read(step)
            if not b:
                break
            crc = zlib.crc32(b, crc)
            done += len(b)
            if progress and done % (256 << 20) < step:
                progress(done, total)
    return crc & 0xFFFFFFFF


def _load_image_checks() -> Dict[str, dict]:
    try:
        with open(_image_check_path(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_image_check(stamp: str, res: dict) -> None:
    with _IMAGE_SAVE_LOCK:
        _save_image_check_locked(stamp, res)


def _save_image_check_locked(stamp: str, res: dict) -> None:
    try:
        data = _load_image_checks()
        data[stamp] = res
        if len(data) > 64:                    # stale stamps (moved or changed images)
            for k in list(data)[:len(data) - 64]:
                del data[k]
        dst = _image_check_path()
        dst.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(dst.parent), prefix="xs3tx-", suffix=".tmp")
    except OSError:
        return
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        for attempt in (0, 1):
            try:
                os.replace(tmp, dst)
                tmp = None
                break
            except PermissionError:
                # Windows: another kit or a virus scanner has the cache open; try once more
                if attempt:
                    raise
                time.sleep(0.2)
    except OSError:
        pass                                  # only a cache: the next check reads the image again
    finally:
        if tmp is not None:
            try:
                os.unlink(tmp)
            except OSError:
                pass


def cached_image_check(iso_path: str) -> Optional[dict]:
    """The ``image_check`` verdict already known for this file as it is now (memory,
    then the disk cache), else None. Never reads the image."""
    try:
        stamp = _image_stamp(iso_path)
    except OSError:
        return None
    got = _IMAGE_CHECKS.get(stamp)
    if got is None:
        got = _load_image_checks().get(stamp)
        if isinstance(got, dict) and got.get("state") in ("retail", "modified", "unknown"):
            _IMAGE_CHECKS[stamp] = got
        else:
            got = None
    return dict(got) if got else None


def image_check(iso_path: str, own: Optional[str] = None, progress=None) -> dict:
    """Is this image byte for byte the untouched retail disc its own id names?
    -> {"state": "retail" | "modified" | "unknown", "name", "crc", "message"}.

    ``own`` = ``txdiscs.own_id(iso_path)`` when the caller has it. "unknown": the
    id is not one of RETAIL_IMAGES (a changed executable or index: already not
    retail, nothing more to read; or the prototype). "modified": the size, or the
    whole-image CRC32, differs from the retail disc's (a texture or other in-place
    mod). The whole image is read once per file state (path, size, mtime, inode;
    kept in the editor's cache folder); two threads asking about one file share
    one read, other files are not held up."""
    got = cached_image_check(iso_path)
    if got is not None:
        return got
    stamp = _image_stamp(iso_path)
    with _IMAGE_LOCKS_GUARD:
        lk = _IMAGE_LOCKS.setdefault(stamp, threading.Lock())
    try:
        with lk:                                   # one read per file; other files go on
            got = cached_image_check(iso_path)
            if got is not None:
                return got
            if own is None:
                import txdiscs
                try:
                    own = txdiscs.own_id(iso_path)
                except (txdiscs.DiscError, OSError) as exc:
                    raise ProjectError(str(exc)) from None
            size = int(stamp.rsplit("|", 3)[1])
            rec = RETAIL_IMAGES.get(own)
            if rec is None:
                res = {"state": "unknown", "name": "", "crc": "",
                       "message": "not an untouched retail image (its executable or file index differ)"}
            elif size != rec[0]:
                res = {"state": "modified", "name": rec[2], "crc": "",
                       "message": f"a changed copy of {rec[2]}: {size:,} bytes, the retail image is {rec[0]:,}"}
            else:
                crc = image_crc32(iso_path, progress)
                if crc == rec[1]:
                    res = {"state": "retail", "name": rec[2], "crc": f"{crc:08X}",
                           "message": f"untouched {rec[2]} (CRC32 {crc:08X}, as the retail disc)"}
                else:
                    res = {"state": "modified", "name": rec[2], "crc": f"{crc:08X}",
                           "message": f"a changed copy of {rec[2]}: the executable and file index are the "
                                      f"retail ones, other bytes differ (a texture or other in-place mod; "
                                      f"CRC32 {crc:08X}, the retail image is {rec[1]:08X})"}
            _IMAGE_CHECKS[stamp] = res
            _save_image_check(stamp, res)
    finally:
        with _IMAGE_LOCKS_GUARD:
            _IMAGE_LOCKS.pop(stamp, None)
    return dict(res)


# ---------------------------------------------------------------------------
# project load / save / merge
# ---------------------------------------------------------------------------

def new_project(language: str = "fr", rid: str = "") -> dict:
    return {"format": FORMAT, "language": language, "retail_id": rid,
            "translations": {}}


def normalise(project: dict) -> dict:
    """Validate a project dict and return a clean copy (drops empty texts,
    unknown states become "draft")."""
    if not isinstance(project, dict):
        raise ProjectError("project must be a JSON object")
    fmt = project.get("format", FORMAT)
    if fmt != FORMAT:
        raise ProjectError(f"unsupported project format {fmt!r} (this kit reads {FORMAT})")
    tr_in = project.get("translations") or {}
    if not isinstance(tr_in, dict):
        raise ProjectError("'translations' must be an object of id -> {text, state}")
    tr: Dict[str, dict] = {}
    for k, v in tr_in.items():
        if isinstance(v, str):
            v = {"text": v, "state": "draft"}
        if not isinstance(v, dict) or not isinstance(v.get("text"), str):
            raise ProjectError(f"translation {k!r} has no text")
        if v["text"] == "":
            continue
        st = v.get("state") if v.get("state") in STATES else "draft"
        tr[str(k)] = {"text": v["text"], "state": st}
    out = {"format": FORMAT,
           "language": str(project.get("language") or "fr"),
           "retail_id": str(project.get("retail_id") or ""),
           "translations": tr}
    # what the translator reads from (the editor's step 2): {"id": "en-usa"} or
    # {"id": "ja-jp", "path": <a Japanese Episode III ISO>} (txsource); and the
    # name a custom language was given (its target code may be "other")
    src = project.get("source")
    if src is not None:
        if not isinstance(src, dict) or not isinstance(src.get("id", ""), str):
            raise ProjectError("'source' must be an object {\"id\": ..., \"path\": ...}")
        out["source"] = {k: str(src[k]) for k in ("id", "path") if src.get(k)}
    if isinstance(project.get("language_name"), str) and project["language_name"].strip():
        out["language_name"] = project["language_name"].strip()
    tgt = project.get("target")
    if tgt is not None:
        # what the build draws the language with (txtarget.normalise_target:
        # code, kind, script, rtl, font, face, px, align, ...); kept as given
        if not isinstance(tgt, dict):
            raise ProjectError("'target' must be an object (see txtarget.py)")
        from txtarget import normalise_target, TargetError
        try:
            out["target"] = normalise_target(tgt)
        except TargetError as exc:
            raise ProjectError(f"target: {exc}") from None
    return out


def load(path: str) -> dict:
    with open(path, "r", encoding="utf-8", newline="") as fh:
        try:
            data = json.load(fh)
        except json.JSONDecodeError as exc:
            raise ProjectError(f"{path}: not valid JSON ({exc})") from None
    return normalise(data)


def dumps(project: dict) -> str:
    p = normalise(project)
    p["translations"] = dict(sorted(p["translations"].items()))
    return json.dumps(p, ensure_ascii=False, indent=1) + "\n"


def save(path: str, project: dict) -> None:
    """Atomic write: temp file in the same folder, fsync, rename."""
    text = dumps(project)
    dst = Path(path).expanduser()
    dst.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="." + dst.name + ".", suffix=".tmp", dir=str(dst.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, 0o644)        # mkstemp makes 0600; a project is an ordinary document
        os.replace(tmp, dst)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def merge(base: dict, other: dict, overwrite: bool = False) -> Tuple[dict, int]:
    """Copy translations from ``other`` into ``base``; existing entries are
    kept unless ``overwrite``. Returns (new project, number of ids taken)."""
    out = normalise(base)
    n = 0
    for k, v in normalise(other)["translations"].items():
        if overwrite or k not in out["translations"]:
            if out["translations"].get(k) != v:
                out["translations"][k] = dict(v)
                n += 1
    return out, n


# ---------------------------------------------------------------------------
# TSV
# ---------------------------------------------------------------------------

def tsv_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n").replace("\r", "\\r")


def tsv_unescape(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            rep = {"n": "\n", "t": "\t", "\\": "\\", "r": "\r"}.get(nxt)
            if rep is not None:
                out.append(rep)
                i += 2
                continue
        out.append(c)
        i += 1
    return "".join(out)


TSV_HEADER = "id\tsource\ttranslation\tstate"


def _unquote_cell(c: str) -> str:
    """Undo spreadsheet quoting: Excel / LibreOffice save a tab-delimited cell
    that contains a double quote as "...", with each inner quote doubled
    (tabs and line breaks are already \\t / \\n here, so a quote is the only
    reason a cell gets quoted). Anything else is left as typed."""
    if len(c) >= 2 and c[0] == '"' and c[-1] == '"':
        inner = c[1:-1]
        if '""' in inner and '"' not in inner.replace('""', ""):
            return inner.replace('""', '"')
    return c


def export_tsv(project: dict, rows: Iterable[dict], only_translated: bool = False) -> str:
    """One line per catalog row (locked rows skipped), header first. Columns:
    id, source, translation, state ("done", "draft", or empty for no translation)."""
    tr = normalise(project)["translations"]
    lines = [TSV_HEADER]
    for r in rows:
        if r.get("lock"):
            continue
        t = tr.get(r["id"], {}).get("text", "")
        if only_translated and not t:
            continue
        st = tr.get(r["id"], {}).get("state", "") if t else ""
        lines.append("\t".join((r["id"], tsv_escape(r.get("src", "")), tsv_escape(t), st)))
    return "\n".join(lines) + "\n"


def import_tsv(text: str, project: dict, rows: Optional[Iterable[dict]] = None,
               state: str = "draft") -> Tuple[dict, int, List[str]]:
    """Apply a TSV (id, source, translation[, state]) to ``project``.

    Lines with an empty translation are skipped (they do not clear work).
    With ``rows`` given, unknown or locked ids are reported and skipped, and
    a source column that no longer matches the catalog is reported as a
    note but still imported. Returns (project, applied, problems); a line
    whose text the project already has is not counted.

    The state an imported line gets:
      - the text equals the project's text for that id: the state cell when
        the file has one (so checked drafts can be marked done in the
        spreadsheet), else the line keeps its state (a round trip through a
        three-column file does not turn finished lines into drafts);
      - the text differs from the project's text: ``state`` (a draft), since
        it was changed outside the editor;
      - the project has no text for the id: the state column when the file
        has one ("done" or "draft"), else ``state``.
    The translation is the 3rd column and the state the 4th (what export_tsv
    writes), with or without the header row. A 4th cell that is empty gives no
    state; one that is neither done nor draft is a note. Columns after the 4th
    (a translator's notes) are left out, with one note. A tab is never game
    text (export writes it as \\t), so no cell is ever joined to another. The
    header row is skipped wherever it stands (a sorted sheet moves it).
    """
    out = normalise(project)
    known = {r["id"]: r for r in rows} if rows is not None else None
    problems: List[str] = []
    n = 0
    extra: List[int] = []
    for ln, raw in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        if not raw.strip():
            continue
        cols = raw.split("\t")
        head = [_unquote_cell(c).strip().lower() for c in cols[:2]]
        if head == ["id", "source"] or (ln == 1 and head[:1] == ["id"]):
            continue                    # the header row, wherever a sorted sheet put it
        if len(cols) < 3:
            problems.append(f"line {ln}: expected 3 tab-separated columns, got {len(cols)}")
            continue
        cols = [_unquote_cell(c) for c in cols]
        col_state = None
        if len(cols) >= 4:
            cell = cols[3].strip().lower()
            if cell in STATES:
                col_state = cell
            elif cell:
                problems.append(f"line {ln}: state {cols[3].strip()!r} is not done or draft: that cell is left out "
                                f"(a new line comes in as a draft, a line you already have keeps its state)")
            if any(c.strip() for c in cols[4:]):
                extra.append(ln)
        rid, src, tr = cols[0].strip(), tsv_unescape(cols[1]), tsv_unescape(cols[2])
        if not tr:
            continue
        if known is not None:
            row = known.get(rid)
            if row is None:
                problems.append(f"line {ln}: unknown id {rid}")
                continue
            if row.get("lock"):
                problems.append(f"line {ln}: {rid} is locked ({row['lock']})")
                continue
            if src and src != row.get("src", ""):
                problems.append(f"line {ln}: {rid} source differs from the disc (imported anyway)")
        have = out["translations"].get(rid)
        if have and have.get("text") == tr:
            # the same text: nothing to count, unless the file's own state cell says otherwise
            if col_state and col_state != have.get("state"):
                out["translations"][rid] = {"text": tr, "state": col_state}
                n += 1
            continue
        # changed outside the editor: a draft; new to the project: what the file says it is
        out["translations"][rid] = {"text": tr, "state": state if have else (col_state or state)}
        n += 1
    if extra:
        problems.append(f"line {extra[0]}"
                        + (f" and {len(extra) - 1} more" if len(extra) > 1 else "")
                        + ": text after the state column (a notes column) was left out")
    return out, n, problems


# ---------------------------------------------------------------------------
# numbered group-paste blocks
# ---------------------------------------------------------------------------

GROUP_INTRO = ("Translate each numbered line into {lang}. Keep every [number] marker, "
               "every \u23ce symbol and every \u27e6..\u27e7, <...> or $...; code exactly as written. "
               "One numbered line out per numbered line in.")

_MARK_RE = re.compile(r"^\s*[\[\uff3b](\d{1,5})[\]\uff3d]\s?(.*)$")
_NL_RE = re.compile("\u23ce")       # exactly: spaces around it are text (indents, padding)


def format_group(items: List[Tuple[int, str]], language: str = "") -> str:
    """``items`` = [(number, display text)]. Line breaks become ⏎."""
    lines = []
    if language:
        lines += [GROUP_INTRO.format(lang=language), ""]
    for n, text in items:
        lines.append(f"[{n}] " + text.replace("\r\n", "\n").replace("\n", NEWLINE_MARK))
    return "\n".join(lines) + "\n"


def parse_group(text: str) -> Tuple[Dict[int, str], List[str]]:
    """Inverse of format_group. Lines before the first marker are ignored;
    a line without a marker continues the previous block (joined with a
    space, since real line breaks are spelled ⏎). Returns ({n: text}, notes)."""
    out: Dict[int, List[str]] = {}
    notes: List[str] = []
    cur: Optional[int] = None
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        m = _MARK_RE.match(raw)
        if m:
            cur = int(m.group(1))
            if cur in out:
                notes.append(f"[{cur}] appears twice; the last one wins")
            out[cur] = [m.group(2)]
        elif cur is not None and raw.strip():
            out[cur].append(raw.strip())
    res = {}
    for n, parts in out.items():
        joined = " ".join(p for p in parts if p != "") if len(parts) > 1 else parts[0]
        res[n] = _NL_RE.sub("\n", joined)
    return res, notes


# ---------------------------------------------------------------------------
# selftest
# ---------------------------------------------------------------------------

def selftest(iso: Optional[str]) -> int:
    ok = True

    def check(cond, what):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + what)
        ok = ok and bool(cond)

    tricky = "Ligne 1\tTab \\ «guillemets» ¿qué? ¡sí!\nLigne 2 ⟦0C⟧⟦54⟧ /[label(Shion)]"
    check(tsv_unescape(tsv_escape(tricky)) == tricky, "TSV escape round-trip")
    rows = [{"id": "evt:a", "src": "Hello\nthere", "lock": None},
            {"id": "ovl:b", "src": "Item\tX", "lock": None},
            {"id": "ovl:c", "src": "id", "lock": "identifier"}]
    p = new_project("fr", "x")
    p["translations"]["evt:a"] = {"text": tricky, "state": "done"}
    tsv = export_tsv(p, rows)
    check("ovl:c" not in tsv, "TSV export skips locked rows")
    p2, n, probs = import_tsv(tsv, new_project("fr", "x"), rows)
    check(n == 1 and p2["translations"]["evt:a"]["text"] == tricky and not probs,
          f"TSV import round-trip (n={n}, problems={probs})")
    _, n3, probs3 = import_tsv("evt:zz\ta\tb\novl:c\tid\tident\n", new_project(), rows)
    check(n3 == 0 and len(probs3) == 2, "TSV import rejects unknown + locked ids")
    p4, n4, _ = import_tsv('\ufeffid\tsource\ttranslation\nevt:a\tHello\t"Le ""Club"" U.M.N."\n'
                           'ovl:b\tItem\t"Oui"\n', new_project(), rows)
    check(n4 == 2 and p4["translations"]["evt:a"]["text"] == 'Le "Club" U.M.N.'
          and p4["translations"]["ovl:b"]["text"] == '"Oui"',
          "TSV import undoes spreadsheet quoting and a BOM, keeps a plain quoted text")
    # the state of an imported line
    check(tsv.splitlines()[0] == "id\tsource\ttranslation\tstate" and "\tdone\n" in tsv,
          "TSV export writes a state column")
    base = new_project("fr", "x")
    base["translations"]["evt:a"] = {"text": "Bonjour", "state": "done"}
    base["translations"]["ovl:b"] = {"text": "Objet", "state": "done"}
    old_tsv = "id\tsource\ttranslation\nevt:a\tHello\\nthere\tBonjour\novl:b\tItem\\tX\tArticle\n"
    p5, n5, _ = import_tsv(old_tsv, base, rows)
    check(n5 == 1 and p5["translations"]["evt:a"] == {"text": "Bonjour", "state": "done"}
          and p5["translations"]["ovl:b"] == {"text": "Article", "state": "draft"},
          f"TSV import (three columns): an unchanged line keeps its state, a changed line becomes a draft ({p5['translations']})")
    p6, n6, _ = import_tsv(export_tsv(base, rows), new_project("fr", "x"), rows)
    check(n6 == 2 and all(v["state"] == "done" for v in p6["translations"].values()),
          "TSV export -> import into a new project keeps done lines done")
    p7, n7, _ = import_tsv(export_tsv(base, rows).replace("Objet", "Article"), base, rows)
    check(n7 == 1 and p7["translations"]["ovl:b"]["state"] == "draft" and p7["translations"]["evt:a"]["state"] == "done",
          "TSV import: a text changed in the spreadsheet becomes a draft even when its state cell says done")
    draft = new_project("fr", "x")
    draft["translations"]["evt:a"] = {"text": "Bonjour", "state": "draft"}
    p7b, n7b, _ = import_tsv(export_tsv(base, rows), draft, rows)
    check(n7b == 2 and p7b["translations"]["evt:a"]["state"] == "done" and p7b["translations"]["ovl:b"]["state"] == "done",
          "TSV import: a line with the same text takes the file's state cell (a draft marked done in the "
          "spreadsheet); a new line takes the cell")
    three = "\n".join("\t".join(ln.split("\t")[:3]) for ln in export_tsv(base, rows).split("\n"))
    p7c, n7c, _ = import_tsv(three, draft, rows)
    check(p7c["translations"]["evt:a"]["state"] == "draft",
          "TSV import: with no state column a line with the same text keeps its state")
    p8, _, probs8 = import_tsv("id\tsource\ttranslation\tstate\nevt:a\tHello\\nthere\tSalut\tmaybe\n", new_project(), rows)
    check(p8["translations"]["evt:a"] == {"text": "Salut", "state": "draft"} and len(probs8) == 1,
          "TSV import: an unknown state is a note and a draft, not part of the text")
    p9, _, _ = import_tsv("evt:a\tHello\\nthere\tSalut\tdone\n", new_project(), rows)
    check(p9["translations"]["evt:a"] == {"text": "Salut", "state": "done"},
          "TSV import: rows pasted without the header keep a done/draft last cell as the state, not as text")
    hdr = "id\tsource\ttranslation\tstate\n"
    pa, _, pra = import_tsv(hdr + "evt:a\tHello\\nthere\tSalut\tdone\tcheck this\n", new_project(), rows)
    pb, _, prb = import_tsv(hdr + "evt:a\tHello\\nthere\tSalut\tdone\t\n", new_project(), rows)
    pc, _, prc = import_tsv("evt:a\tHello\\nthere\tSalut\t\n", new_project(), rows)
    pd, nd, prd = import_tsv("evt:a\tHello\\nthere\tSalut\tdone\n" + hdr + "ovl:b\tItem\\tX\tObjet\tdraft\n",
                             new_project(), rows)
    pe, _, _ = import_tsv("evt:a\tHello\\nthere\tdone\n", new_project(), rows)
    check(pa["translations"]["evt:a"] == {"text": "Salut", "state": "done"} and len(pra) == 1 and "left out" in pra[0]
          and pb["translations"]["evt:a"] == {"text": "Salut", "state": "done"} and not prb
          and pc["translations"]["evt:a"] == {"text": "Salut", "state": "draft"} and not prc
          and nd == 2 and not prd and pd["translations"]["ovl:b"] == {"text": "Objet", "state": "draft"}
          and pe["translations"]["evt:a"] == {"text": "done", "state": "draft"},
          "TSV import: a notes column, an empty fifth or fourth cell and a header row that a sort moved never "
          "reach the translation; a translation that is the word done stays text")

    items = [(1, "Bonjour.\nÇa va ?"), (2, "« Oui » ⟦0D⟧"), (3, "Fin")]
    block = format_group(items, "French")
    parsed, notes = parse_group(block)
    check(parsed == dict(items) and not notes, "group format/parse round-trip")
    ws = [(1, "\n  Vector Com., Inc.\n                Vector"), (2, "Air "), (3, "x  \n y")]
    parsed, notes = parse_group(format_group(ws))
    check(parsed == dict(ws), f"group round-trip keeps indents and trailing spaces: {parsed}")
    messy = ("Here you go:\n\n[1] Bonjour.⏎Ça va ?\n[2] « Oui »\n  suite du texte\n"
             "［3］ Fin\n[2] « Oui » ⟦0D⟧\n")
    parsed, notes = parse_group(messy)
    check(parsed == {1: "Bonjour.\nÇa va ?", 2: "« Oui » ⟦0D⟧", 3: "Fin"} and len(notes) == 1,
          f"group parse tolerates preamble, re-wraps, full-width marks, duplicates: {parsed}")

    with tempfile.TemporaryDirectory() as td:
        fp = os.path.join(td, "sub", "p.json")
        save(fp, p)
        check(load(fp) == normalise(p), "project save/load round-trip (atomic write)")
        check(not [f for f in os.listdir(os.path.dirname(fp)) if f.endswith(".tmp")],
              "no temp file left behind")
    m, nm = merge(new_project(), p)
    check(nm == 1 and m["translations"] == p["translations"], "merge")

    _image_check_tests(check)
    if iso:
        t = time.time()
        rid = retail_id(iso)
        check(re.fullmatch(r"[0-9a-f]{40}", rid) is not None,
              f"retail_id {rid} ({time.time() - t:.2f} s)")
        t = time.time()
        ic = image_check(iso)
        check(ic["state"] in ("retail", "modified", "unknown"),
              f"image_check: {ic['state']}: {ic['message']} ({time.time() - t:.2f} s)")
    print("selftest", "passed" if ok else "FAILED")
    return 0 if ok else 1


def _image_check_tests(check) -> None:
    """image_check on small stand-in files (a fake RETAIL_IMAGES entry, a private cache)."""
    import zlib
    global IMAGE_CHECK_CACHE
    saved = (IMAGE_CHECK_CACHE, dict(RETAIL_IMAGES), dict(_IMAGE_CHECKS), image_crc32)
    reads = []

    def counting(path, progress=None):
        reads.append(path)
        return saved[3](path, progress)
    with tempfile.TemporaryDirectory() as td:
        try:
            IMAGE_CHECK_CACHE = Path(td) / "image-check.json"
            _IMAGE_CHECKS.clear()
            globals()["image_crc32"] = counting
            body = bytes(range(256)) * 64
            good, bad, short = (os.path.join(td, n) for n in ("good.iso", "tex.iso", "short.iso"))
            for fp, data in ((good, body), (bad, body[:5000] + b"\xff" + body[5001:]), (short, body[:-2048])):
                with open(fp, "wb") as fh:
                    fh.write(data)
            RETAIL_IMAGES["f" * 40] = (len(body), zlib.crc32(body), "Test Disc")
            r = image_check(good, "f" * 40)
            check(r["state"] == "retail" and len(reads) == 1, f"image_check: the untouched image is retail ({r['state']})")
            r = image_check(bad, "f" * 40)
            check(r["state"] == "modified" and "in-place" in r["message"],
                  f"image_check: one changed byte, same size and retail id, is a changed copy ({r['state']})")
            n = len(reads)
            r = image_check(short, "f" * 40)
            check(r["state"] == "modified" and len(reads) == n, "image_check: another size is a changed copy, without a read")
            r = image_check(good, "0" * 40)
            check(r["state"] == "retail" and len(reads) == n, "image_check: a known file state answers from the cache")
            _IMAGE_CHECKS.clear()
            r = image_check(bad, "f" * 40)
            check(r["state"] == "modified" and len(reads) == n, "image_check: the disk cache survives a restart")
            with open(good, "r+b") as fh:
                fh.seek(100)
                fh.write(b"\x00")
            os.utime(good, ns=(os.stat(good).st_atime_ns, os.stat(good).st_mtime_ns + 10 ** 9))
            r = image_check(good, "f" * 40)
            check(r["state"] == "modified" and len(reads) == n + 1, "image_check: a file changed since is read again")
            r = image_check(short, "0" * 40)
            check(r["state"] == "modified", "image_check: the cache is per file state, not per retail id")
            other = os.path.join(td, "other.iso")
            with open(other, "wb") as fh:
                fh.write(body)
            r = image_check(other, "0" * 40)
            check(r["state"] == "unknown" and len(reads) == n + 1, "image_check: an unknown retail id is not read")
            # a cache write that fails (Windows: the file is open elsewhere) leaves no temp file
            real_replace = os.replace
            calls = []

            def locked(a, b):
                calls.append(a)
                raise PermissionError(13, "the file is open in another program")
            os.replace = locked
            try:
                _save_image_check("x|1|2|3", {"state": "retail"})
            finally:
                os.replace = real_replace
            left = [f for f in os.listdir(td) if f.endswith(".tmp")]
            check(not left and len(calls) == 2,
                  f"image_check: a failed cache write is tried twice and leaves no temp file ({left})")
        finally:
            IMAGE_CHECK_CACHE = saved[0]
            RETAIL_IMAGES.clear()
            RETAIL_IMAGES.update(saved[1])
            _IMAGE_CHECKS.clear()
            _IMAGE_CHECKS.update(saved[2])
            globals()["image_crc32"] = saved[3]


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("selftest")
    s.add_argument("--iso")
    r = sub.add_parser("retail-id")
    r.add_argument("--iso", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        return selftest(a.iso)
    print(retail_id(a.iso))
    return 0


if __name__ == "__main__":
    sys.exit(main())
