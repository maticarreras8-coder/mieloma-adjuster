from engine.drug import Drug

# --- Catálogo maestro (v1) ---
# Nota: dose_levels se usan para escalones (-1 nivel). Si no aplica, [].

CATALOG = {
    # IMiDs
    "Lenalidomida": Drug(
        name="Lenalidomida",
        class_type="IMiD",
        dose_type="mg",
        dose_levels=[25, 15, 10, 5],
        adjust_renal=True,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=["pregnancy", "SJS"]
    ),
    "Pomalidomida": Drug(
        name="Pomalidomida",
        class_type="IMiD",
        dose_type="mg",
        dose_levels=[4, 3, 2, 1],
        adjust_renal=False,     # salvo diálisis (lo manejamos en renal_engine)
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=["pregnancy", "SJS"]
    ),
    "Talidomida": Drug(
        name="Talidomida",
        class_type="IMiD",
        dose_type="mg",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=["pregnancy", "SJS"]
    ),

    # Proteasoma
    "Bortezomib": Drug(
        name="Bortezomib",
        class_type="PI",
        dose_type="mg/m2",
        dose_levels=[1.3, 1.0, 0.7],
        adjust_renal=False,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),
       
         "Carfilzomib": Drug(
        name="Carfilzomib",
        class_type="PI",
        dose_type="mg/m2",
        dose_levels=[70, 56, 45, 36, 27],
        adjust_renal=False,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),
  

    "Ixazomib": Drug(
        name="Ixazomib",
        class_type="PI",
        dose_type="mg",
        dose_levels=[4.0, 3.0, 2.3],
        adjust_renal=True,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),

    # Alquilantes / otros
    "Ciclofosfamida": Drug(
        name="Ciclofosfamida",
        class_type="ALKYLATOR",
        dose_type="mg/m2",
        dose_levels=[],
        adjust_renal=True,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),
    "Melfalan oral": Drug(
        name="Melfalan oral",
        class_type="ALKYLATOR",
        dose_type="mg",
        dose_levels=[],
        adjust_renal=True,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),

    # mAbs / nuevas
    "Daratumumab": Drug(
        name="Daratumumab",
        class_type="MAB",
        dose_type="fixed",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=False,
        adjust_hematologic=True,
        hard_stops=[]
    ),
        "Isatuximab": Drug(
        name="Isatuximab",
        class_type="mAb",   # anti-CD38
        dose_type="mg",     # lo usamos como placeholder; el esquema real es mg/kg IV
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),

    "Selinexor": Drug(
        name="Selinexor",
        class_type="XPO1",
        dose_type="mg",
        dose_levels=[100, 80, 60],
        adjust_renal=False,   # cautela <15 lo manejamos en renal_engine
        adjust_hepatic=True,
        adjust_hematologic=True,
        hard_stops=[]
    ),
    "Belantamab": Drug(
        name="Belantamab",
        class_type="ADC",
        dose_type="mg/kg",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=False,
        adjust_hematologic=True,
        hard_stops=[]
    ),

    # Bispecíficos (misma lógica)
    "Teclistamab": Drug(
        name="Teclistamab",
        class_type="BISPECIFIC",
        dose_type="fixed",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=False,
        adjust_hematologic=True,
        hard_stops=[]
    ),
    "Elranatamab": Drug(
        name="Elranatamab",
        class_type="BISPECIFIC",
        dose_type="fixed",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=False,
        adjust_hematologic=True,
        hard_stops=[]
    ),
    "Talquetamab": Drug(
        name="Talquetamab",
        class_type="BISPECIFIC",
        dose_type="fixed",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=False,
        adjust_hematologic=True,
        hard_stops=[]
    ),

    # PACE drugs
    "Cisplatino": Drug(
        name="Cisplatino",
        class_type="PACE",
        dose_type="mg/m2",
        dose_levels=[],
        adjust_renal=True,
        adjust_hepatic=False,
        adjust_hematologic=False,
        hard_stops=[]
    ),
    "Doxorrubicina": Drug(
        name="Doxorrubicina",
        class_type="PACE",
        dose_type="mg/m2",
        dose_levels=[],
        adjust_renal=False,
        adjust_hepatic=True,
        adjust_hematologic=False,
        hard_stops=[]
    ),
    "Etoposido": Drug(
        name="Etoposido",
        class_type="PACE",
        dose_type="mg/m2",
        dose_levels=[],
        adjust_renal=True,
        adjust_hepatic=True,
        adjust_hematologic=False,
        hard_stops=[]
    ),

    # TAMO (Melphalan HD) como "régimen/acto"
    "Melfalan HD": Drug(
        name="Melfalan HD",
        class_type="TAMO",
        dose_type="mg/m2",
        dose_levels=[200, 140],
        adjust_renal=True,
        adjust_hepatic=False,
        adjust_hematologic=False,  # mieloablativo
        hard_stops=[]
    ),
}

def get_drug(name: str) -> Drug:
    if name not in CATALOG:
        raise ValueError(f"Droga no encontrada en catálogo: {name}")
    return CATALOG[name]

