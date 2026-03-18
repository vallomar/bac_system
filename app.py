import json
import streamlit as st
from utils.ui import apply_theme, render_header
from utils.db import (
    init_db, list_imported_files, search_records,
    get_unique_values, get_score_range
)

apply_theme()
render_header()
init_db()

files = list_imported_files()

if not files:
    st.warning("No imported files yet. Go to File Manager and import one.")
    st.stop()

file_options = ["All files"] + [f["file_name"] for f in files]

top1, top2 = st.columns([2.2, 1])
with top1:
    query = st.text_input(
        "Search by name, ID, school, wilaya, or decision",
        placeholder="Example: Mohamed, 00012, Nouakchott, Sessionnaire..."
    )
with top2:
    selected_file = st.selectbox("Data source", file_options)

source_file = None if selected_file == "All files" else selected_file

with st.sidebar:
    st.header("Filters")

    decision_values = get_unique_values("decision", source_file)
    selected_decisions = st.multiselect("Decision", decision_values)

    wilaya_values = get_unique_values("wilaya_fr", source_file)
    selected_wilayas = st.multiselect("Wilaya", wilaya_values)

    series_values = get_unique_values("series", source_file)
    selected_series = st.multiselect("Series", series_values)

    mn, mx = get_score_range(source_file)
    score_range = st.slider("Score range", min_value=float(mn), max_value=float(mx), value=(float(mn), float(mx)))

    view_mode = st.radio("Display mode", ["Cards", "Table"], index=0)
    limit = st.selectbox("Max results", [20, 50, 100, 200], index=1)

results = search_records(
    source_file=source_file,
    query=query,
    decisions=selected_decisions,
    wilayas=selected_wilayas,
    series_list=selected_series,
    min_score=score_range[0],
    max_score=score_range[1],
    limit=limit
)

m1, m2, m3 = st.columns(3)
m1.metric("Results", len(results))
m2.metric("Source", selected_file)
m3.metric("Sorted by", "Highest score")

if results.empty:
    st.info("No matching results found.")
else:
    export_df = results.copy()
    if "raw_json" in export_df.columns:
        export_df = export_df.drop(columns=["raw_json"])

    st.download_button(
        "Download filtered CSV",
        data=export_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="mauri_fast_filtered_results.csv",
        mime="text/csv"
    )

    st.divider()

    if view_mode == "Table":
        st.dataframe(export_df, use_container_width=True, hide_index=True)
    else:
        for _, row in results.iterrows():
            st.markdown(f"""
            <div class="result-card">
                <div class="result-name">{row.get("name_fr", "")} {("- " + row.get("name_ar", "")) if row.get("name_ar", "") else ""}</div>
                <div class="result-meta">🆔 ID: {row.get("student_id", "")}</div>
                <div class="result-meta">🏫 School: {row.get("school", "")}</div>
                <div class="result-meta">📍 Wilaya: {row.get("wilaya_fr", "")}</div>
                <div class="result-meta">🎓 Series: {row.get("series", "")}</div>
                <div class="result-meta">📌 Decision: {row.get("decision", "")}</div>
                <div class="score-pill">Score: {row.get("score_text", "")}</div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("Show full row details"):
                raw = row.get("raw_json", "{}")
                st.json(json.loads(raw))