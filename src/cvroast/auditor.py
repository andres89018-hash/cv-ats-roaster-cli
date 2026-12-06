"""Offline ATS keyword matcher and CV bullet quality auditor."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import re
import unicodedata
from typing import List, Set


_STOPWORDS: Set[str] = {
    "a", "al", "algo", "ante", "are", "as", "at", "bajo", "basico", "basicos",
    "be", "by", "colaborar", "como", "con", "conocimientos", "contra", "de",
    "del", "desarrollo", "disenar", "el", "en", "entre", "equipo", "escribir",
    "es", "esta", "estar", "este", "for", "from", "hacia", "hasta", "in", "is",
    "la", "las", "lo", "los", "mantener", "mas", "mediante", "o", "of", "on",
    "or", "para", "por", "que", "se", "sin", "sobre", "su", "sus", "the", "to",
    "trabajar", "un", "una", "uno", "unos", "with", "y",
    # Section header words
    "responsabilidades", "requisitos", "tecnicos", "perfil", "experiencia",
    "habilidades", "proyectos", "junior", "senior", "mid", "desarrollador",
    "desarrolladora", "ingeniero", "ingeniera", "buscamos", "oferta",
}

_KNOWN_MULTIWORD_TERMS: List[str] = [
    "github actions",
    "ci/cd",
    "node.js",
    "next.js",
    "spring boot",
    "react native",
    "machine learning",
    "data engineering",
    "unit testing",
    "pruebas unitarias",
    "pruebas automatizadas",
    "apis rest",
    "api rest",
    "rest api",
]

_KNOWN_TECH_KEYWORDS: Set[str] = {
    "python", "fastapi", "django", "flask", "postgresql", "postgres", "mysql",
    "sql", "nosql", "mongodb", "redis", "caching", "docker", "kubernetes",
    "pytest", "unittest", "git", "github", "gitlab", "linux", "bash", "aws",
    "gcp", "azure", "terraform", "typescript", "javascript", "react", "vue",
    "angular", "node", "java", "go", "golang", "rust", "c++", "c#", "graphql",
    "grpc", "kafka", "rabbitmq", "celery", "sqlalchemy", "alembic", "pydantic",
    "swagger", "openapi", "jwt", "oauth2", "html", "css", "tailwind", "pandas",
    "numpy", "spark", "airflow", "etl", "rest", "api", "apis", "ci/cd",
}

_STRONG_ACTION_VERBS: Set[str] = {
    # Spanish (past 1st person & infinitive)
    "disene", "implemente", "optimice", "reduje", "automatice", "construi",
    "desplegue", "migre", "integre", "arquitecte", "desarrolle", "escale",
    "refactorice", "cree", "configure", "monitoree", "diagnostique", "acelere",
    "elimine", "aumente", "mejore", "estandarice", "documente", "probe",
    "lidero", "lidere", "coordine", "entregue",
    # English
    "architected", "automated", "built", "configured", "created", "decreased",
    "delivered", "deployed", "designed", "developed", "diagnosed", "eliminated",
    "engineered", "enhanced", "established", "implemented", "improved",
    "increased", "integrated", "launched", "led", "migrated", "monitored",
    "optimized", "reduced", "refactored", "scaled", "shipped", "standardized",
    "streamlined", "tested",
}

_WEAK_VERBS: Set[str] = {
    "hice", "trabaje", "ayude", "participe", "estuve", "fui", "apoye",
    "colabore", "realice", "maneje", "use", "utilice",
    "did", "worked", "helped", "assisted", "participated", "handled", "used",
    "was", "were",
}

_BULLET_LINE_RE = re.compile(r"^\s*(?:[-*•]|(?:\d+[.)]))\s+(.+?)\s*$")
_SKILL_LIST_RE = re.compile(r"^(?:\*\*)?[A-Za-zÁÉÍÓÚÑáéíóúñ\s/]{2,35}(?:\*\*)?:\s+.+$")
_ACRONYM_RE = re.compile(r"\b[A-Z][A-Z0-9/+.#-]{1,12}\b")
_WORD_TOKEN_RE = re.compile(r"[a-zA-Z0-9áéíóúñÁÉÍÓÚÑ+#./-]{2,}")
_YEAR_ONLY_RE = re.compile(r"^(?:19|20)\d{2}$")
_METRIC_RE = re.compile(
    r"(?:\b\d+(?:[.,]\d+)?\s*(?:%|ms|s|x|k|m|horas?|hrs?|mins?|minutos?|días?|dias?|semanas?|meses?|registros?|usuarios?|clientes?|requests?|endpoints?|pruebas?|tests?|consultas?|tablas?)\b|\$\s*\d+|\b\d+(?:[.,]\d+)?%|\b\d{2,}\b)",
    re.IGNORECASE,
)


def _strip_accents(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


def _normalize(text: str) -> str:
    return _strip_accents(text).lower()


@dataclass
class BulletAudit:
    text: str
    has_strong_verb: bool
    has_metric: bool
    is_weak: bool
    issues: List[str] = field(default_factory=list)
    suggestion: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class AuditResult:
    cv_name: str
    jd_name: str
    keyword: str
    ats_match_score: int
    keyword_coverage_pct: int
    bullet_quality_pct: int
    matched_keywords: List[str] = field(default_factory=list)
    missing_keywords: List[str] = field(default_factory=list)
    total_bullets: int = 0
    weak_bullets: List[BulletAudit] = field(default_factory=list)
    strong_bullets: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "cv_name": self.cv_name,
            "jd_name": self.jd_name,
            "keyword": self.keyword,
            "ats_match_score": self.ats_match_score,
            "keyword_coverage_pct": self.keyword_coverage_pct,
            "bullet_quality_pct": self.bullet_quality_pct,
            "matched_keywords": list(self.matched_keywords),
            "missing_keywords": list(self.missing_keywords),
            "total_bullets": self.total_bullets,
            "weak_bullets_count": len(self.weak_bullets),
            "weak_bullets": [b.to_dict() for b in self.weak_bullets],
            "strong_bullets": list(self.strong_bullets),
            "suggestions": list(self.suggestions),
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


def extract_jd_keywords(jd_text: str) -> List[str]:
    """Extract critical technical and domain keywords from a job description."""
    norm_jd = _normalize(jd_text)
    found: List[str] = []
    seen_norm: Set[str] = set()

    def _add(term: str) -> None:
        key = _normalize(term).strip(".,;:()[]{}")
        if not key or key in _STOPWORDS or key in seen_norm or key.isdigit():
            return
        seen_norm.add(key)
        found.append(term.strip(".,;:()[]{}"))

    for phrase in _KNOWN_MULTIWORD_TERMS:
        if re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", norm_jd):
            _add(phrase)

    for acronym in _ACRONYM_RE.findall(jd_text):
        _add(acronym)

    for raw_tok in _WORD_TOKEN_RE.findall(jd_text):
        tok_norm = _normalize(raw_tok).strip(".,;:()[]{}")
        if tok_norm in _KNOWN_TECH_KEYWORDS:
            _add(raw_tok)

    return found


def _contains_keyword(norm_cv: str, keyword: str) -> bool:
    norm_kw = _normalize(keyword)
    if norm_kw in ("api", "apis"):
        return bool(re.search(r"(?<!\w)apis?(?!\w)", norm_cv))
    if norm_kw in ("rest", "api rest", "apis rest", "rest api"):
        return bool(re.search(r"(?<!\w)rest(?!\w)", norm_cv))
    return bool(re.search(rf"(?<!\w){re.escape(norm_kw)}(?!\w)", norm_cv))


def _extract_experience_bullets(cv_text: str) -> List[str]:
    bullets: List[str] = []
    for line in cv_text.splitlines():
        m = _BULLET_LINE_RE.match(line)
        if not m:
            continue
        body = m.group(1).strip()
        # Skip heading-only project titles like "- **API de Gestión de Tareas**"
        if body.startswith("**") and body.endswith("**"):
            continue
        # Skip pure skill-list bullets like "- Lenguajes: Python, SQL"
        if _SKILL_LIST_RE.match(body):
            continue
        if len(body.split()) >= 4:
            bullets.append(body)
    return bullets


def _has_impact_metric(bullet: str) -> bool:
    for match in _METRIC_RE.findall(bullet):
        token = match.strip()
        if _YEAR_ONLY_RE.match(token):
            continue
        return True
    return False


def _audit_bullet(bullet: str) -> BulletAudit:
    first_word_raw = bullet.lstrip("*-• \t\"'").split(maxsplit=1)[0] if bullet.strip() else ""
    first_word = _normalize(first_word_raw).strip(".,;:()[]")

    has_strong_verb = first_word in _STRONG_ACTION_VERBS
    has_metric = _has_impact_metric(bullet)

    issues: List[str] = []
    if not has_strong_verb:
        if first_word in _WEAK_VERBS:
            issues.append(f"Verbo débil al inicio ('{first_word_raw}')")
        else:
            issues.append("Falta verbo de acción fuerte al inicio")
    if not has_metric:
        issues.append("Falta métrica o resultado numérico verificable")

    is_weak = bool(issues)
    if is_weak:
        suggestion = (
            "Reescribe con formato [Verbo fuerte en pasado] + [qué construiste/mejoraste] + "
            "[impacto medible real, p. ej. %, tiempo ahorrado, usuarios o latencia]."
        )
    else:
        suggestion = "Bullet sólido con verbo de acción y métrica."

    return BulletAudit(
        text=bullet,
        has_strong_verb=has_strong_verb,
        has_metric=has_metric,
        is_weak=is_weak,
        issues=issues,
        suggestion=suggestion,
    )


def audit_cv(
    cv_text: str,
    jd_text: str,
    cv_name: str = "cv.md",
    jd_name: str = "oferta.md",
) -> AuditResult:
    """Audit a CV against a Job Description offline and compute ats_match_score (0-100)."""
    jd_keywords = extract_jd_keywords(jd_text)
    norm_cv = _normalize(cv_text)

    matched: List[str] = []
    missing: List[str] = []
    for kw in jd_keywords:
        if _contains_keyword(norm_cv, kw):
            matched.append(kw)
        else:
            missing.append(kw)

    if jd_keywords:
        keyword_coverage_pct = round((len(matched) / len(jd_keywords)) * 100)
    else:
        keyword_coverage_pct = 100

    bullets = _extract_experience_bullets(cv_text)
    weak_bullets: List[BulletAudit] = []
    strong_bullets: List[str] = []

    for b in bullets:
        audited = _audit_bullet(b)
        if audited.is_weak:
            weak_bullets.append(audited)
        else:
            strong_bullets.append(b)

    if bullets:
        bullet_quality_pct = round((len(strong_bullets) / len(bullets)) * 100)
    else:
        bullet_quality_pct = 0

    ats_match_score = max(
        0,
        min(100, round(0.65 * keyword_coverage_pct + 0.35 * bullet_quality_pct)),
    )

    suggestions: List[str] = []
    if missing:
        suggestions.append(
            f"Incorpora (solo si tienes experiencia real con ellos) los keywords faltantes de la oferta: "
            f"{', '.join(missing[:8])}."
        )
    if weak_bullets:
        suggestions.append(
            f"Fortalece {len(weak_bullets)} de {len(bullets)} bullets débiles añadiendo verbos de acción "
            f"(p. ej. Diseñé, Implementé, Optimicé, Automaticé) y métricas concretas."
        )
    if not bullets:
        suggestions.append(
            "Agrega bullets con logros concretos en tus secciones de Proyectos o Experiencia."
        )
    if not missing and not weak_bullets and bullets:
        suggestions.append(
            "Buen alineamiento base con la oferta; valida el orden de proyectos para priorizar lo más relevante."
        )

    return AuditResult(
        cv_name=cv_name,
        jd_name=jd_name,
        keyword="EMPLEO",
        ats_match_score=ats_match_score,
        keyword_coverage_pct=keyword_coverage_pct,
        bullet_quality_pct=bullet_quality_pct,
        matched_keywords=matched,
        missing_keywords=missing,
        total_bullets=len(bullets),
        weak_bullets=weak_bullets,
        strong_bullets=strong_bullets,
        suggestions=suggestions,
    )


def format_audit_report(result: AuditResult) -> str:
    """Render an AuditResult as a readable terminal report."""
    lines: List[str] = [
        f"# Auditoría ATS de CV ({result.keyword})",
        f"CV: {result.cv_name} | Oferta: {result.jd_name}",
        (
            f"ATS Match Score: {result.ats_match_score}/100 "
            f"(Keywords: {result.keyword_coverage_pct}% | Calidad de bullets: {result.bullet_quality_pct}%)"
        ),
        "",
        f"## Keywords presentes ({len(result.matched_keywords)})",
        f"  {', '.join(result.matched_keywords) if result.matched_keywords else 'Ninguno detectado'}",
        "",
        f"## Keywords críticos faltantes ({len(result.missing_keywords)})",
        f"  {', '.join(result.missing_keywords) if result.missing_keywords else 'Ninguno faltante'}",
        "",
        f"## Bullets débiles detectados ({len(result.weak_bullets)}/{result.total_bullets})",
    ]

    if result.weak_bullets:
        for idx, wb in enumerate(result.weak_bullets, start=1):
            lines.append(f"  {idx}. \"{wb.text}\"")
            lines.append(f"     - Problemas: {'; '.join(wb.issues)}")
            lines.append(f"     - Sugerencia: {wb.suggestion}")
    else:
        lines.append("  Ningún bullet débil detectado.")

    lines.append("")
    lines.append("## Sugerencias concretas")
    for s in result.suggestions:
        lines.append(f"  - {s}")

    return "\n".join(lines) + "\n"
