import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from scipy import stats

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Parasitology Analysis Suite", page_icon="🔬", layout="wide")

# --- LOGIN CREDENTIALS (Edit these to set your own username & password) ---
VALID_USERS = {
    "admin": "parasite2026",
    "researcher": "lab1234"
}

# --- AUTHENTICATION FUNCTION ---
def check_login():
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if not st.session_state["authenticated"]:
        st.title("🔬 Parasitology Data Analysis & Reporting Suite")
        st.subheader("Researcher Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Log In")
            
            if submit:
                if username in VALID_USERS and VALID_USERS[username] == password:
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = username
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
        st.info("Default login — Username: `admin` | Password: `parasite2026`")
        return False
    return True

# --- SAMPLE DATA GENERATOR ---
def get_sample_data():
    return pd.DataFrame({
        "Sample_ID": [f"SMP-{101+i}" for i in range(15)],
        "Location": ["Site A (Highland)", "Site A (Highland)", "Site B (Lowland)", "Site B (Lowland)", "Site C (Riverine)"] * 3,
        "Time_Date": ["2026-10-01", "2026-10-01", "2026-10-05", "2026-10-05", "2026-10-12"] * 3,
        "Technique": ["McMaster", "McMaster", "Kato-Katz", "Sedimentation", "Flotation"] * 3,
        "Strongyles_EPG":,
        "Coccidia_OPG":,
        "Fasciola_EPG": [0, 0, 50, 150, 200, 0, 0, 100, 50, 0, 0, 0, 50, 100, 250]
    })

# --- METHODOLOGY DIAGRAM GENERATOR ---
def draw_methodology_diagram(n_samples, techniques, locations):
    fig, ax = plt.subplots(figsize=(10, 2.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")

    steps = [
        ("1. Field Collection", f"n = {n_samples} samples\n{len(locations)} Location(s)", "#e3f2fd", "#1565c0"),
        ("2. Lab Processing", f"Techniques:\n{', '.join(techniques[:2])}", "#e8f5e9", "#2e7d32"),
        ("3. Microscopy & EPG", "Ova/Oocyst ID &\nQuantitative Count", "#fff3e0", "#ef6c00"),
        ("4. Epidemiological Stats", "Prevalence, Intensity,\nCo-infection & p-values", "#f3e5f5", "#6a1b9a")
    ]

    x_positions = [0.3, 2.8, 5.3, 7.8]
    for i, (title, desc, facecolor, edgecolor) in enumerate(steps):
        box = patches.FancyBboxPatch((x_positions[i], 0.6), 1.9, 1.8,
                                     boxstyle="round,pad=0.1", facecolor=facecolor, edgecolor=edgecolor, linewidth=2)
        ax.add_patch(box)
        ax.text(x_positions[i] + 0.95, 1.85, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=edgecolor)
        ax.text(x_positions[i] + 0.95, 1.15, desc, ha="center", va="center", fontsize=8, color="#212121")
        
        if i < len(steps) - 1:
            ax.annotate("", xy=(x_positions[i+1] - 0.15, 1.5), xytext=(x_positions[i] + 2.05, 1.5),
                        arrowprops=dict(arrowstyle="->", lw=2, color="#555555"))

    plt.tight_layout()
    return fig

# --- MAIN APPLICATION ---
if check_login():
    st.sidebar.success(f"Logged in as: **{st.session_state['username']}**")
    if st.sidebar.button("Log Out"):
        st.session_state["authenticated"] = False
        st.rerun()

    st.title("🔬 Complete Parasitology Analysis & Reporting Suite")
    st.markdown("Upload your dataset or edit the interactive table below to generate **graphs, methodology illustrations, and statistical deductions**.")

    st.sidebar.header("1. Data Input")
    uploaded_file = st.sidebar.file_uploader("Upload CSV Dataset", type=["csv"])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    else:
        st.sidebar.info("Using built-in sample dataset. Upload a CSV or edit cells directly.")
        df = get_sample_data()

    st.subheader("📋 Dataset Editor (Sample ID, Location, Time, Technique & Counts)")
    edited_df = st.data_editor(df, num_rows="dynamic", use_container_width=True)

    meta_cols = ["Sample_ID", "Location", "Time_Date", "Technique"]
    parasite_cols = [c for c in edited_df.columns if c not in meta_cols and pd.api.types.is_numeric_dtype(edited_df[c])]

    if len(parasite_cols) == 0:
        st.warning("Please ensure your dataset has at least one numeric parasite count column (e.g., Strongyles_EPG).")
        st.stop()

    n_total = len(edited_df)
    edited_df["Total_Parasite_Load"] = edited_df[parasite_cols].sum(axis=1)
    edited_df["Species_Richness"] = (edited_df[parasite_cols] > 0).sum(axis=1)
    edited_df["Infected"] = edited_df["Species_Richness"] > 0

    overall_prevalence = (edited_df["Infected"].sum() / n_total * 100) if n_total > 0 else 0
    single_inf = (edited_df["Species_Richness"] == 1).sum()
    co_inf = (edited_df["Species_Richness"] > 1).sum()

    st.divider()
    st.subheader("📊 Epidemiological Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Samples (n)", n_total)
    m2.metric("Overall Prevalence", f"{overall_prevalence:.1f}%")
    m3.metric("Single Infections", f"{single_inf} ({single_inf/n_total*100:.1f}%)")
    m4.metric("Co-infections (≥2 spp.)", f"{co_inf} ({co_inf/n_total*100:.1f}%)")

    tab1, tab2, tab3 = st.tabs(["📈 Graphs & Visualizations", "🧬 Methodology & Workflow Illustration", "📝 Automated Statistical Deductions"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Parasite Prevalence by Species (%)**")
            prev_data = {p: (edited_df[p] > 0).sum() / n_total * 100 for p in parasite_cols}
            fig1, ax1 = plt.subplots(figsize=(6, 4))
            bars = ax1.bar(prev_data.keys(), prev_data.values(), color="#1976d2")
            ax1.set_ylabel("Prevalence (%)")
            ax1.set_ylim(0, 105)
            plt.xticks(rotation=25, ha="right")
            for bar in bars:
                yval = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2, yval + 2, f"{yval:.1f}%", ha="center", fontsize=9)
            plt.tight_layout()
            st.pyplot(fig1)

        with col2:
            st.markdown("**Mean Intensity (EPG/OPG in Infected Hosts)**")
            intensity_data = {}
            for p in parasite_cols:
                infected_vals = edited_df[edited_df[p] > 0][p]
                intensity_data[p] = infected_vals.mean() if len(infected_vals) > 0 else 0
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            bars2 = ax2.bar(intensity_data.keys(), intensity_data.values(), color="#388e3c")
            ax2.set_ylabel("Mean Intensity (EPG / OPG)")
            plt.xticks(rotation=25, ha="right")
            for bar in bars2:
                yval = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2, yval + (max(intensity_data.values())*0.02 + 1), f"{yval:.0f}", ha="center", fontsize=9)
            plt.tight_layout()
            st.pyplot(fig2)

        col3, col4 = st.columns(2)
        if "Location" in edited_df.columns:
            with col3:
                st.markdown("**Prevalence by Location (%)**")
                loc_prev = edited_df.groupby("Location")["Infected"].mean() * 100
                fig3, ax3 = plt.subplots(figsize=(6, 4))
                loc_prev.plot(kind="bar", ax=ax3, color="#f57c00")
                ax3.set_ylabel("Prevalence (%)")
                ax3.set_ylim(0, 105)
                plt.xticks(rotation=25, ha="right")
                plt.tight_layout()
                st.pyplot(fig3)

        if "Technique" in edited_df.columns:
            with col4:
                st.markdown("**Mean Total Load by Diagnostic Technique**")
                tech_load = edited_df.groupby("Technique")["Total_Parasite_Load"].mean()
                fig4, ax4 = plt.subplots(figsize=(6, 4))
                tech_load.plot(kind="bar", ax=ax4, color="#7b1fa2")
                ax4.set_ylabel("Mean Total Count")
                plt.xticks(rotation=25, ha="right")
                plt.tight_layout()
                st.pyplot(fig4)

    with tab2:
        st.markdown("### Visual Study Workflow")
        unique_techs = edited_df["Technique"].dropna().unique().tolist() if "Technique" in edited_df.columns else ["Standard Microscopy"]
        unique_locs = edited_df["Location"].dropna().unique().tolist() if "Location" in edited_df.columns else ["Study Site"]
        fig_method = draw_methodology_diagram(n_total, unique_techs, unique_locs)
        st.pyplot(fig_method)

        st.markdown("### Draft Methodology Section (Copy-Ready)")
        time_range = f"between {edited_df['Time_Date'].min()} and {edited_df['Time_Date'].max()}" if "Time_Date" in edited_df.columns else "during the study period"
        methodology_text = (
            f"A cross-sectional parasitological investigation was conducted on a total of N = {n_total} biological samples "
            f"collected across {len(unique_locs)} sampling location(s) ({', '.join(map(str, unique_locs))}) {time_range}. "
            f"Each specimen was cataloged with a unique Sample ID and processed using {', '.join(map(str, unique_techs))} "
            f"to identify and quantify {', '.join(parasite_cols)}. Epidemiological metrics—including overall and species-specific "
            f"prevalence (%), mean intensity (parasite count per infected host), and single versus multi-species co-infection rates—"
