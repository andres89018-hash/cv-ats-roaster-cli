"""Command-line interface for cv-ats-roaster-cli."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import List, Optional

from cvroast import __version__
from cvroast.auditor import audit_cv, format_audit_report
from cvroast.prompt_builder import build_audit_prompt


def _read_text_file(file_path: str, label: str) -> tuple[str, str]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo de {label}: {file_path}")
    if not path.is_file():
        raise IsADirectoryError(f"La ruta de {label} no es un archivo válido: {file_path}")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError(f"El archivo de {label} está vacío: {file_path}")
    return path.name, content


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cvroast",
        description="Auditor offline de CV vs oferta laboral (ATS score, keywords, bullets débiles y prompt anti-invención).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser(
        "audit",
        help="Audita un CV frente a una oferta laboral (.md o .txt).",
    )
    audit_parser.add_argument("--cv", required=True, help="Ruta al CV (.md o .txt).")
    audit_parser.add_argument("--jd", required=True, help="Ruta a la oferta laboral (.md o .txt).")
    audit_parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime el resultado de la auditoría en JSON.",
    )
    audit_parser.add_argument(
        "--fail-below",
        type=int,
        default=None,
        metavar="SCORE",
        help="Devuelve código de salida 2 si ats_match_score es menor que SCORE.",
    )

    prompt_parser = subparsers.add_parser(
        "prompt",
        help="Genera un prompt auditor estricto para reescribir bullets sin inventar experiencia.",
    )
    prompt_parser.add_argument("--cv", required=True, help="Ruta al CV (.md o .txt).")
    prompt_parser.add_argument("--jd", required=True, help="Ruta a la oferta laboral (.md o .txt).")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        cv_name, cv_text = _read_text_file(args.cv, "CV")
        jd_name, jd_text = _read_text_file(args.jd, "oferta")
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    result = audit_cv(cv_text, jd_text, cv_name=cv_name, jd_name=jd_name)

    if args.command == "audit":
        if args.json:
            print(result.to_json())
        else:
            print(format_audit_report(result), end="")

        if args.fail_below is not None and result.ats_match_score < args.fail_below:
            return 2
        return 0

    if args.command == "prompt":
        print(build_audit_prompt(cv_text, jd_text, result), end="")
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
