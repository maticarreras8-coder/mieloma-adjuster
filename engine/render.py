def render_recommendation(rec: dict) -> str:
    drug = rec.get("drug", "Droga")
    action = rec.get("recommendation", "continue").upper()
    details = rec.get("details", {}) or {}
    advice = rec.get("advice", []) or []

    lines: list[str] = []
    lines.append(f"{drug} — RECOMENDACIÓN")
    lines.append(f"Conducta: {action}")

    scenario = details.get("scenario")
    if scenario:
        lines.append(f"Escenario: {scenario}")

    reason = details.get("reason")
    if reason:
        lines.append(f"Motivo: {reason}")

    # Dosis/ajuste
    dose_text = details.get("dose") or details.get("dose_change")
    if dose_text:
        lines.append(f"Dosis/ajuste: {dose_text}")

        # Si es reducción por nivel: próximo nivel + mg totales por BSA
        current = details.get("current_dose")
        dose_levels = details.get("dose_levels")
        dose_unit = (details.get("dose_unit") or "").strip()  # ej "mg/m²"
        bsa = details.get("bsa")

        if current is not None and isinstance(dose_levels, list) and "Reducir 1 nivel" in str(dose_text):
            try:
                idx = dose_levels.index(current)
                if idx + 1 < len(dose_levels):
                    next_level = dose_levels[idx + 1]
                    unit_str = f" {dose_unit}" if dose_unit else ""
                    lines.append(f"Dosis sugerida tras reducción: {next_level}{unit_str}")

                    if bsa is not None and dose_unit == "mg/m²":
                        total_mg = float(next_level) * float(bsa)
                        lines.append(f"Equivalente total (BSA): {total_mg:.1f} mg")
            except Exception:
                pass

    restart = details.get("restart")
    if restart:
        lines.append(f"Reinicio: {restart}")

    notes = details.get("notes")
    if notes:
        lines.append(f"Notas: {notes}")

    if advice:
        lines.append("")
        lines.append("PLAN / CHECKLIST")
        for a in advice:
            lines.append(f"- {a}")

    return "\n".join(lines)

