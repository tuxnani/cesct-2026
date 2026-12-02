"""Command-line interface for batch Classical Telugu Resource Derivation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from telugu_rd.pipeline import DerivationPipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CESCT Classical Telugu Resource Derivation CLI — derive 10 categories of linguistic, prosodic, and publishing resources from raw OCR plain text."
    )
    parser.add_argument("input_file", help="Path to UTF-8 plain text / raw OCR Telugu file")
    parser.add_argument("-o", "--output-dir", default="output", help="Directory to write derived outputs (default: ./output)")
    parser.add_argument("-t", "--title", default="", help="Optional title for the text")
    parser.add_argument("-c", "--compare", default="", help="Optional second Telugu text file for stylometry & intertextual comparison")
    parser.add_argument("--compare-title", default="Comparison Text", help="Title for the comparison text")
    parser.add_argument("--kwic", default="", help="Optional keyword to print KWIC concordance lines to stdout")
    parser.add_argument("--concordance-mode", default="split", choices=["split", "surface"], help="Run KWIC on Sandhi-Split (padacchēda) tokens or raw surface tokens (default: split)")
    parser.add_argument("--search", default="", help="Optional search query (wildcard/regex/fuzzy)")
    parser.add_argument("--search-mode", default="wildcard", choices=["exact", "wildcard", "regex", "fuzzy", "meter", "rhyme", "prasa"])
    args = parser.parse_args()

    in_path = Path(args.input_file)
    if not in_path.exists():
        raise SystemExit(f"Error: input file not found: {in_path}")

    raw_text = in_path.read_text(encoding="utf-8")
    title = args.title or in_path.stem

    comp_text = None
    if args.compare:
        comp_path = Path(args.compare)
        if not comp_path.exists():
            raise SystemExit(f"Error: comparison file not found: {comp_path}")
        comp_text = comp_path.read_text(encoding="utf-8")

    pipeline = DerivationPipeline()
    session = pipeline.run(
        raw_text=raw_text,
        title=title,
        comparison_text=comp_text,
        comparison_title=args.compare_title,
    )

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Write all publishing & machine-readable formats
    (out_dir / "full_report.json").write_text(
        json.dumps(session.result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (out_dir / "normalized.txt").write_text(session.doc.normalized_text, encoding="utf-8")
    (out_dir / "padaccheda.txt").write_text(
        session.doc.sandhi_summary.get("padaccheda_text", ""), encoding="utf-8"
    )
    (out_dir / "corpus.tei.xml").write_text(session.to_tei_xml(), encoding="utf-8")
    (out_dir / "corpus.conllu").write_text(session.to_conllu(), encoding="utf-8")
    (out_dir / "csv_bundle.zip").write_bytes(session.to_csv_zip_bytes())
    session.write_sqlite(str(out_dir / "corpus.sqlite3"))
    (out_dir / "inverted_index.json").write_text(
        json.dumps(session.search_engine.export_inverted_index(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    stats = session.result["statistics"]["overview"]
    sandhi = session.doc.sandhi_summary
    etym = session.result["etymology"]["summary"]
    pros = session.result["prosody"]["summary"]

    print(f"=== CESCT Resource Derivation Complete: {title} ===")
    print(f"Cantos: {stats['cantos']} | Verses: {stats['verses']} | Lines: {stats['lines']} | Tokens: {stats['tokens']} (Padaccheda: {sandhi.get('total_padaccheda_tokens', 0)}, Split: {sandhi.get('split_rate_pct', 0)}%) | Types: {stats['types']} | TTR: {stats['ttr']}")
    print(f"Etymology: Tatsama {etym['tatsama_pct']}% | Tadbhava {etym['tadbhava_pct']}% | Desya {etym['desya_pct']}% | Anyadesya {etym['anyadesya_pct']}%")
    print(f"Prosody: Dominant Meter = {pros['dominant_meter']} | Yati Compliance = {pros['yati_compliance_pct']}% | Prasa Compliance = {pros['prasa_compliance_pct']}%")
    print(f"Outputs written to: {out_dir.resolve()}")

    if args.kwic:
        use_pada = args.concordance_mode == "split"
        print(f"\n--- KWIC Concordance ({'Padaccheda' if use_pada else 'Surface'}) for '{args.kwic}' ---")
        for hit in session.kwic(args.kwic, window=4, limit=25, use_padaccheda=use_pada):
            surf_note = f" [from: {hit['surface_token']}]" if hit.get("was_from_split") else ""
            print(f"[{hit['address']}] {hit['left']}  <<{hit['keyword']}>>  {hit['right']}{surf_note}")

    if args.search:
        print(f"\n--- Search ({args.search_mode}) for '{args.search}' ---")
        if args.search_mode == "meter":
            hits = session.search_engine.search_by_meter(args.search)
            for h in hits[:20]:
                print(f"[{h['address']}] {h['detected_meter']} ({h['telugu_meter']}) conf={h['confidence']} yati={h['yati_summary']['status']} prasa={h['prasa_summary']['status']}")
        elif args.search_mode in ("rhyme", "prasa"):
            hits = session.search_engine.search_by_rhyme(args.search, match_type="prasa" if args.search_mode == "prasa" else "ending")
            for h in hits[:20]:
                print(f"[{h['address']}] {h.get('matched_unit', h.get('word', ''))} | {h.get('line', '')}")
        else:
            hits = session.search_engine.search_text(args.search, mode=args.search_mode)
            for h in hits[:20]:
                print(f"[{h['address']}] {h['word']} ({h['iso15919']}) | {h['line']}")


if __name__ == "__main__":
    main()
