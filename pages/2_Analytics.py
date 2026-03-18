import streamlit as st
import plotly.express as px
from utils.ui import apply_theme, render_header
from utils.db import list_imported_files, get_stats

apply_theme()
render_header()

st.subheader("Analytics")

files = list_imported_files()
if not files:
    st.warning("No imported files yet.")
    st.stop()

file_options = ["All files"] + [f["file_name"] for f in files]
selected_file = st.selectbox("Choose data source", file_options)
source_file = None if selected_file == "All files" else selected_file

total, decision_df, wilaya_df, top_df = get_stats(source_file)

m1, m2 = st.columns(2)
m1.metric("Total records", total)
m2.metric("Current source", selected_file)

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Decision distribution")
    if not decision_df.empty:
        fig1 = px.pie(decision_df, names="decision", values="total", hole=0.45)
        fig1.update_layout(height=420)
        st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.markdown("### Top wilayas")
    if not wilaya_df.empty:
        fig2 = px.bar(wilaya_df, x="wilaya_fr", y="total", text_auto=True)
        fig2.update_layout(height=420)
        st.plotly_chart(fig2, use_container_width=True)

st.markdown("### Top scores")
if not top_df.empty:
    st.dataframe(top_df, use_container_width=True, hide_index=True)