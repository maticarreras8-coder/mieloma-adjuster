from engine.patient import Patient
from engine.catalog import CATALOG, get_drug
from engine.engines.hematologic import hematologic_engine
from engine.engines.renal import renal_engine
from engine.engines.hepatic import hepatic_engine
from engine.engines.special import special_engine
from utils.calculations import creatinine_clearance


def dummy_patient():
    return Patient(
        age=60,
        weight_kg=70,
        height_cm=170,
        creatinine_mg_dl=1.0,
        dialysis=False,
        ast_x_lsn=1.0,
        alt_x_lsn=1.0,
        bilirubin_x_lsn=1.0,
        bilirubin_mg_dl=1.0,
        anc=1.5,
        platelets=150,
        crs_grade=0,
        icans_grade=0,
        rash_grade=0,
        neuropathy_grade=0,
        ocular_toxicity_grade=0,
        sodium_mmol_l=135.0,
        on_maintenance=False,
        child_pugh=None,
    )


def main():
    p = dummy_patient()
    crcl = creatinine_clearance(age=p.age, weight_kg=p.weight_kg, creatinine_mg_dl=p.creatinine_mg_dl)

    problems = []

    for name in sorted(CATALOG.keys()):
        d = get_drug(name)

        hema = hematologic_engine(p, d)
        renal = renal_engine(p, d, crcl)
        hep = hepatic_engine(p, d)
        spec = special_engine(p, d)

        if getattr(d, "adjust_hematologic", False) and hema is None:
            problems.append((name, "hematologic", "adjust_hematologic=True pero engine devuelve None"))
        if getattr(d, "adjust_renal", False) and renal is None:
            problems.append((name, "renal", "adjust_renal=True pero engine devuelve None"))
        if getattr(d, "adjust_hepatic", False) and hep is None:
            problems.append((name, "hepatic", "adjust_hepatic=True pero engine devuelve None"))

        # special no es obligatorio (depende de flags), no lo auditamos como missing

    if not problems:
        print("✅ AUDIT OK: no hay drogas marcadas para ajuste sin motor.")
        return

    print("⚠️ AUDIT: faltan reglas/soporte en motores:")
    for drug, axis, msg in problems:
        print(f"- {drug}: {axis} → {msg}")


if __name__ == "__main__":
    main()

