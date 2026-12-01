# lineara.xyz glyph text from the raw layer, 2026-10-17

Reported by Andrea Catino (ORCID 0009-0005-4157-5163): `unicode_text` was
lineara.xyz's derived `parsedInscription`, byte for byte, on all 1,707 records
that had both. The words were moved to the raw layer on 2026-10-15
(`verification/lineara-raw-words-2026-10-15.md`); this pass does the same for
the glyph text.

## What the raw layer carries

Measured by `linear_a/lineara_raw_glyphs.py` (`inventory`) over the 1,707
records, field `transcription`:

- 883 of 1,707 are empty.
- Linear A signs (5,311), fraction signs (502), Aegean numerals (1,569), the
  word divider U+10101 (469), the check mark U+10102 (1), line breaks (1,450).
- Lacuna marks: U+1076B (2,128), U+1076C to U+1076F (1 each). In runs of one
  mark (2,092 runs), two (12) and four (4). The layer does not say how many
  signs a mark stands for.
- Other characters: space (50), em dash on a line of its own (57), U+2248 (8),
  U+007C (13), U+002C (1), one Linear B sign (B043), and superscript digits
  (136, in 18 records).
- No brackets, no dots or other doubt marks, no erasure or restoration marks
  (each counted, all zero). A restored sign is typed as a plain sign.

The superscript digits name other records: on HT Wa 1122 the raw text is the
sign, then the sign again with the superscript 1123 (HT Wa 1123). Those 18
records hold a group listing, not one record's text.

## The rule

`linear_a/apply_lineara_raw_glyphs_2026-10-17.py`, rules in
`linear_a/lineara_raw_glyphs.py`:

1. `unicode_text` is the raw `transcription`, unchanged: every character,
   line break and lacuna mark as typed (`glyph_layer: "lineara-raw"`).
2. On the nine records corrected from the editions on 2026-10-15
   (`linear_a/data/corrections.json`), `unicode_text` is built from the
   entry's sign table (`glyph_layer: "lineara-raw+corrections"`). Dotted signs
   are listed by offset in `unicode_text_doubtful`. The entries now say
   `applies_to: ["words", "glyph_text"]`; three rows carry glyph tokens the
   editions print outside the words, each with its page.
3. Where the raw layer cannot be used, the old text is kept and flagged
   (`glyph_layer: "lineara-derived"`, `glyph_layer_note` says why): the raw
   transcription is empty (883) or a group listing (18).
4. No glyph text: `glyph_layer: "none"` (175). `sigla` is reserved; no record
   has a glyph text from SigLA.

## The result

| glyph_layer | records |
|---|---|
| lineara-raw | 799 |
| lineara-raw+corrections | 9 |
| lineara-derived | 901 |
| sigla | 0 |
| none | 175 |

`unicode_text` changes on 329 records (320 raw texts differ from the derived
text, the 9 corrected records; HT 1 and KH Zc 106 had no `unicode_text` and now
have their raw text). Lacuna marks in `unicode_text`: 2,261 before, 2,141 after;
records with one or more: 531 before, 533 after.

`scripts/layer_check.py`: population 630 to 632 (HT 1, KH Zc 106), agree 111
to 114, class f (reading conflict) 13 to 16. Four records leave class f (HT Zd
157+156, KO (?)Zf2, PH Zb 5, PK Za 8: the glyph text now agrees with their
raw-layer or edition words). Seven join it, where the raw text differs from the
SigLA words: HT 103, HT 6b, HT 97b, PS Za 2, ZA 9, ZA 10a, ZA 10b.

## Not changed

The raw layer's own errors stay in the text except on the nine corrected
records; the edition comparison of 2026-10-17 lists the ones found.
