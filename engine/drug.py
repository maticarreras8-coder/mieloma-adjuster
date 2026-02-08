from dataclasses import dataclass
from typing import List

@dataclass
class Drug:
    name: str
    class_type: str
    dose_type: str          # "mg", "mg/m2", "fixed"
    dose_levels: List[float]
    adjust_renal: bool
    adjust_hepatic: bool
    adjust_hematologic: bool
    hard_stops: List[str]

