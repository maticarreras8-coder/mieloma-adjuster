import math

def body_surface_area(weight_kg: float, height_cm: float) -> float:
    """Mosteller BSA (m^2)."""
    return math.sqrt((weight_kg * height_cm) / 3600)

def creatinine_clearance(age: int, weight_kg: float, creatinine_mg_dl: float, female: bool = False) -> float:
    """Cockcroft–Gault creatinine clearance (mL/min)."""
    crcl = ((140 - age) * weight_kg) / (72 * creatinine_mg_dl)
    if female:
        crcl *= 0.85
    return crcl
import math

def body_surface_area_m2(height_cm: float, weight_kg: float) -> float:
    """
    Mosteller BSA (m²): sqrt((height_cm * weight_kg) / 3600)
    """
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("Altura y peso deben ser > 0")
    return math.sqrt((height_cm * weight_kg) / 3600.0)

