def renal_engine(patient, drug, crcl):
    """
    Renal adjustment engine (v2) – Myeloma Multiple.
    Inputs:
      - crcl: Cockcroft–Gault (mL/min)
      - patient.dialysis: bool
      - patient.on_maintenance: bool (Lenalidomida)
    Output:
      dict(action, severity, dose, reason, notes) or None
    """
    # POMALIDOMIDA: no ajuste por ClCr, EXCEPCIÓN diálisis (3 mg post)
    if drug.name == "Pomalidomida":
        if getattr(patient, "dialysis", False):
            return {
                "action": "reduce",
                "severity": "moderate",
                "dose": "3 mg/día post-diálisis",
                "reason": "Diálisis (excepción para pomalidomida)",
            }
        return None

    if not drug.adjust_renal:
        return None

    dialysis = getattr(patient, "dialysis", False)
    on_maint = getattr(patient, "on_maintenance", False)

    def cont():
        return {"action": "continue", "severity": "none"}

    def reduce(dose, reason, notes=None, severity="moderate"):
        out = {"action": "reduce", "severity": severity, "dose": dose, "reason": reason}
        if notes:
            out["notes"] = notes
        return out

    def avoid(reason, notes=None):
        out = {"action": "avoid", "severity": "critical", "reason": reason}
        if notes:
            out["notes"] = notes
        return out

    # =========================
    # LENALIDOMIDA
    # =========================
    if drug.name == "Lenalidomida":
        if not on_maint:
            # TRATAMIENTO
            if dialysis:
                return reduce(
                    dose="5 mg/día post-diálisis",
                    reason="Diálisis",
                    notes="Alto riesgo de citopenias en IR",
                    severity="critical"
                )
            if crcl >= 60:
                return cont()  # 25 mg d 1–21/28 (la UI lo mostrará)
            if 30 <= crcl < 60:
                return reduce(
                    dose="10–15 mg/día",
                    reason="ClCr 30–59 ml/min",
                    notes="Ajustar escalonadamente según tolerancia"
                )
            # <30 sin diálisis
            return reduce(
                dose="15 mg día por medio",
                reason="ClCr < 30 ml/min (sin diálisis)",
                notes="Alto riesgo de citopenias en IR",
                severity="critical"
            )

        else:
            # MANTENIMIENTO
            if crcl >= 60:
                return cont()  # 10 mg/d (puede escalar a 15)
            if 30 <= crcl < 60:
                return reduce(dose="5 mg/día", reason="ClCr 30–59 ml/min (mantenimiento)")
            # <30 o diálisis
            return reduce(
                dose="5 mg día por medio",
                reason="ClCr < 30 o diálisis (mantenimiento)",
                severity="critical"
            )

    # =========================
    # POMALIDOMIDA
    # =========================
    if drug.name == "Pomalidomida":
        if dialysis:
            return reduce(
                dose="3 mg/día post-diálisis",
                reason="Diálisis",
                notes="Eliminación no renal predominante; vigilar mielosupresión"
            )
        return cont()  # sin ajuste incluso <30 si no diálisis

    # =========================
    # TALIDOMIDA
    # =========================
    if drug.name == "Talidomida":
        return cont()  # no ajuste

    # =========================
    # BORTEZOMIB
    # =========================
    if drug.name == "Bortezomib":
        if dialysis:
            return reduce(dose="Sin ajuste (administrar post-diálisis)", reason="Diálisis")
        return cont()

    # =========================
    # CARFILZOMIB
    # =========================
    if drug.name == "Carfilzomib":
        # ≥15 sin ajuste inicial; <15/diálisis datos limitados
        if crcl >= 15 and not dialysis:
            return cont()
        return reduce(
            dose="Sin ajuste inicial, usar con precaución",
            reason="ClCr < 15 ml/min o diálisis (datos limitados)",
            notes="Suspender si deterioro renal agudo atribuible; hidratación cuidadosa (riesgo CV)",
            severity="critical"
        )

    # =========================
    # IXAZOMIB
    # =========================
    if drug.name == "Ixazomib":
        if crcl >= 30 and not dialysis:
            return cont()  # 4 mg
        return reduce(dose="3 mg", reason="ClCr < 30 o diálisis")

    # =========================
    # CICLOFOSFAMIDA
    # =========================
    if drug.name == "Ciclofosfamida":
        if crcl >= 30:
            return cont()
        if 10 <= crcl < 30:
            return reduce(dose="75% dosis", reason="ClCr 10–29 ml/min")
        return reduce(dose="50% dosis", reason="ClCr < 10 ml/min", severity="critical")

    # =========================
    # MELFALÁN ORAL (MP/VMP)
    # =========================
    if drug.name == "Melfalan oral":
        if crcl >= 30 and not dialysis:
            return cont()  # “dosis reducida habitual” (la UI lo detalla)
        if dialysis:
            return avoid(
                reason="Diálisis (evitar o dosis muy reducida)",
                notes="Muy mielotóxico en IR"
            )
        return reduce(
            dose="Reducir 25–50%",
            reason="ClCr < 30 ml/min",
            notes="Muy mielotóxico en IR",
            severity="critical"
        )

    # =========================
    # DARATUMUMAB
    # =========================
    if drug.name == "Daratumumab":
        return cont()

    # =========================
    # SELINEXOR
    # =========================
    if drug.name == "Selinexor":
        if crcl >= 15 and not dialysis:
            return cont()
        return reduce(
            dose="Sin ajuste formal (usar con cautela)",
            reason="ClCr < 15 ml/min o diálisis (datos limitados)",
            notes="Vigilar hiponatremia y citopenias",
            severity="critical"
        )

    # =========================
    # BELANTAMAB
    # =========================
    if drug.name == "Belantamab":
        if crcl >= 30 and not dialysis:
            return cont()
        return reduce(
            dose="Sin ajuste formal (precaución)",
            reason="ClCr < 30 ml/min (datos limitados)",
            notes="Ajustes más por toxicidad ocular",
            severity="critical"
        )

    # =========================
    # BISPECÍFICOS (Teclistamab / Elranatamab / Talquetamab)
    # =========================
    if drug.class_type == "BISPECIFIC" or drug.name in ["Teclistamab", "Elranatamab", "Talquetamab"]:
        if crcl >= 30 and not dialysis:
            return cont()
        return reduce(
            dose="Sin ajuste formal (monitoreo estrecho)",
            reason="ClCr < 30 o diálisis (datos limitados)",
            notes="Puede usarse con monitoreo estrecho",
            severity="moderate"
        )

    # =========================
    # PACE – drogas individuales
    # =========================
    if drug.name == "Cisplatino":
        if crcl >= 60:
            return cont()
        if 45 <= crcl < 60:
            return reduce(dose="Reducir 25%", reason="ClCr 45–59 ml/min", severity="critical")
        return avoid(
            reason="ClCr < 45 ml/min – evitar cisplatino",
            notes="Preferir carboplatino; hidratación + Mg/K obligatorios"
        )

    if drug.name == "Doxorrubicina":
        return cont()  # no ajuste renal

    if drug.name == "Etoposido":
        if crcl >= 50:
            return cont()
        if 15 <= crcl < 50:
            return reduce(dose="75% dosis", reason="ClCr 15–49 ml/min")
        return reduce(dose="50% dosis", reason="ClCr < 15 ml/min", severity="critical")

    # =========================
    # MELFALÁN HD (TAMO)
    # =========================
    if drug.name == "Melfalan HD":
        if dialysis:
            return reduce(
                dose="140 mg/m² (casos seleccionados)",
                reason="Diálisis",
                notes="En IR NO se recomienda 200 mg/m²; reducción por toxicidad sistémica/mucositis",
                severity="critical"
            )
        if crcl >= 60:
            return cont()  # 200 mg/m²
        if 40 <= crcl < 60:
            return reduce(
                dose="140 mg/m²",
                reason="ClCr 40–59 ml/min",
                notes="En IR NO se recomienda 200 mg/m²",
                severity="critical"
            )
        return reduce(
            dose="140 mg/m² (considerar riesgo–beneficio)",
            reason="ClCr < 40 ml/min",
            notes="Casos seleccionados; alto riesgo de toxicidad/mucositis",
            severity="critical"
        )

    # Default: si está marcado adjust_renal y no hay regla específica
    return cont()

