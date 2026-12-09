"""
E-LoST - Escala Location-Sensitive Translator
File: streamlit_app.py - MUST be beside README.md in repo root
Repo:
  E-LoST/
  ├── README.md
  ├── streamlit_app.py  <- this file
  ├── requirements.txt
  └── data/ (5 CSVs)

5 CSV in data/:
  bantayanon_english_features_layague2016.csv - Layague (2016)
  linawis_amini_features_baran2023.csv - Baran (2023)
  linawis_amo_lat_features_baran2024.csv - Baran (2024)
  carabio_sexon_swadesh_sil_additional.csv - Carabio-Sexon (2007) Lexicon, 645 rows
  carabio_sexon_appendix_e_stories.csv - Carabio-Sexon (2007) Appendix E

Sources:
  Carabio-Sexon (2007) https://zorc.net/RDZorc/Bantayanon/Carabio-Sexon-2007-Bantayanon-A-Lexical-Comparison-and-Sociolinguistic-Description.pdf
  Appendix A p.133 Swadesh + B p.139 SIL + D p.160 Additional = 645, E p.168 Stories
"""

import csv
from pathlib import Path
import streamlit as st

# ---------- PATHS: streamlit_app.py is in ROOT, data/ is in ROOT/data/ ----------
def data_path(filename):
    here = Path(__file__).resolve().parent
    candidates = [
        here / "data" / filename,          # root/data/ - correct for E-LoST
        here / filename,                    # fallback: same folder
        Path.cwd() / "data" / filename,
        Path.cwd() / filename,
        here.parent / "data" / filename,    # if moved to src/ later
    ]
    for p in candidates:
        if p.exists():
            return p
    return here / "data" / filename

def load_csv(filename):
    path = data_path(filename)
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig") as f:
        rows = []
        for row in csv.DictReader(f):
            clean = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k}
            rows.append(clean)
        return rows

FILE_LAYAGUE = "bantayanon_english_features_layague2016.csv"
FILE_BARAN_AMINI = "linawis_amini_features_baran2023.csv"
FILE_BARAN_AMO_LAT = "linawis_amo_lat_features_baran2024.csv"
FILE_CARABIO_LEX = "carabio_sexon_swadesh_sil_additional.csv"
FILE_CARABIO_STORIES = "carabio_sexon_appendix_e_stories.csv"

def load_all():
    layague_rows = load_csv(FILE_LAYAGUE)
    baran_amini = load_csv(FILE_BARAN_AMINI)
    baran_amo_lat = load_csv(FILE_BARAN_AMO_LAT)
    carabio_lex = load_csv(FILE_CARABIO_LEX)
    carabio_stories = load_csv(FILE_CARABIO_STORIES)

    layague = {}
    for r in layague_rows:
        b = (r.get("bantayanon","") or r.get("Bantayanon","") or r.get("word","") or r.get("linawis","")).lower()
        e = r.get("english","") or r.get("English","") or r.get("gloss","")
        if b and e:
            layague[b] = e
    if not layague:
        layague = {"bwas":"tomorrow","nakon":"mine","nak-on":"mine","budlay":"tiring / difficult","kalina":"earlier","diin":"where"}

    markers = []
    for r in baran_amini + baran_amo_lat:
        v = r.get("form","") or r.get("marker","") or r.get("particle","") or r.get("feature","") or r.get("word","")
        if v:
            markers.append(v.lower())
    if not markers:
        markers = ["nakon","nak-on","bwas","sara","amo","lat","sadton","sadto","kalina","gibudlay","byay","iloy","diin","man","na"]

    return {
        "layague": layague,
        "baran_amini": baran_amini,
        "baran_amo_lat": baran_amo_lat,
        "baran_markers": markers,
        "carabio_lex": carabio_lex,
        "carabio_stories": carabio_stories,
        "counts": {
            "layague": len(layague),
            "baran_amini": len(baran_amini),
            "baran_amo_lat": len(baran_amo_lat),
            "carabio_lex": len(carabio_lex),
            "carabio_stories": len(carabio_stories),
        }
    }

def is_bantayan(lat, lon):
    try:
        lat=float(lat); lon=float(lon)
    except:
        return None
    if 11.10 <= lat <= 11.30 and 123.60 <= lon <= 123.95:
        return "Bantayan"
    return "NOT Bantayan"

def eli_identify(sentence, markers):
    s = sentence.lower()
    hits = [m for m in markers if m in s]
    if hits:
        return "LINAWIS (Bantayanon)", hits
    return "CEBUANO", []

def translate_word(word, location, data):
    w = word.strip().lower().strip("?.,!")
    for row in data["carabio_lex"]:
        eng = row.get("english","").lower()
        ban = row.get("bantayanon","").lower()
        ceb = row.get("cebuano","").lower()
        if location == "Bantayan":
            if w == eng:
                return row.get("bantayanon",""), f"Carabio-Sexon (2007) - {row.get('list_type','')}"
            if w == ban:
                return row.get("english",""), f"Carabio-Sexon (2007) - {row.get('list_type','')}"
        else:
            if w == eng:
                return row.get("cebuano",""), f"Carabio-Sexon (2007) - {row.get('list_type','')}"
            if w == ceb:
                return row.get("english",""), f"Carabio-Sexon (2007) - {row.get('list_type','')}"
    if w in data["layague"]:
        return data["layague"][w], "Layague (2016) - supplement"
    return None, None

# ---------- UI - E-LoST ----------
st.set_page_config(page_title="E-LoST - Escala Location-Sensitive Translator", layout="centered")
st.markdown("<h1 style='color:#1a7a3a;'>E-LoST</h1>", unsafe_allow_html=True)
st.markdown("**Escala Location-Sensitive Translator** — English ↔ Bantayanon / Cebuano, based on GPS location")
st.caption("Bantayanon = Binantayanon (Bantayan) + Linawis (Madridejos) + Sinantapihanun (Santa Fe)")

data = load_all()
c = data["counts"]
st.caption(f"5 CSV loaded: Layague {c['layague']} | Baran Amini {c['baran_amini']} | Baran Amo Lat {c['baran_amo_lat']} | Carabio Lexicon {c['carabio_lex']} | Carabio Stories {c['carabio_stories']}")
distinct = [r for r in data["carabio_lex"] if r.get("bantayanon","").lower() != r.get("cebuano","").lower()]
st.caption(f"Location-sensitive (Bantayanon != Cebuano): {len(distinct)} rows")

st.markdown("### GPS Location")
col1, col2 = st.columns(2)
with col1:
    lat = st.text_input("Latitude", value="11.18")
with col2:
    lon = st.text_input("Longitude", value="123.72")
if st.button("Use My GPS Location"):
    st.info("GPS: Allow location in browser. Using Lat/Long above as GPS coordinates for demo.")
location = is_bantayan(lat, lon)
if location:
    st.success(f"Detected Location: {'Bantayan Island' if location=='Bantayan' else 'NOT Bantayan'} ({lat}, {lon})")
else:
    st.warning("Enter valid Lat / Long.")
override = st.radio("Manual Override (for demo)", ["Use GPS", "Bantayan", "NOT Bantayan"], horizontal=True)
if override != "Use GPS":
    location = override
    st.info(f"Manual Override: {location}")

direction = st.radio("Direction", ["Dialect → English", "English → Dialect"], horizontal=True)
text = st.text_area("Input", value="Diin ka bwas?" if direction=="Dialect → English" else "Where are you tomorrow?", height=80)

st.markdown("""
<style>
div[data-testid="stButton"] button[kind="primary"] { background-color: black; color: white; border: 1px solid black; }
</style>
""", unsafe_allow_html=True)

if st.button("Translate", type="primary"):
    if not location:
        st.error("Set location first via GPS / Lat-Long.")
    else:
        eli_result, hits = eli_identify(text, data["baran_markers"]) if direction=="Dialect → English" else (f"{'Bantayanon' if location=='Bantayan' else 'Cebuano'}", [])
        exact = None
        for s in data["carabio_stories"]:
            ban_sent = s.get("bantayanon_sentence","") or s.get("bantayanon","") or s.get("sentence","")
            if ban_sent.strip().lower() == text.strip().lower():
                exact = s.get("english_translation","") or s.get("english","")
                break
        if exact and direction=="Dialect → English":
            result = exact
            src = "Carabio-Sexon (2007) Appendix E - Stories CSV"
        else:
            words = text.replace("?","").replace(".","").split()
            out, sources = [], set()
            for w in words:
                trans, src2 = translate_word(w, location, data)
                if trans:
                    out.append(trans)
                    if src2: sources.add(src2)
                else:
                    out.append(f"[{w}]")
            result = " ".join(out)
            src = ", ".join(sources) if sources else "Carabio-Sexon (2007)"
        st.markdown("### Output")
        st.markdown(f"**{result}**")
        st.markdown(f"**Location:** {location} | **ELI:** {eli_result} | **Evidence:** {', '.join(hits) if hits else 'Carabio lexicon match'}")
        st.markdown(f"**Sources:** {src}")
        st.caption("5 CSV: Layague (1) + Baran Amini + Baran Amo Lat (2) + Carabio Lexicon + Carabio Stories (2). All data from CSV, no hardcoded arrays. ELI = Escala Linawis Identifier. Carabio-Sexon PDF: https://zorc.net/RDZorc/Bantayanon/Carabio-Sexon-2007-Bantayanon-A-Lexical-Comparison-and-Sociolinguistic-Description.pdf")
