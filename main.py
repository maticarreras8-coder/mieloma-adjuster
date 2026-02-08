from engine.render import render_recommendation
from engine.engines.advice import advice_engine
from engine.patient import Patient
from engine.catalog import get_drug
from engine.engines.special import special_engine
from engine.engines.hepatic import hepatic_engine
from engine.engines.renal import renal_engine
from engine.engines.hematologic import hematologic_engine
from engine.priority import choose_action
from engine.recommendation import generate_recommendation
from utils.calculations import creatinine_clearance

TEST_CASE = "LEN_MANT"   # opciones: LEN_TTO, LEN_MANT

drug = get_drug("Belantamab")

patient = Patient(
    age=65,
    weight_kg=70,
    height_cm=170,
    creatinine_mg_dl=1.0,
    dialysis=False,
    ast_x_lsn=1.0,
    alt_x_lsn=1.0,
    bilirubin_x_lsn=1.0,
    bilirubin_mg_dl=0.0,
    anc=1.4,
    platelets=120,
    ocular_toxicity_grade=3,
    crs_grade=0,
    icans_grade=0,
    rash_grade=0,
    neuropathy_grade=0,
    fevi_drop=False,
    on_maintenance=False
)
   

# 3) Cálculos
crcl = creatinine_clearance(
    age=patient.age,
    weight_kg=patient.weight_kg,
    creatinine_mg_dl=patient.creatinine_mg_dl
)

# 4) Motores
results = {}
results["special"] = special_engine(patient, drug)
results["hepatic"] = hepatic_engine(patient, drug)
results["renal"] = renal_engine(patient, drug, crcl)
results["hematologic"] = hematologic_engine(patient, drug)

# 5) Prioridad + salida
final_action = choose_action(results)
advice = advice_engine(patient, drug)
recommendation = generate_recommendation(final_action, drug, advice=advice)

print(render_recommendation(recommendation))


