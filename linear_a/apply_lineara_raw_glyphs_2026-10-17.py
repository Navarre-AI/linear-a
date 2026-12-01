#!/usr/bin/env python3
"""Rebuild `unicode_text` from lineara.xyz's RAW transcription and add
`glyph_layer` to every record of linear_a/data/corpus.json.

Background
----------
`unicode_text` was lineara.xyz's derived `parsedInscription`, byte for byte,
on all 1,707 records with a lineara.xyz id (reported by Andrea Catino, ORCID
0009-0005-4157-5163). That layer adds, drops and moves lacuna marks, re-cuts
the lines and in places changes signs. The words were moved to the raw layer
on 2026-10-15 (apply_lineara_raw_words_2026-10-15.py); this pass does the
same for the glyph text. See verification/lineara-raw-glyphs-2026-10-17.md.

Rules (linear_a/lineara_raw_glyphs.py, the same file as the private
repository's scripts/lineara_raw_glyphs.py):

  unicode_text           the raw `transcription`, unchanged      glyph_layer "lineara-raw"
                         the edition's text from corrections.json "lineara-raw+corrections"
                         the old derived text, where the raw      "lineara-derived"
                         layer is empty or is a group listing
                         none                                     "none"
  glyph_layer_note       on lineara-derived: why
  unicode_text_doubtful  on corrected records: offsets (codepoints, 0-based)
                         in unicode_text of the signs the edition dots

Deterministic and re-runnable: every run recomputes every record.

Usage
-----
    python3 linear_a/apply_lineara_raw_glyphs_2026-10-17.py /path/to/mwenge--lineara.xyz [--check]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lineara_raw_glyphs as G  # noqa: E402
from lineara_raw_words import load_inscriptions, load_values  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "linear_a" / "data" / "corpus.json"
CORRECTIONS = ROOT / "linear_a" / "data" / "corrections.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("lineara_dir")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    src = pathlib.Path(a.lineara_dir)
    L = load_inscriptions(src / "LinearAInscriptions.js")
    V = load_values(src / "items_analysis" / "syllables.txt")
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    corr = {e["record"]: e for e in json.loads(CORRECTIONS.read_text(encoding="utf-8"))["corrections"]
            if "glyph_text" in (e.get("applies_to") or [])}
    faults = [f for e in corr.values() for f in G.check_correction(e, V)]
    if faults:
        sys.exit("\n".join(faults))
    layers, changed = Counter(), 0
    for key, rec in corpus.items():
        lid = rec.get("lineara_id")
        text, layer, note = G.glyph_for(L.get(lid) if lid else None)
        dotted = None
        if key in corr:
            text, dotted = G.correction_glyph(corr[key])
            layer, note = G.LAYER_CORRECTED, None
        layers[layer] += 1
        if (rec.get("unicode_text") or "") != text:
            changed += 1
        if text:
            rec["unicode_text"] = text
        elif rec.get("unicode_text"):
            sys.exit(f"{key}: would lose its unicode_text; stop")
        rec["glyph_layer"] = layer
        for fld, val in (("glyph_layer_note", note), ("unicode_text_doubtful", dotted)):
            if val:
                rec[fld] = val
            else:
                rec.pop(fld, None)
    for lay in G.LAYERS:
        print(f"glyph_layer {lay}: {layers.get(lay, 0)}")
    print(f"unicode_text changed: {changed}")
    if not a.check:
        CORPUS.write_text(json.dumps(corpus, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {CORPUS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
