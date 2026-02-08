def hematologic_engine(patient, drug):
    """
    Hematologic adjustment engine (v2) – Myeloma Multiple.
    Inputs:
      - patient.anc (x10^9/L)  [ej: 1.0 = 1000/mm3]
      - patient.platelets (x10^9/L) [ej: 50 = 50.000/mm3]
      - patient.on_maintenance (bool) for Lenalidomida
    Output:
      dict(action, severity, reason, restart, dose_change/notes) or None
    """

    if not drug.adjust_hematologic:
        return None

    anc = patient.anc
    plt = patient.platelets

    # Helper to build standard responses
    def suspend(reason, restart, dose_change=None, notes=None, severity="critical"):
        out = {
            "action": "suspend",
            "severity": severity,
            "reason": reason,
            "restart": restart,
        }
        if dose_change:
            out["dose_change"] = dose_change
        if notes:
            out["notes"] = notes
        return out

    def cont():
        return {"action": "continue", "severity": "none"}

    # =========================
    # IMiDs
    # =========================

    # LENALIDOMIDA
    if drug.name == "Lenalidomida":
        # TRATAMIENTO (inducción / recaída)
        if not getattr(patient, "on_maintenance", False):
            if anc < 0.5:
                return suspend(
                    reason="ANC < 500",
                    restart="ANC ≥ 1.000 y PLT ≥ 30.000",
                    dose_change="-1 nivel (25→15→10→5 mg)",
                    notes="Considerar G-CSF"
                )
            if plt < 25:
                return suspend(
                    reason="PLT < 25.000 (o sangrado)",
                    restart="ANC ≥ 1.000 y PLT ≥ 30.000",
                    dose_change="-1 nivel (25→15→10→5 mg)"
                )
            if anc < 1.0 or plt < 30:
                return suspend(
                    reason="ANC < 1.000 o PLT < 30.000",
                    restart="ANC ≥ 1.000 y PLT ≥ 30.000",
                    dose_change="-1 nivel"
                )
            return cont()

        # MANTENIMIENTO
        else:
            if anc < 0.75 or plt < 30:
                return suspend(
                    reason="ANC < 750 o PLT < 30.000 (mantenimiento)",
                    restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                    dose_change="Reducir (10→5 mg)",
                    notes="Puede asociarse G-CSF de sostén"
                )
            return cont()

    # POMALIDOMIDA
    if drug.name == "Pomalidomida":
        if anc < 0.5:
            return suspend(
                reason="ANC < 500",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="-1 nivel (4→3→2→1 mg)"
            )
        if plt < 25:
            return suspend(
                reason="PLT < 25.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="-1 nivel (4→3→2→1 mg)"
            )
        return cont()

    # TALIDOMIDA
    if drug.name == "Talidomida":
        # Tabla: “Neutropenia o trombocitopenia G3–4 → suspender; reinicio ANC ≥1000 y PLT ≥50”
        # Implementación práctica v2 (proxy por laboratorio):
        if anc < 1.0 or plt < 50:
            return suspend(
                reason="Citopenia significativa (proxy G3–4): ANC < 1.000 o PLT < 50.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Reiniciar a dosis menor",
                notes="Mielosupresión poco frecuente; vigilar más neuropatía"
            )
        return cont()

    # =========================
    # Proteasoma
    # =========================

    # BORTEZOMIB
    if drug.name == "Bortezomib":
        if anc < 0.5 or plt < 25:
            return suspend(
                reason="ANC < 500 o PLT < 25.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Reiniciar 1 mg/m² (si recurre: 0,7 mg/m²)",
                notes="Preferir semanal SC"
            )
        return cont()

    # CARFILZOMIB
    if drug.name == "Carfilzomib":
        if anc < 0.5 or plt < 25:
            return suspend(
                reason="ANC < 500 o PLT < 25.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Reducir 1 nivel de dosis",
                notes="Trombocitopenia cíclica frecuente (nadir D8–15)"
            )
        return cont()

    # IXAZOMIB
    if drug.name == "Ixazomib":
        if anc < 0.5 or plt < 30:
            return suspend(
                reason="ANC < 500 o PLT < 30.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Reducir (4 → 3 → 2,3 mg)"
            )
        return cont()

    # =========================
    # Alquilantes / quimio oral
    # =========================

    # CICLOFOSFAMIDA (oral o IV)
    if drug.name == "Ciclofosfamida":
        if anc < 1.0 or plt < 50:
            return suspend(
                reason="ANC < 1.000 o PLT < 50.000",
                restart="ANC ≥ 1.500 y PLT ≥ 75.000",
                dose_change="Reiniciar con reducción 25–50%"
            )
        return cont()

    # MELFALÁN ORAL (MP / VMP) – no trasplante
    if drug.name == "Melfalan oral":
        if anc < 1.0 or plt < 50:
            return suspend(
                reason="ANC < 1.000 o PLT < 50.000",
                restart="ANC ≥ 1.500 y PLT ≥ 75.000",
                dose_change="Reducir dosis en ciclos siguientes"
            )
        return cont()

    # =========================
    # mAbs / nuevas
    # =========================

    # DARATUMUMAB / ISATUXIMAB
    if drug.name in ["Daratumumab", "Isatuximab"]:
        if anc < 0.5 or plt < 25:
            return suspend(
                reason="ANC < 500 o PLT < 25.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Misma dosis (no requiere reducción)",
                notes="Evaluar causa combinada (IMiDs / IP)"
            )
        return cont()


    # SELINEXOR
    if drug.name == "Selinexor":
        if anc < 1.0 or plt < 50:
            return suspend(
                reason="ANC < 1.000 o PLT < 50.000",
                restart="ANC ≥ 1.000 y PLT ≥ 75.000",
                dose_change="Reducir (100 → 80 → 60 mg)"
            )
        return cont()

    # BELANTAMAB
    if drug.name == "Belantamab":
        if plt < 25 or anc < 0.5:
            return suspend(
                reason="PLT < 25.000 o ANC < 500",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Reducir dosis o espaciar intervalos",
                notes="Ajustes mayormente por toxicidad ocular"
            )
        return cont()

    # =========================
    # Bispecíficos
    # =========================
    if drug.class_type == "BISPECIFIC" or drug.name in ["Teclistamab", "Elranatamab", "Talquetamab"]:
        if anc < 0.5 or plt < 25:
            return suspend(
                reason="ANC < 500 o PLT < 25.000",
                restart="ANC ≥ 1.000 y PLT ≥ 50.000",
                dose_change="Misma dosis (no reducir; solo delay/restart)",
                notes="Considerar soporte (G-CSF/plaquetas) según clínica"
            )
        return cont()

    # =========================
    # Default conservador
    # =========================
    if anc < 0.5 or plt < 25:
        return suspend(
            reason="Citopenia severa",
            restart="ANC ≥ 1.000 y PLT ≥ 50.000"
        )

    return cont()

