"""The sign-by-sign glyph text, taken from lineara.xyz's RAW transcription.

Why
---
Until 2026-10-17 the glyph text (private `u`, public `unicode_text`) was
lineara.xyz's derived `parsedInscription`, byte for byte, on every record
with a lineara.xyz id (Andrea Catino's finding, checked in
research/catino-verification-2026-10-15/VERIFICATION.md). The derived layer
adds, drops and moves lacuna marks, re-cuts the lines by entry and in places
changes signs (IMPORTER-FIX.md section 3). The raw `transcription` is the
layer lineara.xyz's editor typed.

What the raw layer carries (measured by `inventory`, all records)
-----------------------------------------------------------------
Linear A signs (U+10600..U+1073F), fraction signs (U+10740..U+10767), the
lacuna marks U+1076B..U+1076F (U+1076B almost always; runs of 1, 2 or 4 marks),
Aegean numbers, the word divider U+10101 and the check mark U+10102 once,
physical line breaks, and a few other characters (space, em dash on a line of
its own, U+2248, U+007C, U+002C, superscript digits, one Linear B sign). It
carries NO brackets, NO dots or other doubt marks, NO erasure marks, and NO
restoration marks: a restored sign is typed as a plain sign. The glyph text
cannot give what the raw layer does not carry.

The rule (no sign is added, dropped or moved by this module)
------------------------------------------------------------
glyph_layer "lineara-raw":
    the glyph text IS the raw `transcription`, unchanged (every character,
    every line break, every lacuna mark in its run).
glyph_layer "lineara-raw+corrections":
    a record with an entry in docs/corrections.json. Its glyph text is built
    by `correction_glyph` from that entry's sign table, which was read from a
    held edition page (the entry names edition and page). Dotted signs are
    listed by offset (the Unicode text cannot carry a dot).
glyph_layer "lineara-derived":
    the raw layer cannot be used, so the old text (`parsedInscription`) is
    kept and flagged. Two reasons, each decided by program:
      * the raw `transcription` is empty;
      * the raw `transcription` is a group listing: it carries superscript
        numbers (lineara.xyz writes "X X<sup>1123</sup>" on HT Wa 1122), so
        it holds signs of other records as well.
glyph_layer "sigla":
    reserved for a glyph text built from SigLA. No record has one today.
glyph_layer "none":
    no glyph text.

The module is the same file in the private repository (scripts/) and the
public one (linear_a/).
"""
from __future__ import annotations

import unicodedata
from collections import Counter

LAYER_RAW = "lineara-raw"
LAYER_CORRECTED = "lineara-raw+corrections"
LAYER_DERIVED = "lineara-derived"
LAYER_SIGLA = "sigla"
LAYER_NONE = "none"
LAYERS = (LAYER_RAW, LAYER_CORRECTED, LAYER_DERIVED, LAYER_SIGLA, LAYER_NONE)

NOTE_EMPTY = "the raw transcription is empty"
NOTE_GROUP = ("the raw transcription is a group listing (superscript record numbers), "
              "so it holds signs of other records")

LACUNA = chr(0x1076B)
DIVIDER = chr(0x10101)
DAMAGE = range(0x1076B, 0x10770)
SUPERSCRIPT_DIGITS = "⁰¹²³⁴⁵⁶⁷⁸⁹"
_SUP = str.maketrans(SUPERSCRIPT_DIGITS, "0123456789")

# Characters an edition uses for brackets, doubt, erasure and restoration.
# `inventory` counts each one in the raw and the derived layer.
EDITORIAL_MARKS = {
    "[": "U+005B left square bracket", "]": "U+005D right square bracket",
    "⟦": "U+27E6 left white square bracket (erasure)",
    "⟧": "U+27E7 right white square bracket (erasure)",
    "⸢": "U+2E22 top left half bracket", "⸣": "U+2E23 top right half bracket",
    "̣": "U+0323 combining dot below", "̇": "U+0307 combining dot above",
    "?": "U+003F question mark", ".": "U+002E full stop",
    "<": "U+003C less-than sign", ">": "U+003E greater-than sign",
    "{": "U+007B left curly bracket", "}": "U+007D right curly bracket",
    "(": "U+0028 left parenthesis", ")": "U+0029 right parenthesis",
}


def char_class(ch: str) -> str:
    cp = ord(ch)
    if ch == "\n":
        return "line break"
    if 0x10600 <= cp <= 0x1073F:
        return "Linear A sign"
    if 0x10740 <= cp <= 0x10767:
        return "Linear A fraction sign"
    if cp in DAMAGE:
        return f"lacuna mark U+{cp:05X}"
    if 0x10107 <= cp <= 0x10133:
        return "Aegean number"
    if cp == 0x10101:
        return "word divider U+10101"
    if cp in (0x10100, 0x10102):
        return f"Aegean mark U+{cp:05X} {unicodedata.name(ch)}"
    if ch in SUPERSCRIPT_DIGITS:
        return "superscript digit"
    try:
        return f"other U+{cp:04X} {unicodedata.name(ch)}"
    except ValueError:
        return f"other U+{cp:04X} (no name)"


def group_refs(transcription: str) -> list[int]:
    """The superscript numbers in a raw transcription, in order."""
    out, cur = [], ""
    for ch in transcription + " ":
        if ch in SUPERSCRIPT_DIGITS:
            cur += ch
        elif cur:
            out.append(int(cur.translate(_SUP)))
            cur = ""
    return out


def glyph_for(rec: dict | None) -> tuple[str, str, str | None]:
    """(glyph text, glyph_layer, note) for one lineara.xyz record, before
    corrections. `rec` is the lineara.xyz entry or None."""
    if rec is None:
        return "", LAYER_NONE, None
    raw = rec.get("transcription") or ""
    derived = rec.get("parsedInscription") or ""
    if not raw.strip():
        if derived:
            return derived, LAYER_DERIVED, NOTE_EMPTY
        return "", LAYER_NONE, None
    if group_refs(raw):
        return derived, LAYER_DERIVED, NOTE_GROUP
    return raw, LAYER_RAW, None


def inventory(inscriptions: dict, lids: list[str]) -> dict:
    """What the raw and the derived layer carry, over the given records.

    Per layer: every character class with its character count and record
    count; every editorial mark of EDITORIAL_MARKS with its count (zero
    included); the runs of lacuna marks by length; records empty."""
    out = {}
    for field in ("transcription", "parsedInscription"):
        chars, recs = Counter(), Counter()
        marks = {m: 0 for m in EDITORIAL_MARKS}
        runs = Counter()
        empty = 0
        for lid in lids:
            t = inscriptions[lid].get(field) or ""
            if not t.strip():
                empty += 1
                continue
            seen = set()
            for ch in t:
                c = char_class(ch)
                chars[c] += 1
                seen.add(c)
                if ch in marks:
                    marks[ch] += 1
            for c in seen:
                recs[c] += 1
            n = 0
            for ch in t + " ":
                if ord(ch) in DAMAGE:
                    n += 1
                elif n:
                    runs[n] += 1
                    n = 0
        out[field] = {
            "records": len(lids), "empty": empty,
            "classes": {c: {"characters": chars[c], "records": recs[c]} for c in sorted(chars)},
            "editorial_marks": {f"{m} ({EDITORIAL_MARKS[m]})": n for m, n in marks.items()},
            "lacuna_runs_by_length": {str(k): runs[k] for k in sorted(runs)},
        }
    return out


# ---------------------------------------------------------------------------
# Corrections: a glyph text from an edition's sign table
# ---------------------------------------------------------------------------

def ab_char(ab_id: str) -> str:
    """'AB55' -> U+1062F (LINEAR A SIGN AB055); 'A301' -> U+10655."""
    if ab_id.startswith("AB"):
        name = "LINEAR A SIGN AB" + ab_id[2:].zfill(3)
    elif ab_id.startswith("A"):
        name = "LINEAR A SIGN A" + ab_id[1:]
    else:
        raise KeyError(ab_id)
    return unicodedata.lookup(name)


def _token_text(tok: str) -> tuple[str, bool]:
    """A token of a `glyph` list in a lost entry: 'lacuna', 'divider', or a
    sign id with an optional trailing '?' (dotted)."""
    if tok == "lacuna":
        return LACUNA, False
    if tok == "divider":
        return DIVIDER, False
    dotted = tok.endswith("?")
    return ab_char(tok.rstrip("?")), dotted


def correction_glyph(entry: dict) -> tuple[str, list[int]]:
    """The glyph text of a corrected record, from its sign table.

    Rules, applied to `entry["signs"]` in order:
      * a sign ("certain" or "dotted (doubtful)") is written as its codepoint
        (from its `ab_id`); a dotted sign's offset goes into the dotted list;
      * a run of signs marked "restored (not written)" is one lacuna mark
        (restored signs are not on the object); a divider after a restored
        sign is restored too and is not written;
      * a `lost` entry is one lacuna mark, unless it carries `glyph`: the
        tokens the edition prints there (a logogram, a divider), written as
        they are. A lost entry right after a sign's `lacuna_after` mark is
        the same gap and adds no second mark; two lost entries in a row are
        two stretches the edition brackets apart (SY Za 3) and give two;
      * `lacuna_before` / `lacuna_after` on a sign write a lacuna mark on that
        side, unless a lacuna mark is already there (one gap, one mark);
      * `divider_after` writes U+10101 after the sign;
      * a change of `line` writes a line break.
    Returns (text, offsets of dotted signs)."""
    out: list[str] = []
    dotted: list[int] = []
    line = None
    flag_mark = False   # the last character is a lacuna mark written for a flag

    def lac():
        nonlocal flag_mark
        if not out or out[-1] != LACUNA:
            out.append(LACUNA)
            flag_mark = True

    in_restored = False
    for s in entry["signs"]:
        ln = s.get("line")
        if line is not None and ln != line:
            out.append("\n")
            in_restored = False
        line = ln
        if "lost" in s and not s.get("ab_id"):
            if s.get("glyph"):
                for tok in s["glyph"]:
                    ch, dot = _token_text(tok)
                    if dot:
                        dotted.append(len(out))
                    out.append(ch)
            elif not (flag_mark and out and out[-1] == LACUNA):
                out.append(LACUNA)
            flag_mark = False
            in_restored = False
            continue
        cert = s.get("certainty", "")
        if cert.startswith("restored"):
            if not in_restored:
                lac()
            in_restored = True
            continue
        in_restored = False
        if s.get("lacuna_before"):
            lac()
        if cert.startswith("dotted"):
            dotted.append(len(out))
        out.append(ab_char(s["ab_id"]))
        flag_mark = False
        if s.get("lacuna_after"):
            lac()
        if s.get("divider_after"):
            out.append(DIVIDER)
    return "".join(out), dotted


def table_word_signs(entry: dict) -> list[str]:
    """The written signs of a sign table that belong to words, as values with
    '?' on a dotted sign. `lost` entries are not word signs."""
    return [s["value"] + ("?" if s["certainty"].startswith("dotted") else "")
            for s in entry["signs"]
            if s.get("ab_id") and not s.get("certainty", "").startswith("restored")]


def words_signs(words: list[str]) -> list[str]:
    out = []
    for w in words:
        out.extend(w.strip("[]").split("-"))
    return out


def check_correction(entry: dict, values: dict) -> list[str]:
    """Faults in one corrections entry, as sentences; [] when it is sound.

    1. every sign's ab_id is a codepoint whose lineara.xyz value
       (items_analysis/syllables.txt, lowercased, subscripts as digits) is
       the table's value, or the table's value is the sign's number (*301);
    2. the written word signs of the table, in order, equal the signs of the
       entry's `new` word list."""
    faults = []
    sub = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
    for s in entry["signs"]:
        if not s.get("ab_id"):
            for tok in s.get("glyph") or []:
                if tok not in ("lacuna", "divider"):
                    ab_char(tok.rstrip("?"))
            continue
        ch = ab_char(s["ab_id"])
        v = (values.get(ch) or "").translate(sub).lower()
        if s["value"] not in (v, "*" + s["ab_id"].lstrip("AB").lstrip("A").lstrip("0")):
            faults.append(f"{entry['record']}: {s['ab_id']} is {v!r} in lineara.xyz, the table says {s['value']!r}")
    if table_word_signs(entry) != words_signs(entry["new"]):
        faults.append(f"{entry['record']}: table signs {table_word_signs(entry)} differ from the words "
                      f"{words_signs(entry['new'])}")
    return faults
