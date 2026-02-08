import streamlit as st

if "show_refs" not in st.session_state:
    st.session_state.show_refs = False

if "lang" not in st.session_state:
    st.session_state.lang = "ES"

T = {
    "ES": {
        "generate": "🧠 Generar recomendación",
        "export": "📄 Exportar PDF HB",
        "download": "⬇️ Descargar PDF",
        "refs": "📚 Referencias",
        "clear": "🧹 Limpiar",
        "home": "🏠 Inicio",
        "lang": "🌐 ES/EN",
        "app_title": "Ajuste de Drogas – Mieloma Múltiple",
        "app_sub": "Hospital Británico · Dr. Matías Carreras",
        "section_drug": "Droga",
        "section_patient": "Paciente",
        "section_labs": "Laboratorio",
        "section_dose": "Dosis planificada",
        "section_special": "Ajustes especiales",
        "section_rec": "Recomendación",

    },
    "EN": {
        "generate": "🧠 Generate recommendation",
        "export": "📄 Export HB PDF",
        "download": "⬇️ Download PDF",
        "refs": "📚 References",
        "clear": "🧹 Clear",
        "home": "🏠 Home",
        "lang": "🌐 ES/EN",
        "app_title": "Drug Adjustment – Multiple Myeloma",
        "app_sub": "Hospital Británico · Dr. Matías Carreras",
        "section_drug": "Drug",
        "section_patient": "Patient",
        "section_labs": "Laboratory",
        "section_dose": "Planned dose",
        "section_special": "Special adjustments",
        "section_rec": "Recommendation",

    }
}

def t(key: str) -> str:
    return T.get(st.session_state.lang, T["ES"]).get(key, key)

from engine.catalog import CATALOG, get_drug
from engine.patient import Patient
from engine.engines.hematologic import hematologic_engine
from engine.engines.renal import renal_engine
from engine.engines.hepatic import hepatic_engine
from engine.engines.special import special_engine
from engine.engines.advice import advice_engine
from engine.priority import choose_action
from engine.recommendation import generate_recommendation
from engine.render import render_recommendation
from utils.calculations import creatinine_clearance, body_surface_area_m2
from export.pdf_hb import generate_pdf_hb
from pdf_hb import export_pdf_hb
import os


# -------------------------
# 🎨 Estética HB
# -------------------------
HB_RED = "#B11226"
HB_BLUE = "#003A8F"
HB_LIGHT = "#F5F7FB"

st.set_page_config(page_title="Mieloma Adjuster · HB", layout="wide")
# --- Plantilla HB: barra superior ---

if "show_refs" not in st.session_state:
    st.session_state.show_refs = False

c1, c2, c3, c4 = st.columns([1, 1, 1, 1])

with c1:
    st.button(t("home"), key="btn_home")

with c2:
    if st.button(t("clear"), key="btn_clear"):
        keep = {"lang", "show_refs"}
        for k in list(st.session_state.keys()):
            if k not in keep:
                del st.session_state[k]
        st.rerun()

with c3:
    if st.button(t("refs"), key="btn_refs"):
        st.session_state.show_refs = not st.session_state.show_refs

with c4:
    if st.button(t("lang"), key="btn_lang"):
        st.session_state.lang = "EN" if st.session_state.lang == "ES" else "ES"
        st.rerun()


T = {
    "ES": {"generate": "🧠 Generar recomendación", "export": "📄 Exportar PDF HB"},
    "EN": {"generate": "🧠 Generate recommendation", "export": "📄 Export HB PDF"},
}

st.markdown(
    """
<style>
.stApp { background: #F6F8FB; }

/* Header */
.hb-header {
  background: linear-gradient(90deg, #0B3B8C, #B61D2B);
  padding: 18px 22px;
  border-radius: 16px;
  color: white;
  box-shadow: 0 6px 18px rgba(0,0,0,0.08);
  margin-bottom: 18px;
}

.hb-title {
  font-size: 26px;
  font-weight: 800;
  margin: 0;
}

.hb-sub {
  font-size: 13px;
  opacity: 0.92;
  margin-top: 6px;
}

/* Cards */
.hb-card {
  background: white;
  padding: 16px 16px;
  border-radius: 16px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.06);
  border: 1px solid rgba(0,0,0,0.05);
  margin-bottom: 14px;
}
</style>
""",
    unsafe_allow_html=True
)
# =========================
# HB HEADER (título visible)
# =========================
st.markdown(
    """
<div class="hb-header">
  <div class="hb-title">Ajuste de Drogas – Mieloma Múltiple</div>
  <div class="hb-sub">Hospital Británico · Dr. Matías Carreras</div>
</div>
""",
    unsafe_allow_html=True
)

st.markdown(
    """
<style>
.stButton > button {
  background: #0B3B8C;
  border: 0;
  padding: 10px 14px;
  border-radius: 12px;
  color: white;
  font-weight: 700;
}
.stButton > button:hover {
  background: #B61D2B;
}
</style>
""",
    unsafe_allow_html=True
)

st.markdown(
    f"""
<div class="hb-header">
  <div class="hb-sub">Hospital Británico · Dr. Matías Carreras</div>
</div>
""",
    unsafe_allow_html=True
)

# -------------------------
# Helpers UI
# -------------------------
def show_if(condition, fn):
    if condition:
        return fn()
    return None


def dose_input_for_drug(drug_name: str, dose_type: str):
    """
    Devuelve planned_dose (float|None) según dose_type.
    """
    if dose_type == "mg/m2":
        return st.number_input(f"Dosis planificada ({drug_name}) (mg/m²)", min_value=0.0, value=0.0, step=0.1)
    if dose_type == "mg/kg":
        return st.number_input(f"Dosis planificada ({drug_name}) (mg/kg)", min_value=0.0, value=0.0, step=0.1)
    if dose_type == "mg":
        return st.number_input(f"Dosis planificada ({drug_name}) (mg)", min_value=0.0, value=0.0, step=1.0)
    # fallback
    return st.number_input(f"Dosis planificada ({drug_name}) (unidades)", min_value=0.0, value=0.0, step=0.1)


# -------------------------
# Selección de droga
# -------------------------
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown('<div class="hb-card">', unsafe_allow_html=True)
    st.subheader("Droga")
    drug_name = st.selectbox("Seleccionar", sorted(CATALOG.keys()))
    drug = get_drug(drug_name)
    st.caption(f"Clase: {drug.class_type} · Unidad: {drug.dose_type}")
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Formulario paciente / labs / especiales / dosis
# -------------------------
with col_left:
    st.markdown('<div class="hb-card">', unsafe_allow_html=True)
    st.subheader("Paciente")

    patient_id = st.text_input("ID paciente (opcional)")
    age = st.number_input("Edad (años)", 18, 100, 65)
    weight = st.number_input("Peso (kg)", 30.0, 200.0, 70.0)
    height_cm = st.number_input("Talla (cm)", 120.0, 220.0, 170.0)
    creatinine = st.number_input("Creatinina (mg/dL)", 0.3, 10.0, 1.0)
    dialysis = st.checkbox("Diálisis")

    bsa = body_surface_area_m2(height_cm, weight)
    crcl = creatinine_clearance(age, weight, creatinine)

    st.markdown(f"<div class='small-muted'>BSA (Mosteller): <b>{bsa:.2f} m²</b> · CrCl (CG): <b>{crcl:.1f} mL/min</b></div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with col_left:
    st.markdown('<div class="hb-card">', unsafe_allow_html=True)
    st.subheader("Laboratorio")
    anc = st.number_input("ANC / RAN (x10⁹/L)", 0.0, 10.0, 1.5, step=0.1)
    plt = st.number_input("Plaquetas (x10⁹/L)", 0.0, 500.0, 150.0, step=1.0)
    ast_x = st.number_input("AST (×LSN)", 0.0, 50.0, 1.0, step=0.1)
    alt_x = st.number_input("ALT (×LSN)", 0.0, 50.0, 1.0, step=0.1)
    bili_x = st.number_input("Bilirrubina total (×LSN)", 0.0, 50.0, 1.0, step=0.1)

    # PACE: bilirrubina mg/dL para doxo/etop (tu tabla)
    bili_mg_dl = 0.0
    if drug.name in ["Doxorrubicina", "Etoposido"]:
        bili_mg_dl = st.number_input("Bilirrubina total (mg/dL) (PACE)", 0.0, 30.0, 1.0, step=0.1)

    st.markdown("</div>", unsafe_allow_html=True)

with col_left:
    st.markdown('<div class="hb-card">', unsafe_allow_html=True)
    st.subheader("Ajustes especiales")
    planned_dose = None
    planned_total_mg = None

    # Para que la recomendación sea fidedigna: si hay dose_levels o mg/m2/mg/kg, pedimos dosis
    need_planned = (getattr(drug, "dose_levels", None) not in [None, []]) or (drug.dose_type in ["mg/m2", "mg/kg"])
    if need_planned:
        planned_dose = dose_input_for_drug(drug.name, drug.dose_type)
        if planned_dose == 0.0:
            planned_dose = None

        if planned_dose is not None:
            if drug.dose_type == "mg/m2":
                planned_total_mg = planned_dose * bsa
                st.caption(f"Total estimado: {planned_total_mg:.1f} mg")
            elif drug.dose_type == "mg/kg":
                planned_total_mg = planned_dose * weight
                st.caption(f"Total estimado: {planned_total_mg:.1f} mg")
            else:
                st.caption("Total estimado: (no aplica)")

    else:
        st.caption("No requiere dosis planificada para la lógica actual.")

    st.markdown("</div>", unsafe_allow_html=True)

with col_left:
    st.markdown('<div class="hb-card">', unsafe_allow_html=True)

    # Lenalidomida: escenario
    on_maint = False
    if drug.name == "Lenalidomida":
        on_maint = st.checkbox("Escenario: Mantenimiento")

    # Belantamab: ocular
    ocular_grade = 0
    if drug.name == "Belantamab":
        ocular_grade = st.select_slider("Toxicidad ocular (grado)", options=[0, 1, 2, 3, 4], value=0)

    # Selinexor: sodio
    sodium = 135.0
    if drug.name == "Selinexor":
        sodium = st.number_input("Sodio (mmol/L)", 110.0, 160.0, 135.0, step=1.0)

    # Bispecíficos: CRS/ICANS
    crs_grade = 0
    icans_grade = 0
    if drug.class_type == "BISPECIFIC":
        crs_grade = st.select_slider("CRS (grado)", options=[0, 1, 2, 3, 4], value=0)
        icans_grade = st.select_slider("ICANS (grado)", options=[0, 1, 2, 3, 4], value=0)

    # IMiDs/PI: rash/neuropatía (si lo querés como “override” inteligente)
    rash_grade = 0
    neuropathy_grade = 0
    if drug.name in ["Lenalidomida", "Pomalidomida", "Ixazomib"]:
        rash_grade = st.select_slider("Rash (grado)", options=[0, 1, 2, 3, 4], value=0)
    if drug.name in ["Bortezomib", "Ixazomib", "Cisplatino"]:
        neuropathy_grade = st.select_slider("Neuropatía (grado)", options=[0, 1, 2, 3, 4], value=0)

# --- Carfilzomib: banderas rojas (solo si corresponde) ---
carfilz_hypertension_uncontrolled = False
carfilz_new_cardiac_event = False
carfilz_hf = False
carfilz_dyspnea_grade = 0
baseline_creatinine = None

if drug.name == "Carfilzomib":
    st.markdown("**Carfilzomib – Banderas rojas**")
    carfilz_hypertension_uncontrolled = st.checkbox("HTA no controlada")
    carfilz_new_cardiac_event = st.checkbox("Evento cardíaco nuevo (isquemia/FA/angina)")
    carfilz_hf = st.checkbox("Insuficiencia cardíaca (clínica o FEVI ↓)")
    carfilz_dyspnea_grade = st.select_slider("Disnea (grado)", options=[0, 1, 2, 3, 4], value=0)

    baseline_creatinine = st.number_input("Creatinina basal (mg/dL) [opcional]", 0.0, 10.0, 0.0, step=0.1)
    if baseline_creatinine == 0.0:
        baseline_creatinine = None

    st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Generación recomendación
# -------------------------
with col_right:
    st.markdown('<div class="hb-card">', unsafe_allow_html=True)
    st.subheader("Recomendación")

    if st.button(t("generate"), key="btn_generate"):
        # 1) Construir Patient
        patient = Patient(
            age=int(age),
            weight_kg=float(weight),
            height_cm=float(height_cm),
            creatinine_mg_dl=float(creatinine),
            dialysis=bool(dialysis),

            anc=float(anc),
            platelets=float(plt),

            ast_x_lsn=float(ast_x),
            alt_x_lsn=float(alt_x),
            bilirubin_x_lsn=float(bili_x),
            bilirubin_mg_dl=float(bili_mg_dl),

            on_maintenance=bool(on_maint),

            ocular_toxicity_grade=int(ocular_grade),
            sodium_mmol_l=float(sodium),
            crs_grade=int(crs_grade),
            icans_grade=int(icans_grade),
            rash_grade=int(rash_grade),
            neuropathy_grade=int(neuropathy_grade),

            child_pugh=None,
        )

        # Flags especiales (Carfilzomib / creatinina basal)
        setattr(patient, "baseline_creatinine_mg_dl", baseline_creatinine)
        setattr(patient, "carfilz_hypertension_uncontrolled", carfilz_hypertension_uncontrolled)
        setattr(patient, "carfilz_new_cardiac_event", carfilz_new_cardiac_event)
        setattr(patient, "carfilz_heart_failure", carfilz_hf)
        setattr(patient, "carfilz_dyspnea_grade", int(carfilz_dyspnea_grade))

        # 2) Cálculos
        bsa = body_surface_area_m2(float(height_cm), float(weight))
        crcl = creatinine_clearance(age=int(age), weight_kg=float(weight), creatinine_mg_dl=float(creatinine))

        # 3) Motores
        results = {
            "special": special_engine(patient, drug),
            "hepatic": hepatic_engine(patient, drug),
            "renal": renal_engine(patient, drug, crcl),
            "hematologic": hematologic_engine(patient, drug),
        }

        # 4) Acción final
        final_action = choose_action(results)

        # escenario lenalidomida (solo etiqueta)
        if drug.name == "Lenalidomida":
            final_action["scenario"] = "Mantenimiento" if bool(on_maint) else "Tratamiento/Recaída"

        # 5) Advice + construir rec
        advice = advice_engine(patient, drug)

        rec = {
            "drug": drug.name,
            "recommendation": final_action.get("action", "continue"),
            "details": final_action,
            "advice": advice,
        }

        # 6) Guardar en session_state (clave para PDF y persistencia)
        st.session_state["last_rec"] = rec
        st.session_state["last_patient_id"] = patient_id
        st.session_state["last_drug_name"] = drug.name
        st.session_state["last_bsa"] = bsa
        st.session_state["last_crcl"] = crcl

        # 7) Mostrar
        st.success("Recomendación generada")
        st.code(render_recommendation(rec), language="text")


        # --- Inyectar flags especiales SIN tocar el dataclass Patient ---
        setattr(patient, "baseline_creatinine_mg_dl", baseline_creatinine)
        setattr(patient, "carfilz_hypertension_uncontrolled", carfilz_hypertension_uncontrolled)
        setattr(patient, "carfilz_new_cardiac_event", carfilz_new_cardiac_event)
        setattr(patient, "carfilz_heart_failure", carfilz_hf)
        setattr(patient, "carfilz_dyspnea_grade", int(carfilz_dyspnea_grade))

        # Motores
        results = {
            "special": special_engine(patient, drug),
            "hepatic": hepatic_engine(patient, drug),
            "renal": renal_engine(patient, drug, crcl),
            "hematologic": hematologic_engine(patient, drug),
        }

        final_action = choose_action(results)
        rec = {
            "drug": drug.name,
            "recommendation": final_action.get("action", "continue"),
            "details": final_action,
            "advice": advice,
        }

        st.session_state["last_rec"] = rec
        st.session_state["last_patient_id"] = patient_id
        st.session_state["last_drug_name"] = drug.name

        # escenario lenalidomida
        if drug.name == "Lenalidomida":
            final_action["scenario"] = "Mantenimiento" if on_maint else "Tratamiento/Recaída"

        # dosis/levels para render (reducción 1 nivel + mg totales)
        if planned_dose is not None:
            final_action["current_dose"] = planned_dose
            final_action["dose_levels"] = getattr(drug, "dose_levels", None)
            final_action["dose_unit"] = "mg/m²" if drug.dose_type == "mg/m2" else ("mg/kg" if drug.dose_type == "mg/kg" else "mg")
            final_action["bsa"] = bsa

        advice = advice_engine(patient, drug)

        # Recommendation dict final
        rec = generate_recommendation(final_action, drug, advice=advice)

        st.code(render_recommendation(rec), language="text")

    # -------------------------
    # PDF (solo si ya hay recomendación)
    # -------------------------
    if "last_rec" not in st.session_state:
        st.info("Primero generá una recomendación para habilitar el PDF.")
    else:
        if st.button("📄 Exportar PDF HB", key="btn_export"):
            os.makedirs("outputs", exist_ok=True)
            pdf_path = os.path.join("outputs", "ajuste_mieloma_HB.pdf")

            # Usamos lo último generado
            last_rec = st.session_state["last_rec"]

            data = {
                "Droga": drug.name,
                "Edad": f"{age} años",
                "Peso": f"{weight} kg",
                "Talla": f"{height_cm} cm",
                "BSA": f"{bsa:.2f} m²",
                "CrCl": f"{crcl:.1f} mL/min",
                "Creatinina": f"{creatinine} mg/dL",
                "AST": f"{ast_x} ×LSN",
                "ALT": f"{alt_x} ×LSN",
                "Bilirrubina": f"{bili_x} ×LSN",
                "ANC": f"{anc} x10^9/L",
                "Plaquetas": f"{plt} x10^9/L",
            }

            export_pdf_hb(
                output_path=pdf_path,
                patient_id=patient_id,
                header_title="Ajuste de Drogas – Mieloma Múltiple",
                data=data,
                recommendation_text=render_recommendation(last_rec),
                logo_path="assets/hb_logo.jpg",
            )

            with open(pdf_path, "rb") as f:
                st.download_button(
                    "⬇️ Descargar PDF",
                    f,
                    file_name="ajuste_mieloma_HB.pdf",
                    mime="application/pdf",
                    key="btn_download_pdf",
                )

