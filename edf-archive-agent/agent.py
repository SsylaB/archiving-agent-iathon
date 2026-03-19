"""
EDF Archive Agent — Orchestrateur principal
IBM IA-THON with EDF

Usage:
    python agent.py [--input input/] [--output output/]
"""

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tools.tools import (
    classify_document,
    generate_report,
    read_document,
    summarize_document,
)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".pptx", ".txt"}


def _log(msg: str, level: str = "INFO"):
    ts = datetime.now().strftime("%H:%M:%S")
    prefix = {"INFO": "ℹ", "OK": "✓", "WARN": "⚠", "ERR": "✗"}.get(level, "•")
    print(f"  [{ts}] {prefix} {msg}")


def _scan_folder(folder: Path) -> list:
    files = []
    for ext in SUPPORTED_EXTENSIONS:
        files.extend(folder.glob(f"*{ext}"))
        files.extend(folder.glob(f"*{ext.upper()}"))
    return sorted(set(files))


def process_document(file_path: Path) -> dict:
    result = {
        "file_name": file_path.name, "file_path": str(file_path),
        "file_type": file_path.suffix.lower(),
        "typologie": None, "typologie_detaillee": None,
        "delai_conservation": None, "methode": None, "confidence": 0.0,
        "summary": "", "keywords": [],
        "char_count": 0, "word_count": 0, "error": None,
    }

    _log(f"Lecture  → {file_path.name}")
    read_result = read_document(str(file_path))
    if read_result.get("error"):
        _log(f"Erreur lecture : {read_result['error']}", "ERR")
        result["error"] = read_result["error"]
        return result
    text = read_result.get("text", "")
    _log(f"{len(text):,} caractères extraits", "OK")

    _log("Classification …")
    clf = classify_document(file_path.name, text)
    result.update({
        "typologie":           clf["typologie"],
        "typologie_detaillee": clf["typologie_detaillee"],
        "delai_conservation":  clf["delai_conservation"],
        "methode":             clf["methode"],
        "confidence":          clf["confidence"],
    })
    _log(f"{clf['typologie']} > {clf['typologie_detaillee']} "
         f"(confiance: {round(clf['confidence']*100)}%  méthode: {clf['methode']})", "OK")

    _log("Résumé …")
    summ = summarize_document(text)
    result.update({
        "summary":    summ["summary"],
        "keywords":   summ["keywords"],
        "char_count": summ["char_count"],
        "word_count": summ["word_count"],
    })
    _log(f"Mots-clés : {', '.join(summ['keywords'][:5])}", "OK")

    return result


def run_agent(input_folder: str = "input", output_folder: str = "output") -> dict:
    input_path  = Path(input_folder)
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 62)
    print("  EDF Archive Agent  —  IBM IA-THON")
    print("=" * 62)

    files = _scan_folder(input_path)
    if not files:
        print(f"\n  Aucun fichier supporté dans « {input_path} »")
        return {"error": "no_files"}

    print(f"\n  {len(files)} fichier(s) détecté(s) dans « {input_path} »\n")

    results = []
    for i, fp in enumerate(files, 1):
        print(f"\n  [{i}/{len(files)}] {'─'*50}")
        try:
            r = process_document(fp)
        except Exception as exc:
            _log(f"Exception : {exc}", "ERR")
            r = {
                "file_name": fp.name, "file_path": str(fp),
                "file_type": fp.suffix.lower(), "error": str(exc),
                "typologie": None, "typologie_detaillee": None,
                "delai_conservation": None, "methode": None, "confidence": 0.0,
                "summary": "", "keywords": [], "char_count": 0, "word_count": 0,
            }
        results.append(r)

    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = str(output_path / f"classification_report_{timestamp}.xlsx")
    json_path   = str(output_path / f"classification_results_{timestamp}.json")

    # ── Copie des fichiers dans les dossiers de classification ────────────
    print(f"\n{'─'*62}")
    _log("Archivage des fichiers …")
    for r in results:
        typologie  = r.get("typologie")
        detail     = r.get("typologie_detaillee")
        src        = Path(r["file_path"])
        if typologie and detail and src.exists():
            dest_dir = output_path / typologie / detail
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest_dir / src.name)
            _log(f"{src.name} → {typologie}/{detail}/", "OK")
        else:
            dest_dir = output_path / "_non_classifie"
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest_dir / src.name)
            _log(f"{src.name} → _non_classifie/", "WARN")

    print(f"\n{'─'*62}")
    _log("Génération du rapport Excel …")
    results_json = json.dumps(results, ensure_ascii=False)
    report_meta  = generate_report(results_json, report_path)

    with open(json_path, "w", encoding="utf-8") as f:
        f.write(results_json)

    print(f"\n{'='*62}")
    print(f"  ✓ Rapport : {Path(report_path).name}")
    print(f"  ✓ {report_meta['classified']}/{report_meta['total_files']} fichier(s) classé(s)")
    if report_meta["errors"]:
        print(f"  ⚠ {report_meta['errors']} fichier(s) en erreur")
    print("=" * 62 + "\n")

    return {**report_meta, "report_path": report_path, "json_path": json_path}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="EDF Archive Classification Agent")
    parser.add_argument("--input",  default="input",  help="Dossier source")
    parser.add_argument("--output", default="output", help="Dossier de sortie")
    args = parser.parse_args()
    result = run_agent(args.input, args.output)
    sys.exit(0 if "error" not in result else 1)
