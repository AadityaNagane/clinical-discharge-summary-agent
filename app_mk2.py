import os
import json
import difflib
import re
import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import streamlit as st
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator, model_validator

# ──────────────────────────────────────────────────────────────
# Page Configuration & Global Settings
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Clinical AI Suite",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Design Tokens ─────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Base ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, sans-serif;
    }

    /* ── Background & Surface ── */
    .stApp {
        background-color: #0f1117;
        color: #e2e8f0;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background-color: #161b27;
        border-right: 1px solid #1e2535;
    }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #94a3b8 !important;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #e2e8f0 !important;
    }

    /* ── Page title ── */
    h1 {
        font-size: 1.65rem !important;
        font-weight: 700 !important;
        color: #f1f5f9 !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.2rem !important;
    }
    h2 {
        font-size: 1.15rem !important;
        font-weight: 600 !important;
        color: #cbd5e1 !important;
        letter-spacing: -0.01em;
    }
    h3 {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        color: #94a3b8 !important;
        text-transform: uppercase;
        letter-spacing: 0.07em;
    }

    /* ── Divider ── */
    hr {
        border-color: #1e2535 !important;
        margin: 1rem 0 !important;
    }

    /* ── Metric cards ── */
    [data-testid="metric-container"] {
        background-color: #161b27;
        border: 1px solid #1e2535;
        border-radius: 8px;
        padding: 1rem 1.2rem !important;
    }
    [data-testid="metric-container"] label {
        color: #64748b !important;
        font-size: 0.7rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
    }
    [data-testid="metric-container"] [data-testid="metric-value"] {
        color: #f1f5f9 !important;
        font-size: 1.05rem !important;
        font-weight: 600;
    }

    /* ── Primary button ── */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1e40af 0%, #1d4ed8 100%);
        color: #ffffff !important;
        border: none;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.85rem;
        letter-spacing: 0.02em;
        padding: 0.55rem 1.4rem;
        transition: all 0.15s ease;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%);
        box-shadow: 0 0 0 2px rgba(59,130,246,0.35);
    }

    /* ── Secondary button ── */
    .stButton > button:not([kind="primary"]) {
        background-color: #1e2535;
        color: #94a3b8 !important;
        border: 1px solid #2d3748;
        border-radius: 6px;
        font-weight: 500;
        font-size: 0.82rem;
    }
    .stButton > button:not([kind="primary"]):hover {
        background-color: #252e40;
        color: #e2e8f0 !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #161b27;
        border-radius: 8px 8px 0 0;
        gap: 0;
        padding: 0 0.5rem;
        border-bottom: 1px solid #1e2535;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        color: #64748b !important;
        font-size: 0.8rem;
        font-weight: 500;
        padding: 0.65rem 1rem;
        border-bottom: 2px solid transparent;
        letter-spacing: 0.02em;
    }
    .stTabs [aria-selected="true"] {
        color: #60a5fa !important;
        border-bottom: 2px solid #3b82f6 !important;
        background-color: transparent !important;
    }
    .stTabs [data-baseweb="tab-panel"] {
        background-color: #161b27;
        border: 1px solid #1e2535;
        border-top: none;
        border-radius: 0 0 8px 8px;
        padding: 1.2rem 1.4rem;
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        background-color: #161b27 !important;
        border: 1px solid #1e2535 !important;
        border-radius: 6px !important;
        color: #94a3b8 !important;
        font-size: 0.82rem;
        font-weight: 500;
    }
    .streamlit-expanderContent {
        background-color: #0f1117 !important;
        border: 1px solid #1e2535 !important;
        border-top: none !important;
    }

    /* ── Code / pre ── */
    .stCode, pre, code {
        font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
        font-size: 0.78rem !important;
    }
    [data-testid="stCodeBlock"] {
        background-color: #0a0d14 !important;
        border: 1px solid #1e2535;
        border-radius: 6px;
    }

    /* ── Info / Warning / Success boxes ── */
    .stAlert {
        border-radius: 6px !important;
        font-size: 0.82rem;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border: 1px solid #1e2535;
        border-radius: 6px;
        overflow: hidden;
    }

    /* ── Text input ── */
    .stTextInput input {
        background-color: #161b27 !important;
        border: 1px solid #2d3748 !important;
        border-radius: 6px !important;
        color: #e2e8f0 !important;
        font-size: 0.85rem;
    }
    .stTextInput input:focus {
        border-color: #3b82f6 !important;
        box-shadow: 0 0 0 2px rgba(59,130,246,0.2) !important;
    }

    /* ── Selectbox ── */
    .stSelectbox [data-baseweb="select"] > div {
        background-color: #161b27 !important;
        border: 1px solid #2d3748 !important;
        border-radius: 6px !important;
    }

    /* ── Status widget ── */
    [data-testid="stStatusWidget"] {
        background-color: #161b27;
        border: 1px solid #1e2535;
        border-radius: 8px;
    }

    /* ── Patient header pill ── */
    .patient-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background-color: #1e2535;
        border: 1px solid #2d3748;
        border-radius: 20px;
        padding: 0.3rem 0.9rem;
        font-size: 0.78rem;
        color: #94a3b8;
        font-weight: 500;
        margin-bottom: 1rem;
    }
    .patient-pill strong {
        color: #e2e8f0;
    }

    /* ── Section label ── */
    .section-label {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #475569;
        margin-bottom: 0.5rem;
    }

    /* ── Summary text rendering ── */
    .summary-section-header {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #60a5fa;
        margin-top: 1.2rem;
        margin-bottom: 0.4rem;
        padding-bottom: 0.3rem;
        border-bottom: 1px solid #1e2535;
    }
    .summary-body {
        font-size: 0.84rem;
        color: #cbd5e1;
        line-height: 1.65;
        white-space: pre-wrap;
    }

    /* ── Verdict badge colours ── */
    .verdict-ok    { color: #4ade80; }
    .verdict-warn  { color: #facc15; }
    .verdict-error { color: #f87171; }

    /* ── Active rule banner ── */
    .rule-banner {
        background-color: #1e1a0a;
        border: 1px solid #92400e;
        border-radius: 6px;
        padding: 0.6rem 0.9rem;
        font-size: 0.78rem;
        color: #fcd34d;
        margin-bottom: 0.5rem;
    }

    /* ── Spacing tweaks ── */
    .stMarkdown p { margin-bottom: 0.4rem; }
    .stCaption { color: #475569 !important; font-size: 0.75rem !important; }

    /* ── Hide default streamlit footer/branding ── */
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────
# Global Constants
# ──────────────────────────────────────────────────────────────
API_URL  = "http://127.0.0.1:8080/v1/chat/completions"
DATA_DIR = "10k_synthea_covid19_csv"
MAX_STEPS = 10
RUN_TS    = datetime.now().strftime("%Y%m%d_%H%M%S")

os.makedirs("output_traces", exist_ok=True)

# ──────────────────────────────────────────────────────────────
# Session State Initialization
# ──────────────────────────────────────────────────────────────
_defaults = {
    "historical_edit_distances": [],
    "active_injected_rules": "",
    "pipeline_result": None,
    "raw_snapshot": None,
    "show_raw": False,
    "ehr_result": None,
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ──────────────────────────────────────────────────────────────
# Data Loading (Cached)
# ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    patients    = pd.read_csv(os.path.join(DATA_DIR, "patients.csv"))
    conditions  = pd.read_csv(os.path.join(DATA_DIR, "conditions.csv"))
    medications = pd.read_csv(os.path.join(DATA_DIR, "medications.csv"))
    encounters  = pd.read_csv(os.path.join(DATA_DIR, "encounters.csv"))

    for df, cols in [
        (conditions,  ["START", "STOP"]),
        (medications, ["START", "STOP"]),
        (encounters,  ["START", "STOP"]),
    ]:
        for col in cols:
            if col in df.columns:
                parsed = pd.to_datetime(df[col], errors="coerce", utc=True)
                df[col] = parsed.dt.tz_localize(None) if parsed.dt.tz is None else parsed.dt.tz_convert(None)

    return patients, conditions, medications, encounters

try:
    PATIENTS_DF, CONDITIONS_DF, MEDICATIONS_DF, ENCOUNTERS_DF = load_data()
except FileNotFoundError:
    st.error(f"CSV files not found in `{DATA_DIR}/`. Please ensure the folder exists and re-run.")
    st.stop()

# ──────────────────────────────────────────────────────────────
# Pydantic Schema
# ──────────────────────────────────────────────────────────────
REQUIRED_SECTIONS = {
    "PATIENT CLINICAL DATA",
    "PRIMARY ENCOUNTER DIAGNOSIS",
    "ACTIVE RECONCILED MEDICATIONS",
    "MEDICATION RECONCILIATION & SAFETY ALERTS",
    "DISCHARGE INSTRUCTIONS",
}

def _is_section_header(line: str) -> bool:
    return line.strip() in REQUIRED_SECTIONS

class DischargeSummary(BaseModel):
    patient_id: str
    raw_text:   str
    sections:   dict[str, str] = {}

    @field_validator("patient_id")
    @classmethod
    def patient_must_exist(cls, v: str) -> str:
        if PATIENTS_DF[PATIENTS_DF["Id"] == v].empty:
            raise ValueError(f"Patient ID '{v}' not found in CSV.")
        return v

    @field_validator("raw_text")
    @classmethod
    def must_not_be_empty(cls, v: str) -> str:
        if len(v.strip()) < 50:
            raise ValueError("Draft text suspiciously short — possible LLM failure.")
        return v

    @model_validator(mode="after")
    def parse_and_validate_sections(self) -> "DischargeSummary":
        current_header = "PREAMBLE"
        current_body: list[str] = []
        parsed: dict[str, str] = {}

        for line in self.raw_text.splitlines():
            if _is_section_header(line):
                if current_body:
                    parsed[current_header] = "\n".join(current_body).strip()
                current_header = line.strip()
                current_body = []
            else:
                current_body.append(line)

        if current_body:
            parsed[current_header] = "\n".join(current_body).strip()

        self.sections = parsed
        return self

# ──────────────────────────────────────────────────────────────
# LLM Helper
# ──────────────────────────────────────────────────────────────
def llm_call(
    system: str,
    user: str,
    temperature: float = 0.2,
    max_tokens: int = 1024,
    stop: Optional[list[str]] = None,
) -> str:
    payload = {
        "messages": [
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
        "temperature": temperature,
        "max_tokens":  max_tokens,
    }
    if stop:
        payload["stop"] = stop

    try:
        resp = requests.post(API_URL, json=payload, timeout=120)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except requests.exceptions.RequestException as e:
        raise RuntimeError(
            f"LLM Connection Error: Is llama-server running at {API_URL}?\nDetails: {e}"
        )

def _extract_json_list(text: str) -> list:
    match = re.search(r'\[.*?\]', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return []

# ──────────────────────────────────────────────────────────────
# Encounter-date Resolution
# ──────────────────────────────────────────────────────────────
def get_latest_encounter_date(patient_id: str) -> pd.Timestamp:
    enc = ENCOUNTERS_DF[ENCOUNTERS_DF["PATIENT"] == patient_id]
    if enc.empty or enc["START"].isna().all():
        return pd.Timestamp(datetime.today()).normalize()
    ts = enc["START"].dropna().max()
    if ts.tzinfo is not None:
        ts = ts.tz_convert(None)
    return ts

# ──────────────────────────────────────────────────────────────
# Clinical Tools
# ──────────────────────────────────────────────────────────────
class ClinicalTools:

    @staticmethod
    def get_patient_demographics(patient_id: str) -> str:
        res = PATIENTS_DF[PATIENTS_DF["Id"] == patient_id]
        if res.empty:
            return "Patient not found."
        p = res.iloc[0]
        return (
            f"Name: {p['FIRST']} {p['LAST']} | Gender: {p['GENDER']} | "
            f"Birthdate: {p['BIRTHDATE']} | City: {p['CITY']} | State: {p['STATE']}"
        )

    @staticmethod
    def get_patient_conditions(patient_id: str) -> str:
        enc_date = get_latest_encounter_date(patient_id)
        conds = CONDITIONS_DF[CONDITIONS_DF["PATIENT"] == patient_id].copy()
        if conds.empty:
            return "Conditions Found: None recorded."
        active_mask = (
            (conds["START"] <= enc_date) &
            (conds["STOP"].isna() | (conds["STOP"] > enc_date))
        )
        active   = conds[active_mask]["DESCRIPTION"].dropna().unique().tolist()
        resolved = conds[~active_mask]["DESCRIPTION"].dropna().unique().tolist()
        parts = []
        if active:   parts.append("ACTIVE: " + ", ".join(active))
        if resolved: parts.append("RESOLVED (historical): " + ", ".join(resolved))
        return "Conditions Found — " + " | ".join(parts) if parts else "Conditions Found: None recorded."

    @staticmethod
    def get_patient_medications(patient_id: str) -> str:
        enc_date = get_latest_encounter_date(patient_id)
        meds = MEDICATIONS_DF[MEDICATIONS_DF["PATIENT"] == patient_id].copy()
        if meds.empty:
            return "Active Medications: None recorded."
        active_mask = (
            (meds["START"] <= enc_date) &
            (meds["STOP"].isna() | (meds["STOP"] >= enc_date))
        )
        active_meds = meds[active_mask]["DESCRIPTION"].dropna().unique().tolist()
        if not active_meds:
            all_meds = meds["DESCRIPTION"].dropna().unique().tolist()
            if all_meds:
                return (
                    f"Active Medications at encounter date ({enc_date.date()}): None. "
                    f"Previously prescribed (all resolved): {', '.join(all_meds)}"
                )
            return "Active Medications: None recorded."
        return f"Active Medications (as of {enc_date.date()}): " + ", ".join(active_meds)

    @staticmethod
    def check_high_risk_alerts(patient_id: str) -> str:
        enc_date = get_latest_encounter_date(patient_id)
        conds_df = CONDITIONS_DF[CONDITIONS_DF["PATIENT"] == patient_id].copy()
        active_mask = (
            (conds_df["START"] <= enc_date) &
            (conds_df["STOP"].isna() | (conds_df["STOP"] > enc_date))
        )
        conds = conds_df[active_mask]["DESCRIPTION"].str.lower().dropna().tolist()
        flags = []
        if any("covid" in c or "coronavirus" in c for c in conds):
            flags.append("ALERT: Confirmed SARS-CoV-2 (COVID-19) Acute Infection. Track respiratory stability.")
        if any("diabetes" in c for c in conds):
            flags.append("NOTE: Metabolic management protocol active.")
        if any("hypertension" in c for c in conds):
            flags.append("NOTE: Hypertension present — monitor BP at discharge.")
        if any("heart failure" in c for c in conds):
            flags.append("ALERT: Heart failure — ensure cardiology follow-up.")
        if any("chronic kidney disease" in c for c in conds):
            flags.append("ALERT: CKD — recommend nephrology consult.")
        if any("dementia" in c for c in conds):
            flags.append("NOTE: Cognitive impairment — assess home support before discharge.")
        return "Safety Flags: " + (" | ".join(flags) if flags else "No immediate alerts.")


TOOL_MAP = {
    "get_patient_demographics": ClinicalTools.get_patient_demographics,
    "get_patient_conditions":   ClinicalTools.get_patient_conditions,
    "get_patient_medications":  ClinicalTools.get_patient_medications,
    "check_high_risk_alerts":   ClinicalTools.check_high_risk_alerts,
}

# ──────────────────────────────────────────────────────────────
# Raw Data Snapshot Helper
# ──────────────────────────────────────────────────────────────
def get_raw_patient_snapshot(patient_id: str) -> dict:
    enc_date = get_latest_encounter_date(patient_id)

    pat_row = PATIENTS_DF[PATIENTS_DF["Id"] == patient_id]
    if not pat_row.empty:
        p = pat_row.iloc[0]
        # FIX: parse BIRTHDATE properly so it renders as a clean date string
        raw_bdate = p.get("BIRTHDATE", "")
        try:
            bdate_str = pd.to_datetime(raw_bdate).strftime("%d %b %Y")
        except Exception:
            bdate_str = str(raw_bdate)
        demographics = {
            "Name":      f"{p.get('FIRST', '')} {p.get('LAST', '')}".strip(),
            "Gender":    str(p.get("GENDER", "")),
            "Birthdate": bdate_str,
            "City":      str(p.get("CITY", "")),
            "State":     str(p.get("STATE", "")),
        }
    else:
        demographics = {}

    conds_df = CONDITIONS_DF[CONDITIONS_DF["PATIENT"] == patient_id].copy()
    if not conds_df.empty:
        active_mask = (
            (conds_df["START"] <= enc_date) &
            (conds_df["STOP"].isna() | (conds_df["STOP"] > enc_date))
        )
        conds_df["Status"] = active_mask.map({True: "Active", False: "Resolved"})
        active_conditions = conds_df[active_mask]["DESCRIPTION"].dropna().str.strip().tolist()
        conds = conds_df[["START", "STOP", "DESCRIPTION", "Status"]].sort_values("START").to_dict(orient="records")
    else:
        active_conditions = []
        conds = []

    meds_df = MEDICATIONS_DF[MEDICATIONS_DF["PATIENT"] == patient_id].copy()
    if not meds_df.empty:
        med_active_mask = (
            (meds_df["START"] <= enc_date) &
            (meds_df["STOP"].isna() | (meds_df["STOP"] >= enc_date))
        )
        meds_df["Status"] = med_active_mask.map({True: "Active", False: "Resolved"})
        active_medications = meds_df[med_active_mask]["DESCRIPTION"].dropna().str.strip().tolist()
        meds = meds_df[["START", "STOP", "DESCRIPTION", "Status"]].sort_values("START").to_dict(orient="records")
    else:
        active_medications = []
        meds = []

    encs = (
        ENCOUNTERS_DF[ENCOUNTERS_DF["PATIENT"] == patient_id][
            ["START", "ENCOUNTERCLASS", "DESCRIPTION", "REASONDESCRIPTION"]
        ]
        .sort_values("START", ascending=False)
        .head(5)
        .to_dict(orient="records")
    )

    return {
        "anchor_encounter_date": str(enc_date.date()),
        "demographics":          demographics,
        "conditions":            conds,
        "medications":           meds,
        "recent_encounters":     encs,
        "active_conditions":     active_conditions,
        "active_medications":    active_medications,
    }

# ──────────────────────────────────────────────────────────────
# Pipeline Functions — Discharge Summary
# ──────────────────────────────────────────────────────────────
def run_react_agent(patient_id: str, status_container) -> tuple[dict, list]:
    agent_trace: list[dict] = []
    observations: dict[str, str] = {}
    called_tools: set[str] = set()
    context = f"Target Patient ID: {patient_id}\n"

    system_prompt = """You are a clinical decision agent analyzing patient records.
Available Tools:
- get_patient_demographics[patient_id]
- get_patient_conditions[patient_id]
- get_patient_medications[patient_id]
- check_high_risk_alerts[patient_id]

You MUST follow this exact format every turn:
Thought: <reason about what data you still need>
Action: tool_name[patient_id]

CRITICAL: Stop generating immediately after writing your Action line. Do NOT write your own Observation line."""

    current_prompt = f"{context}\nBegin your analytical processing steps now."

    for step in range(MAX_STEPS):
        if called_tools >= set(TOOL_MAP.keys()):
            status_container.success("All available tools gathered. Agent concluding.")
            break

        status_container.markdown(f"**Step {step + 1}:** Agent reasoning...")
        try:
            generation = llm_call(
                system=system_prompt,
                user=current_prompt,
                temperature=0.0,
                max_tokens=150,
                stop=["Observation:", "\nObservation:", "Thought: Observation:"],
            )
        except Exception as e:
            raise RuntimeError(f"ReAct loop failed at step {step + 1}: {e}")

        agent_trace.append({"step": step, "output": generation})
        status_container.code(generation, language="text")

        if "Action:" not in generation or "Final Summary:" in generation:
            status_container.success("Agent concluded data gathering.")
            break

        action_lines = [l for l in generation.split("\n") if "Action:" in l]
        if not action_lines:
            break

        tool_call = action_lines[0].replace("Action:", "").strip()
        tool_name = tool_call.split("[")[0].strip()

        if tool_name in called_tools:
            status_container.warning(f"Tool `{tool_name}` already called — skipping duplicate.")
            current_prompt += f"\n{generation}\nObservation: (already retrieved above)\n"
            continue

        if tool_name in TOOL_MAP:
            observation = TOOL_MAP[tool_name](patient_id)
            called_tools.add(tool_name)
            observations[tool_name] = observation
        else:
            observation = f"Error: Tool '{tool_name}' not available."

        status_container.info(f"**Observation [{tool_name}]:** {observation}")
        current_prompt += f"\n{generation}\nObservation: {observation}\n"
        agent_trace.append({"step": f"{step}_obs", "tool": tool_name, "observation": observation})

    return observations, agent_trace


def _build_clinical_context(patient_id: str, observations: dict[str, str]) -> str:
    lines = [f"PATIENT ID: {patient_id}"]
    tool_labels = {
        "get_patient_demographics": "DEMOGRAPHICS",
        "get_patient_conditions":   "CONDITIONS",
        "get_patient_medications":  "MEDICATIONS",
        "check_high_risk_alerts":   "SAFETY FLAGS",
    }
    for tool_name, label in tool_labels.items():
        if tool_name in observations:
            lines.append(f"{label}: {observations[tool_name]}")
    return "\n".join(lines)


def _sanitize_rules(rules_text: str) -> str:
    if not rules_text:
        return ""
    injection_markers = [
        "ignore previous", "disregard", "system:", "you are now",
        "new instruction", "forget", "override", "jailbreak",
    ]
    clean_lines = [
        line for line in rules_text.splitlines()
        if not any(marker in line.lower() for marker in injection_markers)
    ]
    return "\n".join(clean_lines).strip()


def draft_discharge_summary(
    patient_id: str,
    clinical_observations: dict[str, str],
    rules_feedback: str = "",
) -> DischargeSummary:
    safe_rules      = _sanitize_rules(rules_feedback)
    rules_block     = f"\nCRITICAL — POLICY RULES FROM SUPERVISOR:\n{safe_rules}\n" if safe_rules else ""
    clinical_context = _build_clinical_context(patient_id, clinical_observations)

    system_instruction = f"""You are a specialized medical documentation compiler. Write a highly accurate, structured hospital discharge summary.
You MUST include all five sections with these EXACT headers (ALL CAPS, no extra text on the header line):
PATIENT CLINICAL DATA
PRIMARY ENCOUNTER DIAGNOSIS
ACTIVE RECONCILED MEDICATIONS
MEDICATION RECONCILIATION & SAFETY ALERTS
DISCHARGE INSTRUCTIONS
{rules_block}
IMPORTANT: Only include medications explicitly listed as active in the MEDICATIONS data. Do NOT infer or assume historical medications."""

    raw_text = llm_call(
        system=system_instruction,
        user=f"Compile the discharge summary from this structured data:\n\n{clinical_context}",
        temperature=0.2,
        max_tokens=1024,
    )
    return DischargeSummary(patient_id=patient_id, raw_text=raw_text)


def simulated_doctor_review(summary: DischargeSummary) -> str:
    reviewed = summary.raw_text
    replacements = {
        "COVID-19 Acute Infection": "SARS-CoV-2 (COVID-19) Acute Infection",
        "COVID-19":                 "SARS-CoV-2 (COVID-19) Acute Infection",
        "Meds:":                    "Reconciled Outpatient Formulary:",
    }
    for old, new in replacements.items():
        if old in reviewed and new not in reviewed:
            reviewed = reviewed.replace(old, new)
    boilerplate = (
        "\n\n[CONFIDENTIALITY MANDATE]: This document is compiled electronically. "
        "Follow-up appointments must be confirmed via primary care within 7 business days."
    )
    return reviewed + boilerplate


def true_levenshtein_distance(s1: str, s2: str) -> int:
    a, b = s1[:5000], s2[:5000]
    m, n = len(a), len(b)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            temp = dp[j]
            dp[j] = prev if a[i - 1] == b[j - 1] else 1 + min(prev, dp[j], dp[j - 1])
            prev = temp
    return dp[n]


def calculate_edit_distance_and_rules(
    original_draft: str, revised_text: str
) -> tuple[float, str]:
    dist    = true_levenshtein_distance(original_draft, revised_text)
    max_len = max(len(original_draft[:5000]), len(revised_text[:5000]), 1)
    edit_score = round((dist / max_len) * 100, 2)
    st.session_state.historical_edit_distances.append(edit_score)

    feedback_rule = ""
    if edit_score > 0:
        diff_lines = list(
            difflib.unified_diff(
                original_draft.splitlines(),
                revised_text.splitlines(),
                lineterm="",
            )
        )
        diff_snippet = "\n".join(diff_lines[:60])
        try:
            feedback_rule = llm_call(
                system=(
                    "You are a clinical documentation quality auditor. A doctor made edits to a "
                    "discharge summary draft. Respond with a single concise reusable formatting rule "
                    "that captures the pattern of these corrections. Do not reference patient-specific "
                    "details. Maximum 2 sentences."
                ),
                user=f"Doctor's edits (unified diff):\n{diff_snippet}",
                temperature=0.0,
                max_tokens=120,
            )
        except Exception as e:
            st.warning(f"Learning engine could not generate a rule this run: {e}")
            feedback_rule = ""

    return edit_score, feedback_rule

# ──────────────────────────────────────────────────────────────
# Pipeline Functions — EHR Navigator
# ──────────────────────────────────────────────────────────────
CSV_RESOURCE_TYPES = ["Demographics", "Conditions", "Medications", "Encounters"]

def get_csv_manifest(patient_id: str) -> str:
    manifest = {}
    if not PATIENTS_DF[PATIENTS_DF["Id"] == patient_id].empty:
        manifest["Demographics"] = ["Record Available"]
    c = CONDITIONS_DF[CONDITIONS_DF["PATIENT"] == patient_id]
    if not c.empty: manifest["Conditions"] = c["DESCRIPTION"].dropna().unique().tolist()
    m = MEDICATIONS_DF[MEDICATIONS_DF["PATIENT"] == patient_id]
    if not m.empty: manifest["Medications"] = m["DESCRIPTION"].dropna().unique().tolist()
    e = ENCOUNTERS_DF[ENCOUNTERS_DF["PATIENT"] == patient_id]
    if not e.empty: manifest["Encounters"] = e["REASONDESCRIPTION"].dropna().unique().tolist()
    return json.dumps(manifest, indent=2)


def fetch_csv_resource(patient_id: str, resource_type: str) -> str:
    if resource_type == "Demographics":
        return PATIENTS_DF[PATIENTS_DF["Id"] == patient_id].to_json(orient="records")
    elif resource_type == "Conditions":
        return CONDITIONS_DF[CONDITIONS_DF["PATIENT"] == patient_id].to_json(orient="records")
    elif resource_type == "Medications":
        return MEDICATIONS_DF[MEDICATIONS_DF["PATIENT"] == patient_id].to_json(orient="records")
    elif resource_type == "Encounters":
        return (
            ENCOUNTERS_DF[ENCOUNTERS_DF["PATIENT"] == patient_id]
            .sort_values("START", ascending=False).head(10)
            .to_json(orient="records")
        )
    return "[]"


def run_ehr_navigator(patient_id: str, user_question: str, status_container):
    agent_trace = []
    SYS = "You are a knowledgeable medical AI assistant navigating Electronic Health Records."

    # Step 1: Discover
    status_container.markdown("**Step 1:** Discovering available data tables...")
    manifest = get_csv_manifest(patient_id)
    agent_trace.append({"step": "1_discover", "manifest": json.loads(manifest)})

    # Step 2: Identify relevant tables
    status_container.markdown("**Step 2:** Identifying relevant tables for this question...")
    id_prompt = (
        f"Available Tables and data summary:\n{manifest}\n\n"
        f'User Question: "{user_question}"\n\n'
        f"Which tables are needed to answer this? Respond ONLY with a JSON array of strings from: {json.dumps(CSV_RESOURCE_TYPES)}"
    )
    id_resp = llm_call(SYS, id_prompt, 0.0, 100)
    relevant_tables = _extract_json_list(id_resp)
    if not relevant_tables:
        relevant_tables = list(json.loads(manifest).keys())
    agent_trace.append({"step": "2_identify", "tables": relevant_tables})
    status_container.info(f"Relevant tables: {relevant_tables}")

    # Steps 3 & 4: Fetch and extract facts
    status_container.markdown("**Steps 3 & 4:** Fetching and extracting relevant facts...")
    collected_facts = []
    for table in relevant_tables:
        if table not in CSV_RESOURCE_TYPES:
            continue
        raw_json = fetch_csv_resource(patient_id, table)
        if len(raw_json) > 4000:
            raw_json = raw_json[:4000] + "...[truncated]"
        ext_prompt = (
            f'Question: "{user_question}"\n\n'
            f"Raw CSV Data ({table}):\n{raw_json}\n\n"
            f"Extract strictly the facts from this data relevant to the question. Be concise. "
            f'If none, write "No relevant facts found."'
        )
        facts = llm_call(SYS, ext_prompt, 0.1, 300)
        collected_facts.append(f"[{table} Data]\n{facts}")
        agent_trace.append({"step": f"4_extract_{table}", "facts": facts})
        status_container.write(f"*{table}: facts extracted.*")

    # Step 5: Synthesize
    status_container.markdown("**Step 5:** Synthesizing final answer...")
    all_facts = "\n\n".join(collected_facts)
    synth_prompt = (
        f'Question: "{user_question}"\n\nExtracted Facts:\n{all_facts}\n\n'
        f"Synthesize these facts into a clear, clinical answer."
    )
    final_answer = llm_call(SYS, synth_prompt, 0.3, 500)
    agent_trace.append({"step": "5_synthesize", "answer": final_answer})

    return final_answer, agent_trace

# ──────────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Clinical AI Suite")
    st.markdown('<div class="section-label">Application Mode</div>', unsafe_allow_html=True)
    app_mode = st.radio(
        "",
        ["Discharge Summary", "EHR Navigator"],
        label_visibility="collapsed",
    )

    st.divider()

    st.markdown('<div class="section-label">Patient Selection</div>', unsafe_allow_html=True)
    selected_patient = st.selectbox(
        "Patient ID",
        PATIENTS_DF["Id"].tolist(),
        label_visibility="collapsed",
    )

    # ── Patient summary card ──────────────────────────────────
    pat_row = PATIENTS_DF[PATIENTS_DF["Id"] == selected_patient]
    if not pat_row.empty:
        p = pat_row.iloc[0]
        try:
            bdate_fmt = pd.to_datetime(p.get("BIRTHDATE", "")).strftime("%d %b %Y")
        except Exception:
            bdate_fmt = str(p.get("BIRTHDATE", "—"))

        st.markdown(f"""
        <div style="background:#1e2535;border:1px solid #2d3748;border-radius:8px;padding:0.75rem 1rem;margin-top:0.4rem;">
            <div style="font-size:0.9rem;font-weight:600;color:#f1f5f9;margin-bottom:0.35rem;">{p.get('FIRST','')} {p.get('LAST','')}</div>
            <div style="font-size:0.72rem;color:#64748b;line-height:1.8;">
                <span style="color:#94a3b8;">Gender</span>&nbsp;&nbsp;{p.get('GENDER','—')}<br>
                <span style="color:#94a3b8;">D.O.B.</span>&nbsp;&nbsp;&nbsp;&nbsp;{bdate_fmt}<br>
                <span style="color:#94a3b8;">City</span>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;{p.get('CITY','—')}, {p.get('STATE','—')}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ── System memory ─────────────────────────────────────────
    st.markdown('<div class="section-label">System Memory</div>', unsafe_allow_html=True)
    total_runs = len(st.session_state.historical_edit_distances)
    st.markdown(f"<div style='font-size:0.75rem;color:#475569;margin-bottom:0.4rem;'>Total runs processed: <strong style='color:#94a3b8;'>{total_runs}</strong></div>", unsafe_allow_html=True)

    if st.session_state.active_injected_rules:
        st.markdown(
            f'<div class="rule-banner"><strong>Active learned rule</strong><br>{st.session_state.active_injected_rules}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown("<div style='font-size:0.75rem;color:#475569;'>No rules learned yet.</div>", unsafe_allow_html=True)

    st.divider()

    # ── Raw data toggle ───────────────────────────────────────
    st.markdown('<div class="section-label">Source Data</div>', unsafe_allow_html=True)
    if st.button(
        "Hide Raw Data" if st.session_state.show_raw else "Inspect Raw CSV Data",
        use_container_width=True,
    ):
        st.session_state.show_raw = not st.session_state.show_raw
        if st.session_state.show_raw:
            st.session_state.raw_snapshot = get_raw_patient_snapshot(selected_patient)

    st.caption(f"Loaded: {len(PATIENTS_DF):,} patients")

# ──────────────────────────────────────────────────────────────
# Page Header
# ──────────────────────────────────────────────────────────────
mode_label = "Discharge Summary Generator" if app_mode == "Discharge Summary" else "EHR Navigator"
st.markdown(f"# Clinical AI Suite — {mode_label}")

enc_date_display = get_latest_encounter_date(selected_patient)
st.markdown(
    f'<div class="patient-pill"><strong>Patient:</strong> {selected_patient} &nbsp;|&nbsp; Encounter anchor: {enc_date_display.date()}</div>',
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────
# Raw Data Panel (persistent)
# ──────────────────────────────────────────────────────────────
if st.session_state.show_raw and st.session_state.raw_snapshot is not None:
    snap = st.session_state.raw_snapshot

    with st.expander("Source CSV Data — Active/Resolved breakdown", expanded=True):
        st.caption(f"Encounter anchor date: {snap['anchor_encounter_date']} — records active at this date are flagged as Active.")

        # Demographics metrics
        st.markdown("##### Patient Demographics")
        if snap["demographics"]:
            dem = snap["demographics"]
            dc1, dc2, dc3, dc4, dc5 = st.columns(5)
            dc1.metric("Name",      dem.get("Name",      "—"))
            dc2.metric("Gender",    dem.get("Gender",    "—"))
            dc3.metric("D.O.B.",    dem.get("Birthdate", "—"))
            dc4.metric("City",      dem.get("City",      "—"))
            dc5.metric("State",     dem.get("State",     "—"))

        st.divider()

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown('<div class="section-label">Conditions — Full History</div>', unsafe_allow_html=True)
            cdf = pd.DataFrame(snap["conditions"]) if snap["conditions"] else pd.DataFrame()
            st.dataframe(cdf, use_container_width=True, hide_index=True)

            st.markdown('<div class="section-label" style="margin-top:1rem;">Recent Encounters (last 5)</div>', unsafe_allow_html=True)
            enc_df = pd.DataFrame(snap["recent_encounters"])
            st.dataframe(enc_df, use_container_width=True, hide_index=True)

        with col_r2:
            st.markdown('<div class="section-label">Medications — Full History</div>', unsafe_allow_html=True)
            mdf = pd.DataFrame(snap["medications"]) if snap["medications"] else pd.DataFrame()
            st.dataframe(mdf, use_container_width=True, hide_index=True)

            # Active summary counts
            st.markdown('<div class="section-label" style="margin-top:1rem;">Active at Encounter</div>', unsafe_allow_html=True)
            ac1, ac2 = st.columns(2)
            ac1.metric("Active conditions",  len(snap["active_conditions"]))
            ac2.metric("Active medications", len(snap["active_medications"]))

    st.divider()

# ──────────────────────────────────────────────────────────────
# MODE: Discharge Summary
# ──────────────────────────────────────────────────────────────
if app_mode == "Discharge Summary":

    if st.button("Run Discharge Pipeline", type="primary"):
        with st.status("Executing Clinical Pipeline...", expanded=True) as status:
            try:
                st.write("### Stage 1 — ReAct Data Gathering")
                observations, execution_trace = run_react_agent(selected_patient, status)

                st.write("### Stage 2 — Drafting Summary")
                summary_obj = draft_discharge_summary(
                    selected_patient, observations, st.session_state.active_injected_rules
                )
                status.success("Draft generated and Pydantic validation passed.")

                st.write("### Stage 3 — Supervisor Review")
                finalized_text = simulated_doctor_review(summary_obj)
                status.success("Administrative overrides applied.")

                st.write("### Stage 4 — Learning Engine")
                distance_score, new_rule = calculate_edit_distance_and_rules(
                    summary_obj.raw_text, finalized_text
                )
                if new_rule:
                    st.session_state.active_injected_rules = new_rule
                    status.warning(f"New rule learned: {new_rule}")

                st.session_state.pipeline_result = {
                    "mode":           "discharge",
                    "patient_id":     selected_patient,
                    "draft_text":     summary_obj.raw_text,
                    "finalized_text": finalized_text,
                    "distance_score": distance_score,
                    "observations":   observations,
                    "trace":          execution_trace,
                    "snapshot":       get_raw_patient_snapshot(selected_patient),
                }
                status.update(label="Pipeline complete.", state="complete", expanded=False)

            except Exception as e:
                status.update(label=f"Pipeline failed: {e}", state="error", expanded=True)
                st.error(f"Execution halted: {e}")
                st.exception(e)

    # ── Results ───────────────────────────────────────────────
    if (
        st.session_state.pipeline_result is not None
        and st.session_state.pipeline_result.get("mode") == "discharge"
    ):
        r = st.session_state.pipeline_result

        if r["patient_id"] != selected_patient:
            st.warning(
                f"Results below are for patient `{r['patient_id']}`. "
                f"Run again to generate results for `{selected_patient}`."
            )

        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Final Summary",
            "Draft vs Final",
            "Learning Curve",
            "Validation",
            "Agent Trace",
        ])

        with tab1:
            st.markdown(
                f"<div style='font-size:0.75rem;color:#475569;margin-bottom:0.8rem;'>"
                f"Edit distance score: <strong style='color:#f1f5f9;'>{r['distance_score']}%</strong>"
                f"</div>",
                unsafe_allow_html=True,
            )
            for line in r["finalized_text"].splitlines():
                if _is_section_header(line):
                    st.markdown(
                        f'<div class="summary-section-header">{line.strip()}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="summary-body">{line}</div>',
                        unsafe_allow_html=True,
                    )

        with tab2:
            col1, col2 = st.columns(2)
            col1.markdown('<div class="section-label">Original Draft</div>', unsafe_allow_html=True)
            col1.text(r["draft_text"])
            col2.markdown('<div class="section-label">Supervisor-Approved Final</div>', unsafe_allow_html=True)
            col2.text(r["finalized_text"])

            st.markdown('<div class="section-label" style="margin-top:1rem;">Unified Diff</div>', unsafe_allow_html=True)
            diff = difflib.unified_diff(
                r["draft_text"].splitlines(),
                r["finalized_text"].splitlines(),
                fromfile="draft",
                tofile="final",
                lineterm="",
            )
            st.code("\n".join(diff), language="diff")

        with tab3:
            hist = st.session_state.historical_edit_distances
            if hist:
                mpl.rcParams.update({
                    "figure.facecolor": "#0f1117",
                    "axes.facecolor":   "#161b27",
                    "axes.edgecolor":   "#1e2535",
                    "axes.labelcolor":  "#64748b",
                    "xtick.color":      "#475569",
                    "ytick.color":      "#475569",
                    "text.color":       "#94a3b8",
                    "grid.color":       "#1e2535",
                    "grid.linestyle":   ":",
                })
                fig, ax = plt.subplots(figsize=(9, 4))
                xs = range(1, len(hist) + 1)
                ax.fill_between(xs, hist, alpha=0.12, color="#3b82f6")
                ax.plot(xs, hist, marker="o", color="#3b82f6", linewidth=1.8, markersize=5)
                ax.set_title("Edit Distance Drift per Run", fontsize=10, pad=10)
                ax.set_xlabel("Run", fontsize=9)
                ax.set_ylabel("Edit Score (%)", fontsize=9)
                ax.grid(True)
                plt.tight_layout()
                st.pyplot(fig)
            else:
                st.info("Run more patients to build the learning curve.")

        with tab4:
            st.markdown('<div class="section-label">Hallucination & Omission Audit</div>', unsafe_allow_html=True)
            snap = r["snapshot"]
            st.caption(
                f"Anchor: {snap['anchor_encounter_date']} — only records marked Active should appear in the summary."
            )

            def _in_list(item: str, lst: list[str]) -> bool:
                item_l = item.lower().strip()
                return any(item_l in s.lower() or s.lower() in item_l for s in lst)

            summary_text = r["finalized_text"]

            # Demographics
            st.markdown("##### Patient Demographics")
            dem = snap.get("demographics", {})
            dem_rows = []
            for field, ground_truth in dem.items():
                present = ground_truth.lower() in summary_text.lower() if ground_truth else False
                dem_rows.append({
                    "Field":        field,
                    "Ground Truth": ground_truth,
                    "In Summary":   "Yes" if present else "No",
                    "Status":       "Present" if present else "Missing",
                })
            st.dataframe(pd.DataFrame(dem_rows), use_container_width=True, hide_index=True)

            st.divider()

            # Conditions
            st.markdown("##### Conditions")
            all_cond_desc = [c["DESCRIPTION"] for c in snap["conditions"]]
            cond_rows = []
            for desc in all_cond_desc:
                status_raw = next(
                    (c["Status"] for c in snap["conditions"] if c["DESCRIPTION"] == desc), "?"
                )
                in_summary = _in_list(desc, [summary_text])
                should_be  = status_raw == "Active"
                if should_be and in_summary:        verdict = "Correct"
                elif should_be and not in_summary:  verdict = "Missing from summary"
                elif not should_be and in_summary:  verdict = "Hallucinated"
                else:                               verdict = "Correctly omitted"
                cond_rows.append({
                    "Condition":  desc,
                    "CSV Status": status_raw,
                    "In Summary": "Yes" if in_summary else "No",
                    "Verdict":    verdict,
                })
            cond_df = pd.DataFrame(cond_rows)
            st.dataframe(cond_df, use_container_width=True, hide_index=True)

            cc1, cc2 = st.columns(2)
            cc1.metric("Hallucinated conditions",  len(cond_df[cond_df["Verdict"] == "Hallucinated"]))
            cc2.metric("Missing active conditions", len(cond_df[cond_df["Verdict"] == "Missing from summary"]))

            st.divider()

            # Medications
            st.markdown("##### Medications")
            all_med_desc = [m["DESCRIPTION"] for m in snap["medications"]] if snap["medications"] else []
            med_rows = []
            for desc in all_med_desc:
                status_raw = next(
                    (m["Status"] for m in snap["medications"] if m["DESCRIPTION"] == desc), "?"
                )
                in_summary = _in_list(desc, [summary_text])
                should_be  = status_raw == "Active"
                if should_be and in_summary:        verdict = "Correct"
                elif should_be and not in_summary:  verdict = "Missing from summary"
                elif not should_be and in_summary:  verdict = "Hallucinated"
                else:                               verdict = "Correctly omitted"
                med_rows.append({
                    "Medication":  desc,
                    "CSV Status":  status_raw,
                    "In Summary":  "Yes" if in_summary else "No",
                    "Verdict":     verdict,
                })
            if med_rows:
                med_df = pd.DataFrame(med_rows)
                st.dataframe(med_df, use_container_width=True, hide_index=True)
                mc1, mc2 = st.columns(2)
                mc1.metric("Hallucinated medications",  len(med_df[med_df["Verdict"] == "Hallucinated"]))
                mc2.metric("Missing active medications", len(med_df[med_df["Verdict"] == "Missing from summary"]))
            else:
                st.info("No medication records in CSV for this patient.")

            st.divider()

            with st.expander("Tool observations passed to the LLM", expanded=False):
                for tool, obs in r["observations"].items():
                    st.markdown(f"**`{tool}`**")
                    st.caption(obs)

        with tab5:
            st.json(r["trace"])


# ──────────────────────────────────────────────────────────────
# MODE: EHR Navigator
# ──────────────────────────────────────────────────────────────
elif app_mode == "EHR Navigator":
    st.markdown(
        "<p style='font-size:0.85rem;color:#64748b;margin-bottom:1.2rem;'>"
        "Ask any clinical question about this patient. The agent will autonomously navigate "
        "the local CSV records to retrieve and synthesise an answer."
        "</p>",
        unsafe_allow_html=True,
    )

    user_q = st.text_input(
        "Clinical question",
        value="What are the patient's active medical conditions and current medications?",
        placeholder="e.g. What medications has this patient been prescribed in the last year?",
    )

    if st.button("Analyse Record and Answer", type="primary"):
        with st.status("Navigating EHR records...", expanded=True) as status:
            try:
                answer, trace = run_ehr_navigator(selected_patient, user_q, status)
                st.session_state.ehr_result = {
                    "mode":     "navigator",
                    "question": user_q,
                    "answer":   answer,
                    "trace":    trace,
                    "patient":  selected_patient,
                }
                status.update(label="Navigation complete.", state="complete", expanded=False)
            except Exception as e:
                status.update(label=f"Failed: {e}", state="error", expanded=True)
                st.error(f"Execution halted: {e}")
                st.exception(e)

    if st.session_state.ehr_result is not None and st.session_state.ehr_result.get("mode") == "navigator":
        res = st.session_state.ehr_result

        if res["patient"] != selected_patient:
            st.warning(
                f"Result below is for patient `{res['patient']}`. "
                f"Run again to query `{selected_patient}`."
            )

        tab_ans, tab_trace = st.tabs(["Answer", "Agent Trace"])

        with tab_ans:
            st.markdown('<div class="section-label">Question</div>', unsafe_allow_html=True)
            st.markdown(
                f"<p style='font-size:0.85rem;color:#94a3b8;font-style:italic;'>{res['question']}</p>",
                unsafe_allow_html=True,
            )
            st.markdown('<div class="section-label" style="margin-top:0.8rem;">Synthesised Answer</div>', unsafe_allow_html=True)
            st.markdown(
                f"<div style='background:#161b27;border:1px solid #1e2535;border-radius:8px;"
                f"padding:1.1rem 1.3rem;font-size:0.87rem;color:#cbd5e1;line-height:1.7;'>"
                f"{res['answer'].replace(chr(10), '<br>')}"
                f"</div>",
                unsafe_allow_html=True,
            )

        with tab_trace:
            st.json(res["trace"])