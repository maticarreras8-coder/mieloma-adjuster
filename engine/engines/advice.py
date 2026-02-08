def advice_engine(patient, drug):
    """
    Adds clinical advice/checklist (non-blocking).
    Returns a list of strings (bullets) grouped later in the output.
    """

    advice = []

    # IMiDs
    if drug.class_type == "IMiD":
        advice.append("Tromboprofilaxis obligatoria (AAS / HBPM / DOAC según riesgo trombótico).")
        advice.append("Vigilar rash; suspender y reiniciar a dosis reducida si rash severo.")
        advice.append("Teratogenicidad: contraindicado en embarazo; asegurar prevención de embarazo según programa.")

        if getattr(patient, "surgery_major", False) or getattr(patient, "immobilized", False):
            advice.append("Cirugía/inmovilización: considerar pausa temporal del IMiD y reforzar tromboprofilaxis.")

    # Bortezomib
    if drug.name == "Bortezomib":
        advice.append("Profilaxis antiviral HSV/VZV obligatoria (riesgo herpes zóster).")
        advice.append("Si neuropatía: preferir vía SC y esquema semanal según tolerancia.")

    # Carfilzomib
    if drug.name == "Carfilzomib":
        advice.append("Evaluar riesgo cardiovascular (ICC/isquemia/FA/HTA) antes y durante tratamiento.")
        advice.append("Hidratación cuidadosa en pacientes frágiles (riesgo CV).")

    # Ixazomib
    if drug.name == "Ixazomib":
        advice.append("Evitar inductores potentes de CYP3A4 (interacciones).")
        advice.append("Vigilar rash y neuropatía; ajustar según tolerancia.")

    # Daratumumab
    if drug.name in ["Daratumumab", "Isatuximab"]:
        advice.append("Interfiere pruebas transfusionales: fenotipo eritrocitario previo (o genotipado) recomendado.")
        advice.append("Si infecciones respiratorias recurrentes: considerar IgEV.")

    # Selinexor
    if drug.name == "Selinexor":
        advice.append("Profilaxis antiemética obligatoria.")
        advice.append("Monitorear sodio y peso; reducción precoz si anorexia/pérdida de peso.")

    # Belantamab
    if drug.name == "Belantamab":
        advice.append("Evaluación oftalmológica previa a cada dosis (queratopatía).")
        advice.append("Evitar lentes de contacto.")
        advice.append("Ajustes suelen depender más de toxicidad ocular que de laboratorio.")

    # Bispecíficos
    if drug.class_type == "BISPECIFIC":
        advice.append("Profilaxis infecciosa obligatoria: PJP + HSV/VZV (según protocolo local).")
        advice.append("Considerar IgEV por hipogammaglobulinemia / infecciones recurrentes.")
        advice.append("CRS/ICANS: monitoreo estrecho; tocilizumab ± corticoides según grado.")

    # PACE
    if drug.name == "Cisplatino":
        advice.append("Altamente nefrotóxico: hidratación + corrección Mg/K obligatorios.")
        advice.append("Vigilar ototoxicidad y neuropatía.")
    if drug.name == "Doxorrubicina":
        advice.append("Cardiotoxicidad: evaluar FEVI según contexto; considerar dosis acumulada (450–500 mg/m² alto riesgo).")
    if drug.name == "Etoposido":
        advice.append("Hipotensión durante infusión: enlentecer perfusión si ocurre.")

    # Melphalan HD
    if drug.name == "Melfalan HD":
        advice.append("Reducción en IR por toxicidad sistémica/mucositis (no por clearance hematológico).")
        advice.append("No aplica ajuste hematológico (mieloablativo).")

    return advice

