from engine.patient import Patient
from engine.catalog import CATALOG, get_drug
from engine.engines.special import special_engine
from engine.engines.hepatic import hepatic_engine
from engine.engines.renal import renal_engine
from engine.engines.hematologic import hematologic_engine
from engine.engines.advice import advice_engine
from engine.priority import choose_action
from engine.recommendation import generate_recommendation
from engine.render import render_recommendation
from utils.calculations import creatinine_clearance, body_surface_area_m2


def ask_float(prompt: str, default: float | None = None) -> float | None:
    while True:
        raw = input(f"{prompt}" + (f" [{default}]" if default is not None else "") + ": ").strip()
        if raw == "":
            return default
        try:
            return float(raw.replace(",", "."))
        except ValueError:
            print("⚠️ Ingresá un número válido.")


def ask_int(prompt: str, default: int | None = None) -> int:
    while True:
        raw = input(f"{prompt}" + (f" [{default}]" if default is not None else "") + ": ").strip()
        if raw == "" and default is not None:
            return int(default)
        try:
            return int(raw)
        except ValueError:
            print("⚠️ Ingresá un entero válido.")


def ask_bool(prompt: str, default: bool = False) -> bool:
    d = "y" if default else "n"
    raw = input(f"{prompt} (y/n) [{d}]: ").strip().lower()
    if raw == "":
        return default
    return raw in ["y", "yes", "s", "si", "sí"]


def choose_drug() -> str:
    names = sorted(CATALOG.keys())
    print("\nDROGAS DISPONIBLES:")
    for i, n in enumerate(names, 1):
        print(f"{i:>2}. {n}")
    idx = ask_int("\nElegí número de droga", 1)
    idx = max(1, min(idx, len(names)))
    return names[idx - 1]


def main():
    print("\n=== Mieloma Adjuster (CLI) ===\n")

    patient_id = input("ID paciente (texto libre) [opcional]: ").strip()

    drug_name = choose_drug()
    drug = get_drug(drug_name)

    # Datos base
    age = ask_int("Edad (años)", 65)
    weight = ask_float("Peso (kg)", 70)
    height = ask_float("Talla (cm) (si ponés 1.72 lo interpreto como metros)", 170)

    if weight is None:
        weight = 70.0
    if height is None:
        height = 170.0
    if height < 3:
        height = height * 100

    creat = ask_float("Creatinina (mg/dL)", 1.0)
    if creat is None:
        creat = 1.0
    dialysis = ask_bool("Diálisis", False)

    # Labs hepáticos (×LSN)
    ast_x = ask_float("AST (×LSN)", 1.0) or 1.0
    alt_x = ask_float("ALT (×LSN)", 1.0) or 1.0
    bt_x = ask_float("Bilirrubina total (×LSN)", 1.0) or 1.0

    # Opcional PACE (mg/dL)
    bt_mg = ask_float("Bilirrubina total (mg/dL) (solo si PACE)", 0.0)
    if bt_mg is None:
        bt_mg = 0.0

    # Hematología
    anc = ask_float("RAN / ANC (x10^9/L) (ej 1.0=1000/mm3)", 1.5)
    plt = ask_float("Plaquetas (x10^9/L) (ej 50=50.000/mm3)", 150)
    if anc is None:
        anc = 1.5
    if plt is None:
        plt = 150.0

    on_maint = ask_bool("Lenalidomida en mantenimiento", False) if drug.name == "Lenalidomida" else False

    # Special flags
    ocular = ask_int("Toxicidad ocular (Belantamab) grado 0–4", 0) if drug.name == "Belantamab" else 0
    sodium = ask_float("Sodio (mmol/L) (Selinexor)", 135.0) if drug.name == "Selinexor" else 135.0
    if sodium is None:
        sodium = 135.0

    crs = ask_int("CRS grado 0–4 (bispecíficos)", 0) if drug.class_type == "BISPECIFIC" else 0
    icans = ask_int("ICANS grado 0–4 (bispecíficos)", 0) if drug.class_type == "BISPECIFIC" else 0

    child_pugh = None
    if drug.name in ["Ixazomib", "Selinexor"]:
        raw = input("Child-Pugh (A/B/C) [vacío si no aplica]: ").strip().upper()
        if raw in ["A", "B", "C"]:
            child_pugh = raw

    # Crear paciente
    patient = Patient(
        age=age,
        weight_kg=float(weight),
        height_cm=float(height),
        creatinine_mg_dl=float(creat),
        dialysis=dialysis,
        ast_x_lsn=float(ast_x),
        alt_x_lsn=float(alt_x),
        bilirubin_x_lsn=float(bt_x),
        bilirubin_mg_dl=float(bt_mg),
        anc=float(anc),
        platelets=float(plt),
        on_maintenance=on_maint,
        ocular_toxicity_grade=ocular,
        sodium_mmol_l=float(sodium),
        crs_grade=crs,
        icans_grade=icans,
        child_pugh=child_pugh
    )

    # BSA + dosis total opcional
    bsa = body_surface_area_m2(patient.height_cm, patient.weight_kg)

    planned_dose = None
    planned_total_mg = None
    if drug.dose_type == "mg/m2":
        planned_dose = ask_float(f"Dosis planificada ({drug.name}) en mg/m² [opcional, Enter=saltear]", None)
        if planned_dose is not None:
            planned_total_mg = planned_dose * bsa

    elif drug.dose_type == "mg/kg":
        planned_dose = ask_float(f"Dosis planificada ({drug.name}) en mg/kg [opcional, Enter=saltear]", None)
        if planned_dose is not None:
            planned_total_mg = planned_dose * patient.weight_kg

    # Cálculos renales
    crcl = creatinine_clearance(age=patient.age, weight_kg=patient.weight_kg, creatinine_mg_dl=patient.creatinine_mg_dl)

    # Motores
    results = {
        "special": special_engine(patient, drug),
        "hepatic": hepatic_engine(patient, drug),
        "renal": renal_engine(patient, drug, crcl),
        "hematologic": hematologic_engine(patient, drug),
    }

    final_action = choose_action(results)
    # Escenario Lenalidomida
    if drug.name == "Lenalidomida":
        final_action["scenario"] = "Mantenimiento" if on_maint else "Tratamiento/Recaída"

    # Pasar info de dosis al renderer si el usuario cargó dosis planificada
    if planned_dose is not None:
        final_action["current_dose"] = planned_dose
        final_action["dose_levels"] = getattr(drug, "dose_levels", None)
        final_action["dose_unit"] = "mg/m²" if drug.dose_type == "mg/m2" else ("mg" if drug.dose_type == "mg" else "")
        final_action["bsa"] = bsa

    advice = advice_engine(patient, drug)
    rec = generate_recommendation(final_action, drug, advice=advice)

    # Output
    print("\n" + ("=" * 40))
    if patient_id:
        print(f"Paciente ID: {patient_id}")
    print(f"BSA (Mosteller): {bsa:.2f} m²")
    print(f"CrCl (Cockcroft-Gault): {crcl:.1f} mL/min")
    if planned_dose is not None and planned_total_mg is not None:
        print(f"Dosis planificada: {planned_dose} {drug.dose_type}  →  Total: {planned_total_mg:.1f} mg")
    print("=" * 40 + "\n")

    print(render_recommendation(rec))
    print("")


if __name__ == "__main__":
    main()

