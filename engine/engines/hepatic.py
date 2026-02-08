def hepatic_engine(patient, drug):
    """
    Hepatic adjustment engine (v2) – Myeloma Multiple.
    Inputs:
      - patient.ast_x_lsn, patient.alt_x_lsn, patient.bilirubin_x_lsn
      - optional: patient.bilirubin_mg_dl (PACE doxo/etop)
      - optional: patient.child_pugh ("A","B","C") for ixazomib/selinexor (default None)
    """

    if not drug.adjust_hepatic:
        return None

    ast = patient.ast_x_lsn
    alt = patient.alt_x_lsn
    bt_x = patient.bilirubin_x_lsn
    bt_mg = getattr(patient, "bilirubin_mg_dl", 0.0)
    child = getattr(patient, "child_pugh", None)

    def cont():
        return {"action": "continue", "severity": "none"}

    def suspend(reason, restart, dose_change=None, notes=None, severity="critical"):
        out = {
            "action": "suspend",
            "severity": severity,
            "reason": reason,
            "restart": restart
        }
        if dose_change:
            out["dose_change"] = dose_change
        if notes:
            out["notes"] = notes
        return out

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
    # LENALIDOMIDA (tto/mant)
    # =========================
    if drug.name == "Lenalidomida":
        if ast > 3 or alt > 3 or bt_x > 2:
            return suspend(
                reason="AST/ALT > 3× LSN o BT > 2× LSN",
                restart="AST/ALT ≤ 2–3× LSN y BT normal",
                dose_change="Reiniciar a dosis reducida (según escalones)"
            )
        return cont()

    # =========================
    # POMALIDOMIDA
    # =========================
    if drug.name == "Pomalidomida":
        if ast > 5 or alt > 5 or bt_x > 2:
            return suspend(
                reason="AST/ALT > 5× LSN o BT > 2× LSN",
                restart="AST/ALT ≤ 2–3× LSN",
                dose_change="-1 nivel (4→3→2 mg)"
            )
        if ast > 3 or alt > 3:
            return suspend(
                reason="AST/ALT > 3× LSN",
                restart="AST/ALT ≤ 2–3× LSN",
                dose_change="-1 nivel (4→3→2 mg)"
            )
        return cont()

    # =========================
    # TALIDOMIDA
    # =========================
    if drug.name == "Talidomida":
        if ast > 5 or alt > 5:
            return suspend(
                reason="AST/ALT > 5× LSN",
                restart="AST/ALT < 2× LSN",
                dose_change="Reiniciar a dosis reducida",
                notes="Hepatitis clínica: suspensión definitiva"
            )
        return cont()

    # =========================
    # BORTEZOMIB
    # =========================
    if drug.name == "Bortezomib":
        if ast > 3 or alt > 3 or bt_x > 1.5:
            return suspend(
                reason="AST/ALT > 3× LSN o BT > 1.5× LSN",
                restart="AST/ALT < 2× LSN y BT normal",
                dose_change="Reiniciar 1 mg/m² (si recurre: 0,7 mg/m²)"
            )
        return cont()

    # =========================
    # CARFILZOMIB
    # =========================
    if drug.name == "Carfilzomib":
        if ast > 3 or alt > 3 or bt_x > 2:
            return suspend(
                reason="AST/ALT > 3× LSN o BT > 2× LSN",
                restart="AST/ALT < 2× LSN",
                dose_change="Reducir 1 nivel de dosis"
            )
        return cont()

    # =========================
    # IXAZOMIB
    # =========================
    if drug.name == "Ixazomib":
        if child in ["B", "C"]:
            # Ajuste por Child-Pugh
            # (esto no es “suspender”, es ajuste basal)
            base = reduce(dose="3 mg", reason=f"Child-Pugh {child} (B–C)")
        else:
            base = cont()

        if ast > 5 or alt > 5:
            return suspend(
                reason="AST/ALT > 5× LSN",
                restart="AST/ALT < 2–3× LSN",
                dose_change="Reiniciar a dosis reducida"
            )

        return base

    # =========================
    # CICLOFOSFAMIDA
    # =========================
    if drug.name == "Ciclofosfamida":
        if ast > 5 or alt > 5 or bt_x > 3:
            return suspend(
                reason="AST/ALT > 5× LSN o BT > 3× LSN",
                restart="AST/ALT < 2–3× LSN",
                dose_change="Reiniciar con reducción"
            )
        if 3 <= ast <= 5 or 3 <= alt <= 5:
            return reduce(
                dose="Reducir 25%",
                reason="AST/ALT 3–5× LSN",
                notes="Pro-droga hepática → ojo en cirrosis"
            )
        return cont()

    # =========================
    # MELFALÁN ORAL
    # =========================
    if drug.name == "Melfalan oral":
        if ast > 3 or alt > 3:
            return suspend(
                reason="AST/ALT > 3× LSN",
                restart="AST/ALT < 2× LSN",
                dose_change="Reducir dosis"
            )
        return cont()

    # =========================
    # DARATUMUMAB
    # =========================
    if drug.name in ["Daratumumab", "Isatuximab"]:
        if ast > 5 or alt > 5:
            return suspend(
                reason="AST/ALT > 5× LSN (evaluar suspensión)",
                restart="AST/ALT < 2–3× LSN",
                dose_change="Misma dosis"
            )
        return cont()

    # =========================
    # SELINEXOR
    # =========================
    if drug.name == "Selinexor":
        if child == "C":
            return avoid(
                reason="Child-Pugh C – evitar / precaución extrema"
            )
        if ast > 3 or alt > 3:
            return suspend(
                reason="AST/ALT > 3× LSN",
                restart="AST/ALT < 2× LSN",
                dose_change="Reducir (100 → 80 → 60 mg)"
            )
        return cont()

    # =========================
    # BELANTAMAB
    # =========================
    if drug.name == "Belantamab":
        if ast > 5 or alt > 5:
            return suspend(
                reason="AST/ALT > 5× LSN",
                restart="AST/ALT < 2–3× LSN",
                dose_change="Misma dosis o espaciar",
                notes="Ajustes más por ojo que por hígado"
            )
        return cont()

    # =========================
    # BISPECÍFICOS
    # =========================
    if drug.class_type == "BISPECIFIC" or drug.name in ["Teclistamab", "Elranatamab", "Talquetamab"]:
        if child == "C":
            return reduce(
                dose="Sin ajuste formal (precaución)",
                reason="Child-Pugh C (datos limitados)",
                notes="Elevaciones hepáticas pueden ser CRS-related",
                severity="critical"
            )
        if ast > 5 or alt > 5:
            return suspend(
                reason="AST/ALT > 5× LSN",
                restart="AST/ALT < 2–3× LSN",
                dose_change="Misma dosis tras resolución",
                notes="Elevaciones hepáticas suelen ser CRS-related"
            )
        return cont()

    # =========================
    # PACE: Cisplatino / Doxo / Etopósido
    # =========================
    if drug.name == "Cisplatino":
        return cont()  # sin ajuste hepático

    if drug.name == "Doxorrubicina":
        if bt_mg <= 0:
            return reduce(
                dose="No evaluable",
                reason="Falta BT en mg/dL para regla de doxorrubicina",
                notes="Cargar patient.bilirubin_mg_dl (mg/dL) para PACE",
                severity="critical"
            )
        if 1.2 <= bt_mg <= 3:
            return reduce(dose="50% dosis", reason="BT 1.2–3 mg/dL")
        if 3 < bt_mg <= 5:
            return reduce(dose="25% dosis", reason="BT 3–5 mg/dL", severity="critical")
        if bt_mg > 5:
            return avoid(reason="BT > 5 mg/dL – contraindicada")
        return cont()

    if drug.name == "Etoposido":
        if bt_mg <= 0:
            return reduce(
                dose="No evaluable",
                reason="Falta BT en mg/dL para regla de etopósido",
                notes="Cargar patient.bilirubin_mg_dl (mg/dL) para PACE",
                severity="critical"
            )
        if (1.5 <= bt_mg <= 3) or (ast > 3):
            return reduce(dose="50% dosis", reason="BT 1.5–3 mg/dL o AST > 3× LSN", severity="critical")
        if bt_mg > 3:
            return suspend(reason="BT > 3 mg/dL", restart="BT < 1.5 mg/dL", severity="critical")
        return cont()

    # Default conservador
    if ast > 5 or alt > 5 or bt_x > 3:
        return suspend(
            reason="Hepatotoxicidad severa",
            restart="AST/ALT < 2–3× LSN y BT en descenso"
        )

    return cont()

