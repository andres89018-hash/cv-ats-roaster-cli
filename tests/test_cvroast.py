"""Unit tests for cv-ats-roaster-cli."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import unittest

from cvroast.auditor import audit_cv, format_audit_report
from cvroast.cli import main
from cvroast.prompt_builder import build_audit_prompt


REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_CV = REPO_ROOT / "examples" / "cv-junior.md"
EXAMPLE_JD = REPO_ROOT / "examples" / "oferta-backend.md"


class AuditorTests(unittest.TestCase):
    def test_audit_example_cv_and_jd(self) -> None:
        cv_text = EXAMPLE_CV.read_text(encoding="utf-8")
        jd_text = EXAMPLE_JD.read_text(encoding="utf-8")
        result = audit_cv(cv_text, jd_text, cv_name="cv-junior.md", jd_name="oferta-backend.md")

        self.assertEqual(result.keyword, "EMPLEO")
        self.assertGreaterEqual(result.ats_match_score, 0)
        self.assertLessEqual(result.ats_match_score, 100)

        # Present in cv-junior.md
        matched_lower = {k.lower() for k in result.matched_keywords}
        self.assertIn("python", matched_lower)
        self.assertIn("fastapi", matched_lower)
        self.assertIn("postgresql", matched_lower)

        # Missing from cv-junior.md
        missing_lower = {k.lower() for k in result.missing_keywords}
        self.assertIn("docker", missing_lower)
        self.assertIn("pytest", missing_lower)
        self.assertIn("redis", missing_lower)

        # Bullet quality: 5 experience bullets (3 weak, 2 strong with verb + metric)
        self.assertEqual(result.total_bullets, 5)
        self.assertEqual(len(result.strong_bullets), 2)
        self.assertEqual(len(result.weak_bullets), 3)

        report = format_audit_report(result)
        self.assertIn("ATS Match Score:", report)
        self.assertIn("Keywords críticos faltantes", report)

    def test_strong_cv_scores_higher_than_weak_cv(self) -> None:
        jd = "Requisitos: Python, FastAPI, PostgreSQL, Docker, pytest."
        strong_cv = (
            "- Implementé una API REST con Python, FastAPI, PostgreSQL y Docker, logrando 95% de cobertura con pytest.\n"
        )
        weak_cv = (
            "- Hice tareas en Python.\n"
        )
        strong_res = audit_cv(strong_cv, jd)
        weak_res = audit_cv(weak_cv, jd)

        self.assertGreater(strong_res.ats_match_score, weak_res.ats_match_score)
        self.assertEqual(strong_res.ats_match_score, 100)


class PromptBuilderTests(unittest.TestCase):
    def test_prompt_has_anti_fabrication_rules(self) -> None:
        cv_text = EXAMPLE_CV.read_text(encoding="utf-8")
        jd_text = EXAMPLE_JD.read_text(encoding="utf-8")
        result = audit_cv(cv_text, jd_text)
        prompt = build_audit_prompt(cv_text, jd_text, result)

        self.assertIn("REGLAS ANTI-INVENCIÓN", prompt)
        self.assertIn("PROHIBIDO inventar experiencia", prompt)
        self.assertIn("PROHIBIDO fabricar porcentajes", prompt)
        self.assertIn("EMPLEO", prompt)
        self.assertIn("Docker", prompt)


class CliTests(unittest.TestCase):
    def test_cli_audit_json(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["audit", "--cv", str(EXAMPLE_CV), "--jd", str(EXAMPLE_JD), "--json"])

        self.assertEqual(code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["keyword"], "EMPLEO")
        self.assertIn("ats_match_score", payload)
        self.assertIn("missing_keywords", payload)
        self.assertIn("weak_bullets", payload)

    def test_cli_fail_below_returns_exit_code_2(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(
                ["audit", "--cv", str(EXAMPLE_CV), "--jd", str(EXAMPLE_JD), "--fail-below", "99"]
            )

        self.assertEqual(code, 2)
        self.assertIn("ATS Match Score:", stdout.getvalue())

    def test_cli_prompt(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["prompt", "--cv", str(EXAMPLE_CV), "--jd", str(EXAMPLE_JD)])

        self.assertEqual(code, 0)
        self.assertIn("REGLAS ANTI-INVENCIÓN", stdout.getvalue())

    def test_cli_missing_file_returns_1(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["audit", "--cv", "no-existe.md", "--jd", str(EXAMPLE_JD)])

        self.assertEqual(code, 1)
        self.assertIn("Error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
