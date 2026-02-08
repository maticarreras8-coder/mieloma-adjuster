def special_engine(patient, drug):
    # =========================
    # CARFILZOMIB: banderas rojas (override)
    # =========================
    if drug.name == "Carfilzomib":
        cr = getattr(patient, "creatinine_mg_dl", None)
        cr0 = getattr(patient, "baseline_creatinine_mg_dl", None)

        # 1) Creatinina actual >= 2 mg/dL
        if cr is not None and cr >= 2.0:
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": "Creatinina ≥ 2 mg/dL (Carfilzomib)",
                "restart": "Reiniciar cuando mejore y función renal esté estable; reevaluar IRA atribuible",
                "override": True,
            }

        # 2) Aumento >= 2 mg/dL sobre basal (si basal cargada)
        if cr is not None and cr0 is not None and cr >= (cr0 + 2.0):
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": f"Aumento de creatinina ≥ 2 mg/dL sobre basal (basal {cr0:.1f} → actual {cr:.1f})",
                "restart": "Reiniciar cuando vuelva cerca del basal y esté estable; reevaluar causalidad",
                "override": True,
            }

        # 3) HTA no controlada / evento CV / IC
        if getattr(patient, "carfilz_hypertension_uncontrolled", False):
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": "HTA no controlada (Carfilzomib)",
                "restart": "Reiniciar tras control tensional",
                "override": True,
            }

        if getattr(patient, "carfilz_new_cardiac_event", False):
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": "Evento cardíaco nuevo (Carfilzomib)",
                "restart": "Reiniciar tras estabilización y reevaluación cardiológica",
                "override": True,
            }

        if getattr(patient, "carfilz_heart_failure", False):
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": "Insuficiencia cardíaca / FEVI comprometida (Carfilzomib)",
                "restart": "Reiniciar solo tras estabilización (cardiología)",
                "override": True,
            }

        # 4) Disnea
        dysp = int(getattr(patient, "carfilz_dyspnea_grade", 0) or 0)
        if dysp >= 3:
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": "Disnea G3–4 (Carfilzomib)",
                "restart": "Reiniciar tras mejoría y reevaluación",
                "override": True,
            }
        if dysp == 2:
            return {
                "action": "suspend",
                "severity": "moderate",
                "reason": "Disnea G2 (Carfilzomib) – pausar y reevaluar",
                "restart": "Reiniciar tras mejoría y evaluación clínica",
                "override": True,
            }

        # CARFILZOMIB: deterioro renal clínicamente relevante
    if drug.name == "Carfilzomib":
        # Regla práctica solicitada: creatinina >= 2 mg/dL → HOLD
        if getattr(patient, "creatinine_mg_dl", 0) >= 2.0:
            return {
                "action": "suspend",
                "severity": "critical",
                "reason": "Creatinina ≥ 2 mg/dL (deterioro renal clínicamente relevante)",
                "restart": "Reiniciar cuando creatinina < 2 mg/dL y función renal estable (evaluar causa / IRA atribuible)",
                "override": True,
                "notes": "Evaluar IRA atribuible a carfilzomib; optimizar hidratación en forma cuidadosa, descartar sepsis/TLS/nefrotóxicos."
            }

    """
    Special adjustments engine (v2).
    Returns ONLY when it changes conduct (stop/suspend/avoid) and should override.
    It does NOT return prophylaxis-only recommendations to avoid hijacking priority.
    """

    def stop(reason):
        return {"action": "stop", "severity": "critical", "reason": reason, "override": True}

    def avoid(reason):
        return {"action": "avoid", "severity": "critical", "reason": reason, "override": True}

    def suspend(reason, restart=None, notes=None, override=True):
        out = {"action": "suspend", "severity": "critical", "reason": reason, "override": override}
        if restart:
            out["restart"] = restart
        if notes:
            out["notes"] = notes
        return out

    # ==========
    # Hard stops
    # ==========
    if getattr(patient, "pregnant", False) and ("pregnancy" in getattr(drug, "hard_stops", [])):
        return avoid("Embarazo (contraindicación absoluta)")

    # IMiDs – SJS/TEN style flag using rash grade 4 as proxy
    if drug.class_type == "IMiD":
        if getattr(patient, "rash_grade", 0) >= 4:
            return stop("Rash severo tipo SJS/TEN (suspensión definitiva)")
        # Rash G3: suspender y reiniciar a dosis menor
        if getattr(patient, "rash_grade", 0) >= 3:
            return suspend(
                reason=f"Rash G{patient.rash_grade}",
                restart="Reiniciar cuando resuelva, a dosis reducida"
            )
        # Cirugía mayor / inmovilización: suspender temporalmente
        if getattr(patient, "surgery_major", False) or getattr(patient, "immobilized", False):
            return suspend(
                reason="Cirugía mayor / inmovilización (riesgo trombótico aumentado)",
                restart="Reiniciar cuando deambule/posoperatorio estable",
                notes="Tromboprofilaxis obligatoria según riesgo",
                override=False  # no debería pisar un ajuste de dosis; es “pausa temporal”
            )

    # ==========
    # Talidomida
    # ==========
    if drug.name == "Talidomida":
        if getattr(patient, "neuropathy_grade", 0) >= 3:
            return stop(f"Neuropatía G{patient.neuropathy_grade} (suspensión definitiva)")
        if getattr(patient, "av_block_or_bradycardia", False):
            return stop("Bradicardia / bloqueo AV (suspender)")

    # ==========
    # Bortezomib – neuropatía / zoster se maneja aparte (profilaxis), acá solo conducta
    # ==========
    if drug.name == "Bortezomib":
        if getattr(patient, "neuropathy_grade", 0) >= 4:
            return stop("Neuropatía G4 (suspensión definitiva)")
        if getattr(patient, "neuropathy_grade", 0) >= 3:
            return suspend(
                reason="Neuropatía G3",
                restart="Reiniciar cuando mejore a ≤G1 (considerar 0,7 mg/m² y esquema semanal SC)",
                notes="Si G1 con dolor/G2: preferir semanal SC o reducir dosis",
                override=False
            )

    # ==========
    # Carfilzomib – CV/HTA/disnea
    # ==========
    if drug.name == "Carfilzomib":
        if getattr(patient, "ischemia_or_hf", False):
            return stop("Toxicidad cardiovascular (isquemia/IC/FA no controlada) – suspender")
        if getattr(patient, "uncontrolled_htn", False):
            return suspend("HTA no controlada – suspender hasta control", restart="Reiniciar tras control tensional", override=False)
        if getattr(patient, "dyspnea_grade", 0) >= 3:
            return suspend("Disnea G3–4 – suspender y reevaluar", restart="Reiniciar si se resuelve y se descarta causa cardiopulmonar", override=False)

    # ==========
    # Ixazomib – rash/neuropatía
    # ==========
    if drug.name == "Ixazomib":
        if getattr(patient, "rash_grade", 0) >= 3:
            return suspend("Rash G3 (ixazomib) – suspender y reiniciar con reducción", restart="Reiniciar tras resolución, a dosis reducida", override=False)
        if getattr(patient, "neuropathy_grade", 0) >= 3:
            return suspend("Neuropatía G2–3 (ixazomib) – reducir/pausar", restart="Reiniciar a dosis reducida si mejora", override=False)

    # ==========
    # Ciclofosfamida – cistitis hemorrágica (flag como infection_active? mejor flag futuro)
    # ==========
    # Si querés lo agregamos como patient.hemorrhagic_cystitis en v3.

    # ==========
    # Daratumumab – reacción infusional
    # ==========
    if drug.name == "Daratumumab":
        if getattr(patient, "infusion_reaction_grade", 0) >= 3:
            return stop("Reacción infusional G3–4 (suspensión)")
        if getattr(patient, "infusion_reaction_grade", 0) >= 1:
            return suspend(
                reason=f"Reacción infusional G{patient.infusion_reaction_grade} – pausar/reiniciar más lento",
                restart="Reiniciar a menor velocidad cuando resuelva",
                override=False
            )

    # ==========
    # Selinexor – hiponatremia / anorexia-pérdida de peso
    # ==========
    if drug.name == "Selinexor":
        if getattr(patient, "sodium_mmol_l", 135.0) < 130:
            return suspend(
                reason="Hiponatremia (Na < 130) – suspender",
                restart="Reiniciar tras corrección con reducción de dosis",
                override=True
            )
        if getattr(patient, "anorexia_or_weight_loss", False):
            # No debe pisar otros ajustes; es sugerencia de reducción temprana
            return suspend(
                reason="Anorexia / pérdida de peso – considerar reducción precoz",
                restart="Continuar/reiniciar con reducción según tolerancia",
                override=False
            )

    # ==========
    # Belantamab – ocular
    # ==========
    if drug.name == "Belantamab":
        if getattr(patient, "ocular_toxicity_grade", 0) >= 4:
            return stop("Toxicidad ocular G4 (suspensión definitiva)")
        if getattr(patient, "ocular_toxicity_grade", 0) >= 3:
            return suspend("Toxicidad ocular G3 – suspender hasta mejoría", restart="Reiniciar cuando mejore, considerar espaciar", override=True)
        if getattr(patient, "ocular_toxicity_grade", 0) >= 2:
            return suspend("Toxicidad ocular G2 – diferir dosis", restart="Reiniciar tras evaluación oftalmológica", override=False)

    # ==========
    # Bispecíficos – CRS/ICANS
    # ==========
    if drug.class_type == "BISPECIFIC":
        if getattr(patient, "icans_grade", 0) >= 2:
            return suspend(
                reason=f"ICANS G{patient.icans_grade}",
                restart="Reiniciar tras resolución según esquema del fármaco",
                override=True
            )
        if getattr(patient, "crs_grade", 0) >= 3:
            return suspend(
                reason=f"CRS G{patient.crs_grade} (UTI)",
                restart="Reiniciar tras resolución según esquema del fármaco",
                override=True
            )
        if getattr(patient, "crs_grade", 0) == 2:
            return suspend(
                reason="CRS G2 (tocilizumab ± corticoides)",
                restart="Reiniciar tras resolución según esquema del fármaco",
                override=True
            )

    # ==========
    # PACE – Cisplatino: ototoxicidad / neuropatía severa
    # ==========
    if drug.name == "Cisplatino":
        if getattr(patient, "ototoxicity", False):
            return stop("Ototoxicidad – suspensión definitiva")
        if getattr(patient, "neuropathy_grade", 0) >= 3:
            return stop(f"Neuropatía severa G{patient.neuropathy_grade} – suspensión")

    return None

