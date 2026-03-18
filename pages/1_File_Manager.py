import os
import json
import pandas as pd
import streamlit as st
from utils.ui import apply_theme, render_header
from utils.db import (
    DATA_DIR, init_db, list_local_files, list_imported_files,
    import_file_to_db, read_any_file
)
from utils.smart_columns import detect_columns

apply_theme()
render_header()
init_db()

st.subheader("File Manager")

left, right = st.columns([1.3, 1])

with left:
    st.markdown("### Files found in /data")
    files = list_local_files()

    if not files:
        st.info("No Excel or CSV files found in the data folder.")
    else:
        file_rows = []
        for f in files:
            full_path = os.path.join(DATA_DIR, f)
            file_rows.append({
                "File name": f,
                "Type": f.split(".")[-1],
                "Size (MB)": round(os.path.getsize(full_path) / (1024 * 1024), 2)
            })

        st.dataframe(pd.DataFrame(file_rows), use_container_width=True, hide_index=True)

        selected_file = st.selectbox("Choose a local file", files)
        file_path = os.path.join(DATA_DIR, selected_file)

        c1, c2 = st.columns(2)

        if c1.button("Preview file"):
            df = read_any_file(file_path)
            st.write("Detected columns:")
            st.json(detect_columns(df.columns))
            st.dataframe(df.head(10), use_container_width=True)

        if c2.button("Import into database"):
            ok, msg = import_file_to_db(file_path)
            if ok:
                st.success(msg)
            else:
                st.info(msg)

with right:
    st.markdown("### Upload new file")
    uploaded = st.file_uploader("Upload Excel or CSV", type=["xlsx", "xls", "csv"])

    auto_import = st.checkbox("Import automatically after upload", value=True)

    if uploaded is not None:
        save_path = os.path.join(DATA_DIR, uploaded.name)
        with open(save_path, "wb") as f:
            f.write(uploaded.getbuffer())

        st.success(f"Saved to data/{uploaded.name}")

        df = read_any_file(save_path)
        st.write("Detected columns:")
        st.json(detect_columns(df.columns))
        st.dataframe(df.head(10), use_container_width=True)

        if auto_import:
            ok, msg = import_file_to_db(save_path)
            if ok:
                st.success(msg)
            else:
                st.info(msg)

st.markdown("### Imported files")
imported = list_imported_files()

if imported:
    table = pd.DataFrame(imported)
    if "detected_columns" in table.columns:
        table["detected_columns"] = table["detected_columns"].apply(
            lambda x: ", ".join(json.loads(x).keys()) if x else ""
        )
    st.dataframe(table, use_container_width=True, hide_index=True)
else:
    st.info("No imported files yet.")