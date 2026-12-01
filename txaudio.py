"""txaudio.py — the voices and movies of the other release, in copies of the discs.

The game's speech lives in files of its own: the voice streams of scenes,
events and battles (``snd\\adx\\...\\*.adx``) and the movies (``mov\\*.sfd``,
video with its sound track). The USA and the Japanese release name them alike;
only their contents differ. So the audio of a build is a choice of its own: this
module copies the discs and puts the other release's voice and movie files into
the copies.

* **Undub:** the USA discs (or a translation built from them) as the base, the
  Japanese discs as the donor: English text or your translation, Japanese voices.
* **The other way round** works the same: a build made on the Japanese discs
  with the USA discs' English voices.

The text of the base is not touched. Music and sound effects are the same files
on both releases and are left alone; only files whose bytes differ are replaced.
Lines that exist on one release only keep what the base has.

    python3 cli.py tx-audio --base BASE-DISC.iso --from OTHER-RELEASE-DISC.iso --out OUTDIR
    python3 txaudio.py plan --base BASE.iso --from OTHER.iso        # what would change, nothing written

``--base`` and ``--from`` each name either disc of a set; the other disc is found
next to it, as everywhere in the kit, and both discs are done together (the
battle and system voices are shared by the two discs and must stay alike on
both). Neither set is written: the work is done on copies, every replaced file
is read back and compared with the donor's, and only then do the copies take
their names in ``OUTDIR``.

A file larger than the place of the one it replaces is moved to the end of the
image (``patch.py``'s rule). The copies can therefore be larger than a
single-layer DVD; an emulator does not mind.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import struct
import sys
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

import patch                       # noqa: E402
from disc import Disc              # noqa: E402

KINDS = {"voices": (".adx",), "movies": (".sfd",)}
RELEASE = {"us": "USA", "jp": "Japan"}
BATCH = 192 << 20                  # bytes of new files held in memory at a time


class AudioError(ValueError):
    pass


def _exts(kinds) -> Tuple[str, ...]:
    out: Tuple[str, ...] = ()
    for k in kinds:
        if k not in KINDS:
            raise AudioError(f"unknown kind {k!r}: one of {', '.join(KINDS)}")
        out += KINDS[k]
    return out


def _set(iso: str) -> List[dict]:
    """[{"path", "build", "disc"}] of the set ``iso`` belongs to, Disc 1 first."""
    import txdiscs
    try:
        members = txdiscs.pair(iso)
    except txdiscs.DiscError as e:
        raise AudioError(str(e)) from None
    out = []
    for p in members:
        i = txdiscs.info(p)
        if not i.get("ok"):
            raise AudioError(f"{Path(p).name}: {i.get('message')}")
        out.append({"path": p, "build": i["build"], "disc": i["disc"]})
    return out


def _table(d: Disc, exts: Tuple[str, ...]) -> Dict[Tuple[int, str], object]:
    return {(c, e.path.lower()): e for c, e in d.entries() if e.path.lower().endswith(exts) and e.size > 0}


def plan(base_iso: str, donor_iso: str, kinds=("voices", "movies"),
         log: Callable[[str], None] = lambda m: None) -> dict:
    """What a swap would do; nothing is written.
    -> {"base": [paths], "donor": [paths], "base_name", "donor_name",
        "swap": [(chain, path, donor disc index, base size, donor size, donor sha1)],
        "same": n, "base_only": [paths], "bytes": donor bytes to bring over}"""
    exts = _exts(kinds)
    bs, ds = _set(base_iso), _set(donor_iso)
    if bs[0]["build"] not in RELEASE or ds[0]["build"] not in RELEASE:
        raise AudioError("voices are swapped between the USA and the Japanese release; one of these images is "
                         "neither")
    if bs[0]["build"] == ds[0]["build"]:
        raise AudioError(f"both sets are the {RELEASE[bs[0]['build']]} release: the other release's discs are "
                         f"needed for their voices and movies")
    by_no = {m["disc"]: m for m in ds}
    missing = [m["disc"] for m in bs if m["disc"] not in by_no]
    if missing:
        raise AudioError(f"the other release's Disc {missing[0]} was not found next to {Path(donor_iso).name}: "
                         f"each disc's voices come from the same disc number")
    swap, same, base_only, seen = [], 0, [], set()
    for m in bs:
        b, d = Disc(m["path"]), Disc(by_no[m["disc"]]["path"])
        try:
            tb, td = _table(b, exts), _table(d, exts)
            log(f"comparing {len(tb)} voice and movie files of Disc {m['disc']}")
            for key in sorted(tb):
                if key in seen:                 # chain 0 is the same on both discs: compared once
                    continue
                seen.add(key)
                if key not in td:
                    base_only.append(tb[key].path)
                    continue
                eb, ed = tb[key], td[key]
                hd = hashlib.sha1(d.read_entry(ed)).hexdigest()
                if eb.size == ed.size and hashlib.sha1(b.read_entry(eb)).hexdigest() == hd:
                    same += 1
                else:
                    swap.append((key[0], eb.path, ds.index(by_no[m["disc"]]), eb.size, ed.size, hd))
        finally:
            b.close()
            d.close()
    name = lambda s: f"{RELEASE[s[0]['build']]} " + " + ".join(f"Disc {m['disc']}" for m in s)   # noqa: E731
    return {"base": [m["path"] for m in bs], "donor": [m["path"] for m in ds],
            "base_name": name(bs), "donor_name": name(ds), "swap": swap, "same": same,
            "base_only": sorted(base_only), "bytes": sum(s[4] for s in swap)}


def summary(pl: dict) -> List[str]:
    n_v = sum(1 for s in pl["swap"] if s[1].lower().endswith(".adx"))
    n_m = sum(1 for s in pl["swap"] if s[1].lower().endswith(".sfd"))
    out = [f"{pl['base_name']} gets the voices and movies of {pl['donor_name']}: {n_v} voice file(s) and "
           f"{n_m} movie(s), {pl['bytes'] / 1e6:,.0f} MB; {pl['same']} file(s) are the same on both releases "
           f"(music, effects) and stay"]
    if pl["base_only"]:
        out.append(f"{len(pl['base_only'])} file(s) exist on {pl['base_name']} only and keep its voice: "
                   + ", ".join(Path(p.replace(chr(92), '/')).name for p in pl["base_only"][:6]))
    return out


SECTOR = 2048


def _apply_fast(w: Disc, i: int, p) -> None:
    """``patch._apply`` for thousands of files: the same placement (in place where a file
    fits; else at the end of the image, the files shared by both discs first and on the
    same sectors on both), but the files that move are appended as ONE block per kind
    and each index entry is patched directly. ``Disc.write_entry`` and ``append_entry``
    read the whole index again after every file, which took an hour for a set of discs.
    Nothing is read back here: ``swap`` compares every replaced file with the donor's
    when all batches are written."""
    mine = [t for t in p.targets if t.disc == i and t.kind == "entry"]
    for t in mine:
        if t.action != "in-place":
            continue
        start = w.absolute_offset(t.entry)
        w.raw_write(start, t.data)
        if len(t.data) < t.entry.size:
            w.raw_write(start + len(t.data), bytes(t.entry.size - len(t.data)))
        if len(t.data) != t.entry.size:
            w.raw_write(w.fields_off(t.entry) + 3, struct.pack("<I", len(t.data)))
        t.lba = start // SECTOR

    def block(targets) -> None:
        if not targets:
            return
        blob = bytearray()
        at = []
        for t in targets:
            at.append(len(blob) // SECTOR)
            blob += t.data
            blob += bytes(-len(blob) % SECTOR)
        lba = w.append(bytes(blob))                         # (one re-read of the index)
        for t, off in zip(targets, at):
            sector = lba + off - w.index_lba(t.chain)
            if not 0 <= sector < 1 << 24:
                raise AudioError(f"{t.path}: its new place (sector {sector}) does not fit the index")
            f = w.fields_off(t.entry)
            w.raw_write(f, struct.pack("<I", sector)[:3])
            w.raw_write(f + 3, struct.pack("<I", len(t.data)))
            t.lba = lba + off
    if p.chain0_grows:
        w.pad_to(p.base[i])
        block([next(t for t in mine if t.chain == 0 and t.path == path) for path in p.chain0_grows])
    block([t for t in mine if t.action == "grow" and t.chain != 0])
    w.reload()
    w.sync_udf()


def swap(base_iso: str, donor_iso: str, out: str, kinds=("voices", "movies"), overwrite: bool = False,
         log: Callable[[str], None] = print) -> dict:
    """Copies of the base set in ``out`` (a folder; one ``.iso`` path for a lone disc) with
    the donor's voice and movie files. -> the plan plus {"out": [paths], "seconds"}"""
    import txbuild
    import txproject
    t0 = time.time()
    pl = plan(base_iso, donor_iso, kinds, log)
    for line in summary(pl):
        log(line)
    if not pl["swap"]:
        raise AudioError("the two releases' voice and movie files are already the same here; nothing to do")
    bases, donors = pl["base"], pl["donor"]
    outs = txbuild.out_paths(bases, out)
    for o in outs:
        for s in bases + donors:
            if Path(s).resolve() == o.resolve():
                raise AudioError("the output is one of the source images; give another folder (no source is "
                                 "ever written)")
        if o.exists() and not overwrite:
            raise AudioError(f"{o} already exists; pass --overwrite to replace it")
        if o.exists():
            try:
                ic = txproject.image_check(str(o))
            except OSError as e:
                raise AudioError(f"{o} could not be read to make sure it is not an untouched original "
                                 f"({e}); give another output folder") from None
            except Exception:
                ic = None
            if ic and ic.get("state") == "retail":
                raise AudioError(f"{o} is an untouched original ({ic.get('name') or 'a retail disc'}); it is "
                                 f"never replaced. Give another output folder.")
    for o in outs:
        o.parent.mkdir(parents=True, exist_ok=True)
    tmps = [o.with_name(o.name + ".partial") for o in outs]
    donors_open = [Disc(p) for p in donors]
    try:
        for i, (s, tmp) in enumerate(zip(bases, tmps)):
            how = patch.clone_file(Path(s), tmp, reserve=sum(Path(q).stat().st_size for q in bases[i + 1:]))
            log(f"{how} of {Path(s).name} -> {tmp.name}")
        exts = _exts(kinds)
        donor_tables = [_table(d, exts) for d in donors_open]
        batch: Dict[Tuple[int, str], bytes] = {}
        held = done = 0

        def flush():
            nonlocal batch, held, done
            if not batch:
                return
            views = [Disc(t, ceiling=0) for t in tmps]         # (ceiling 0: an image for an emulator)
            try:
                p = patch.plan_changes(views, batch, grow=True)
            finally:
                for v in views:
                    v.close()
            for i, t in enumerate(tmps):
                with Disc(t, writable=True, ceiling=0) as w:
                    _apply_fast(w, i, p)
            done += len(batch)
            log(f"  {done} of {len(pl['swap'])} files written")
            batch, held = {}, 0
        for chain, path, di, _bs, dsize, _h in pl["swap"]:
            ed = donor_tables[di][(chain, path.lower())]
            if held and held + dsize > BATCH:
                flush()
            batch[(chain, path)] = donors_open[di].read_entry(ed)
            held += dsize
        flush()
        # every replaced file reads back as the donor's on each copy that holds it; UDF and ISO9660 agree
        bad: List[str] = []
        for t in tmps:
            with Disc(t) as o:
                to = _table(o, exts)
                for chain, path, _di, _bs, _ds, h in pl["swap"]:
                    e = to.get((chain, path.lower()))
                    if e is not None and hashlib.sha1(o.read_entry(e)).hexdigest() != h:
                        bad.append(f"{t.name}: {path}")
                bad += [f"{t.name}: {m}" for m in o.udf_problems()]
        if len(tmps) == 2:
            with Disc(tmps[0]) as a, Disc(tmps[1]) as b:
                if a.index_data[0] != b.index_data[0]:
                    bad.append("the shared index (X3.00) is no longer the same on the two copies")
        if bad:
            raise AudioError(f"{len(bad)} check(s) failed on the copies (first: {bad[0]}); nothing was published")
        for tmp, o in zip(tmps, outs):
            patch._replace_output(tmp, o)
    except BaseException:
        for tmp in tmps:
            try:
                if tmp.exists():
                    tmp.unlink()
            except OSError:
                pass
        raise
    finally:
        for d in donors_open:
            d.close()
    grew = [o.name for o, s in zip(outs, bases) if o.stat().st_size > Path(s).stat().st_size]
    if grew:
        log(f"{len(grew)} of the copies grew (files larger than the place of the ones they replace were moved to "
            f"the end of the image): " + ", ".join(f"{o.name} {o.stat().st_size / 1e9:.2f} GB" for o in outs))
    log(f"done: {len(pl['swap'])} files from {pl['donor_name']} in {time.time() - t0:.0f} s. "
        f"Not checked in the game: boot the copies before sharing a patch")
    return dict(pl, out=[str(o) for o in outs], seconds=time.time() - t0)


def selftest(base: Optional[str] = None, donor: Optional[str] = None, scratch: Optional[str] = None) -> int:
    import tempfile
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("ok   " if cond else "FAIL ") + msg, flush=True)
        ok = ok and bool(cond)

    check(_exts(("voices", "movies")) == (".adx", ".sfd"), "voices are .adx, movies are .sfd")
    try:
        _exts(("music",))
        check(False, "an unknown kind is refused")
    except AudioError:
        check(True, "an unknown kind is refused")
    if base and donor:
        pl = plan(base, donor)
        check(pl["base_name"] != pl["donor_name"] and len(pl["swap"]) > 3000 and pl["same"] > 200
              and all(s[1].lower().endswith((".adx", ".sfd")) for s in pl["swap"]),
              f"{pl['base_name']} <- {pl['donor_name']}: {len(pl['swap'])} files differ, {pl['same']} are the same "
              f"({pl['bytes'] / 1e6:,.0f} MB to bring over)")
        try:
            plan(base, base)
            check(False, "the same release twice is refused")
        except AudioError as e:
            check("other release" in str(e), "the same release twice is refused")
        work = Path(scratch or tempfile.gettempdir()) / f"txaudio-selftest-{os.getpid()}"
        work.mkdir(parents=True, exist_ok=True)
        outd = work / "voices"
        try:
            res = swap(base, donor, str(outd), kinds=("voices",), log=lambda m: None)
            again = plan(res["out"][0], donor, kinds=("voices",))
            movies_before = len(plan(base, donor, kinds=("movies",))["swap"])
            movies_after = len(plan(res["out"][0], donor, kinds=("movies",))["swap"])
            check(not again["swap"] and movies_after == movies_before and len(res["out"]) == len(pl["base"]),
                  f"voices only: every voice file of the copies is now the donor's ({len(res['swap'])} replaced), "
                  f"the movies are still the base's")
        finally:
            import shutil
            shutil.rmtree(work, ignore_errors=True)
    print("selftest", "passed" if ok else "FAILED")
    return 0 if ok else 1


def run(base: str, donor: str, out: str, only: Optional[str] = None, overwrite: bool = False) -> int:
    try:
        swap(base, donor, out, kinds=((only,) if only else ("voices", "movies")), overwrite=overwrite)
    except (AudioError, patch.PatchError, OSError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    return 0


def self_test() -> int:
    """The checks that need no disc (``cli.py self-test``)."""
    return selftest()


def _cmd_tx_audio(args) -> int:
    return run(args.base, args.donor, args.out, args.only, args.overwrite)


def add_commands(subparsers) -> None:
    p = subparsers.add_parser("tx-audio", help="copies of the discs with the OTHER release's voices and movies: "
                                               "an undub (USA discs or a translation built from them, Japanese "
                                               "voices), or the other way round")
    p.add_argument("--base", required=True, help="a disc of the set whose text you keep: originals, or discs "
                                                 "the translation editor built (only read)")
    p.add_argument("--from", dest="donor", required=True,
                   help="a disc of the other release: its voices and movies are used (only read)")
    p.add_argument("--out", required=True, help="output folder (OUT/<source name> per disc)")
    p.add_argument("--only", choices=("voices", "movies"), help="swap only the voice files, or only the movies")
    p.add_argument("--overwrite", action="store_true", help="replace output images that already exist")
    p.set_defaults(func=_cmd_tx_audio)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "swap"):
        p = sub.add_parser(name)
        p.add_argument("--base", required=True)
        p.add_argument("--from", dest="donor", required=True)
        p.add_argument("--only", choices=sorted(KINDS))
        if name == "swap":
            p.add_argument("--out", required=True)
            p.add_argument("--overwrite", action="store_true")
    t = sub.add_parser("selftest")
    t.add_argument("--base")
    t.add_argument("--from", dest="donor")
    t.add_argument("--scratch")
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        return selftest(a.base, a.donor, a.scratch)
    if a.cmd == "plan":
        try:
            for line in summary(plan(a.base, a.donor, (a.only,) if a.only else ("voices", "movies"), print)):
                print(line)
        except AudioError as e:
            print(f"refused: {e}", file=sys.stderr)
            return 1
        return 0
    return run(a.base, a.donor, a.out, a.only, a.overwrite)


if __name__ == "__main__":
    raise SystemExit(main())
