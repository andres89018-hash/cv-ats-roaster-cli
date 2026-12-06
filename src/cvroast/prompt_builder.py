"""Strict anti-fabrication CV rewrite prompt builder."""

from __future__ import annotations

from typing import List

from cvroast.auditor import AuditResult


def build_audit_prompt(cv_text: str, jd_text: str, audit: AuditResult) -> str:
    """Generate a strict auditor prompt to rewrite weak CV bullets without inventing experience."""
    missing_str = ", ".join(audit.missing_keywords) if audit.missing_keywords else "Ninguno"
    weak_lines: List[str] = []
    for idx, wb in enumerate(audit.weak_bullets, start=1):
        weak_lines.append(f"{idx}. \"{wb.text}\" -> Problemas: {'; '.join(wb.issues)}")
    weak_block = "\n".join(weak_lines) if weak_lines else "Ninguno detectado."

    return (
        f"Eres un Auditor Técnico de CVs y Reclutador ATS estricto. "
        f"Keyword de sesión: {audit.keyword}.\n\n"
        f"OBJETIVO:\n"
        f"Reescribir y fortalecer los bullets del CV para maximizar claridad, impacto y alineamiento ATS "
        f"con la oferta laboral, SIN INVENTAR NADA.\n\n"
        f"REGLAS ANTI-INVENCIÓN (INQUEBRANTABLES):\n"
        f"1. PROHIBIDO inventar experiencia laboral, cargos, empresas, proyectos, fechas ni tecnologías que no aparezcan en el CV original.\n"
        f"2. PROHIBIDO fabricar porcentajes, métricas o números falsos. Si un bullet necesita una métrica y el CV no la tiene, "
        f"usa un marcador explícito como `[X%]`, `[N usuarios]` o `[T horas]` y pregúntale al candidato el dato real.\n"
        f"3. Para los keywords faltantes de la oferta ({missing_str}), NO los agregues automáticamente: "
        f"primero pregunta al candidato si realmente los ha usado y en qué proyecto.\n"
        f"4. Usa la fórmula: Verbo de acción fuerte + Contexto técnico + Resultado medible (o placeholder).\n\n"
        f"DIAGNÓSTICO PREVIO (OFFLINE):\n"
        f"- ATS Match Score actual: {audit.ats_match_score}/100\n"
        f"- Keywords faltantes: {missing_str}\n"
        f"- Bullets débiles a priorizar:\n{weak_block}\n\n"
        f"=== CV ORIGINAL ===\n"
        f"{cv_text.strip()}\n\n"
        f"=== OFERTA LABORAL (JD) ===\n"
        f"{jd_text.strip()}\n\n"
        f"FORMATO DE SALIDA ESPERADO:\n"
        f"1. Lista de preguntas rápidas al candidato para confirmar métricas reales y keywords faltantes.\n"
        f"2. Propuesta de reescritura por cada bullet débil (Antes -> Después con placeholders si faltan datos).\n"
        f"3. Veredicto honesto sobre qué brechas reales debe estudiar o practicar antes de postular.\n"
    )
