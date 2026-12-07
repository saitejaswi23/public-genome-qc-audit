"""Streamlit dashboard for the B. pseudomallei South Asia genome QC audit.
Run:  streamlit run app/dashboard.py
"""
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Genome QC audit", layout="wide")
st.title("B. pseudomallei South Asia: public genome QC audit")
st.caption("64 public assemblies (NCBI). QUAST, skani and CheckM2 were run by me and compared with NCBI's values.")

@st.cache_data
def load():
    con = sqlite3.connect("results/genomeqc.db")
    df = pd.read_sql_query("select * from assemblies", con)
    con.close()
    return df

df = load()
levels = st.sidebar.multiselect("Assembly level", sorted(df.assembly_level.unique()),
                                default=sorted(df.assembly_level.unique()))
countries = st.sidebar.multiselect("Country", sorted(df.country.dropna().unique()),
                                   default=sorted(df.country.dropna().unique()))
f = df[df.assembly_level.isin(levels) & df.country.isin(countries)]

a, b, c = st.columns(3)
a.metric("Genomes", len(f))
b.metric("Complete genomes", f"{(f.assembly_level == 'Complete Genome').mean() * 100:.0f}%" if len(f) else "n/a")
c.metric("Median N50 (Mb)", f"{f.n50.median() / 1e6:.2f}" if len(f) else "n/a")

left, right = st.columns(2)
g = f.groupby(["submitter", "assembly_level"]).size().reset_index(name="genomes")
left.subheader("1. Who submitted the genomes")
left.plotly_chart(px.bar(g, x="genomes", y="submitter", color="assembly_level", orientation="h"),
                  use_container_width=True)
right.subheader("2. Contiguity (N50, log scale)")
right.plotly_chart(px.box(f, x="assembly_level", y="n50", log_y=True, points="all",
                          hover_data=["accession", "submitter"]), use_container_width=True)

left2, right2 = st.columns(2)
left2.subheader("3. CheckM2 vs NCBI contamination (%)")
fig = px.scatter(f, x="ncbi_checkm_contamination", y="checkm2_contamination",
                 color="assembly_level", hover_data=["accession", "submitter"])
top = float(max(f.ncbi_checkm_contamination.max(), f.checkm2_contamination.max())) if len(f) else 1
fig.add_shape(type="line", x0=0, y0=0, x1=top, y1=top, line=dict(dash="dot"))
left2.plotly_chart(fig, use_container_width=True)
right2.subheader("4. Country and lab overlap")
right2.plotly_chart(px.treemap(f, path=["country", "submitter"]), use_container_width=True)

st.subheader("Limitations")
st.markdown("""
- Country is confounded with the submitting lab (47 of 64 genomes come from one institution), so no country-level quality conclusions.
- All 64 genomes pass NCBI and CheckM2 thresholds, so differences are in contiguity, not pass/fail.
- 9 'Complete' genomes are recorded as short-read only; their completeness is not independently verified.
""")
st.dataframe(f[["accession", "country", "submitter", "assembly_level", "contigs", "n50",
                "ncbi_checkm_completeness", "checkm2_completeness",
                "ncbi_checkm_contamination", "checkm2_contamination"]])
