from dataclasses import dataclass
from typing import Optional

@dataclass
class Patient:
    # Identificación / antropometría
    age: int
    weight_kg: float
    height_cm: float

    # Renal
    creatinine_mg_dl: float
    dialysis: bool = False

    # Hepático (principal en ×LSN)
    ast_x_lsn: float = 1.0
    alt_x_lsn: float = 1.0
    bilirubin_x_lsn: float = 1.0

    # Hematológico (con defaults para evitar errores en tests)
    anc: float = 1.5
    platelets: float = 150

    # Contexto
    pregnant: bool = False
    frail: bool = False
    on_maintenance: bool = False

    # Eventos especiales
    infection_active: bool = False
    rash_grade: int = 0
    neuropathy_grade: int = 0
    crs_grade: int = 0
    icans_grade: int = 0
    fevi_drop: bool = False

    # Opcional PACE (BT en mg/dL)
    bilirubin_mg_dl: float = 0.0

    # Opcional Child-Pugh
    child_pugh: Optional[str] = None

    # Special additional flags / grades (v2)
    surgery_major: bool = False
    immobilized: bool = False

    infusion_reaction_grade: int = 0  # e.g., daratumumab IRR

    ocular_toxicity_grade: int = 0    # belantamab keratopathy proxy

    sodium_mmol_l: float = 135.0      # selinexor hyponatremia logic
    anorexia_or_weight_loss: bool = False

    dyspnea_grade: int = 0            # carfilzomib
    uncontrolled_htn: bool = False    # carfilzomib
    ischemia_or_hf: bool = False      # carfilzomib

    ototoxicity: bool = False         # cisplatin
    av_block_or_bradycardia: bool = False  # thalidomide

