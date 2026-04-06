# Import necessary libraries
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
from io import StringIO
from datetime import datetime

# --- Constants ---
ASC_HEADER_LINES = 15 # this is the number of lines before the data appears in each .asc file

# --- Page Config ---

# st.set_page_config() is used to set the page configuration and must be the first streamlit command in the script
st.set_page_config(page_title="GC Analysis Tool", layout="wide", page_icon="🧪")

# --- Custom Styles ---
# o <style> is used to apply custom CSS styles to the app
# o unsafe_allow_html=True is used to allow the app to run the CSS
# changes the style for the buttons across the whole app

# --- Custom Styles ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Outfit:wght@400;700&display=swap');

    :root {
        --primary-color: #007bff;
        --secondary-color: #6c757d;
        --success-color: #28a745;
        --info-color: #17a2b8;
        --warning-color: #ffc107;
        --danger-color: #dc3545;
        --light-color: #f8f9fa;
        --dark-color: #343a40;
        --background-color: #f0f2f6;
        --card-bg: #ffffff;
        --sidebar-bg: rgba(255, 255, 255, 0.8);
    }

    .stApp {
        background-color: var(--background-color);
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        color: #1e293b;
        font-weight: 700;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: var(--sidebar-bg);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(0,0,0,0.05);
    }

    /* Button Styling */
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        height: 3.5em;
        background: linear-gradient(135deg, #007bff 0%, #0056b3 100%);
        color: white;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0, 123, 255, 0.2);
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 123, 255, 0.3);
        background: linear-gradient(135deg, #0088ff 0%, #0066cc 100%);
    }

    .stButton>button:active {
        transform: translateY(0);
    }

    /* Card-like containers for metrics and messages */
    div.stSuccess, div.stWarning, div.stError, div.stInfo {
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        padding: 1.5rem;
    }

    div.stSuccess {
        background-color: #ecfdf5;
        color: #065f46;
        border-left: 5px solid #10b981;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #ffffff;
        border-radius: 12px 12px 0 0;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        border: 1px solid #e2e8f0;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stTabs [aria-selected="true"] {
        background-color: #007bff !important;
        color: white !important;
        border-color: #007bff !important;
    }

    /* Data Editor Styling */
    div[data-testid="stDataEditor"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.03);
    }

    /* Horizontal Rule */
    hr {
        margin: 2em 0;
        border: 0;
        border-top: 2px solid #e2e8f0;
    }

    /* Metric placeholders/baselines */
    .metric-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
        margin-bottom: 20px;
    }

    </style>
    """, unsafe_allow_html=True)

# --- Cached Processing Functions ---

@st.cache_data
# @st.cache_data is used to cache the results of the function
# This means that if the function is called with the same arguments, the cached result will be returned
# This is useful for functions that are called multiple times with the same arguments
def parse_asc_cached(file_name, file_bytes):
    """Parses .asc file content and extracts Absolute_Time from header."""
    try:
        # StringIO is used to treat the file bytes as a string (streamlit saves the file contents as binary)
        stringio = StringIO(file_bytes.decode("utf-8"))
        lines = stringio.readlines()
        
        # Search for timestamp in first 20 lines
        absolute_time = None
        for i in range(min(20, len(lines))):
            line = lines[i].strip()
            if  ' AM' in line or ' PM' in line:
                # Clean up labels
                ts_string = line.replace("Date:", "").replace("Time:", "").replace("Generated:", "").strip().strip('"')
                try:
                    absolute_time = pd.to_datetime(ts_string, format='%m/%d/%Y %I:%M:%S %p') # %m Month (zero padded), %d Day (zero padded), %Y Year (4 digit), %I Hour (12 hour clock), %M Minute, %S Second, %p AM/PM
                    break 
                except Exception:
                    continue
        
        # Data starts after 15 header lines
        data_lines = lines[ASC_HEADER_LINES:]
        
        # Initialize lists to store data
        rt = []
        area = []
        height = []
        
        # loop through lines of the file
        for line in data_lines:
            line = line.strip()
            if not line: # if line is empty then skip
                continue
            parts = line.split(',') # split line into parts by comma
            if len(parts) >= 3: # if line has at least 3 parts
                try:
                    rt.append(float(parts[0])) # append first part to rt list
                    area.append(float(parts[2])) # append third part to area list
                    height.append(float(parts[-1])) # append last part to height list
                except ValueError:
                    continue
        
        df = pd.DataFrame({
            "RT": rt, # Retention Time
            "Area": area, # Area under the curve
            "Height": height # Height of the peak
        })
        return df, absolute_time
    except Exception as e:
        return None, None

def identify_peaks(df, species_list):
    """Identifies species by top N peaks by height, then sorted by RT."""
    if df is None or df.empty:
        return None
    
    n = len(species_list)
    top_n = df.nlargest(n, 'Height') # get top N peaks by height
    sorted_peaks = top_n.sort_values('RT').reset_index(drop=True) # sort peaks by RT
    
    results = {}
    for i, species in enumerate(species_list):
        if i < len(sorted_peaks):
            results[f"{species}_Area"] = sorted_peaks.loc[i, 'Area']
            results[f"{species}_RT"] = sorted_peaks.loc[i, 'RT']
            results[f"{species}_Height"] = sorted_peaks.loc[i, 'Height']
        else:
            results[f"{species}_Area"] = np.nan
            results[f"{species}_RT"] = np.nan
            results[f"{species}_Height"] = np.nan
            
    return results

def run_reactor_ui(reactor_name):
    """Encapsulates the UI and logic for a single reactor."""
    st.markdown(f"## 🚀 {reactor_name}")
    
    # 1. Configuration
    col_cfg1, col_cfg2 = st.columns(2)
    with col_cfg1:
        blank_species_raw = st.text_input(f"Blank Species ({reactor_name})", value="H2, Ar, CO, CH4", key=f"bs_{reactor_name}")
        blank_species = [s.strip() for s in blank_species_raw.split(',') if s.strip()]
        
    with col_cfg2:
        react_species_raw = st.text_input(f"React Species ({reactor_name})", value="H2, Ar, CO, CH4, CO2, C2H4, C2H6", key=f"rs_{reactor_name}")
        react_species = [s.strip() for s in react_species_raw.split(',') if s.strip()]

    # Argon Validation
    if 'Ar' not in blank_species or 'Ar' not in react_species:
        st.error("⚠️ Argon ('Ar') is required in both lists for normalization.")
        return

    # 2. File Uploaders
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        blank_files = st.file_uploader(f"Upload Blank files ({reactor_name})", type=['asc'], accept_multiple_files=True, key=f"bf_{reactor_name}")
    with col_u2:
        react_files = st.file_uploader(f"Upload React files ({reactor_name})", type=['asc'], accept_multiple_files=True, key=f"rf_{reactor_name}")

    # Initialize session state for per-reactor storage
    if f"{reactor_name}_df_blanks" not in st.session_state:
        st.session_state[f"{reactor_name}_df_blanks"] = pd.DataFrame()
        st.session_state[f"{reactor_name}_df_reacts"] = pd.DataFrame()

    # 3. Processing Button (Decoupled)
    if st.button(f"⚙️ Process Files ({reactor_name})", key=f"btn_{reactor_name}"):
        if not blank_files or not react_files:
            st.warning("Please upload both Blank and React files.")
        else:
            with st.spinner(f"Parsing {reactor_name}..."):
                # Parse Blanks
                blanks_list = []
                for f in blank_files:
                    df, abs_time = parse_asc_cached(f.name, f.getvalue())
                    if df is not None:
                        peaks = identify_peaks(df, blank_species)
                        if peaks:
                            peaks.update({'Filename': f.name, 'Absolute_Time': abs_time, 'Include in Calc': True})
                            blanks_list.append(peaks)
                
                # Parse Reacts
                reacts_list = []
                for f in react_files:
                    df, abs_time = parse_asc_cached(f.name, f.getvalue())
                    if df is not None:
                        peaks = identify_peaks(df, react_species)
                        if peaks:
                            peaks.update({'Filename': f.name, 'Absolute_Time': abs_time, 'Include in Calc': True})
                            reacts_list.append(peaks)
                
                df_bl = pd.DataFrame(blanks_list)
                df_re = pd.DataFrame(reacts_list)
                
                # Pre-calculate initial Elapsed Time for the UI
                if not df_bl.empty:
                    min_t = df_bl['Absolute_Time'].min()
                    df_bl['Elapsed_Time_Hrs'] = (df_bl['Absolute_Time'] - min_t).dt.total_seconds() / 3600.0 if pd.notnull(min_t) else 0.0
                if not df_re.empty:
                    min_t = df_re['Absolute_Time'].min()
                    df_re['Elapsed_Time_Hrs'] = (df_re['Absolute_Time'] - min_t).dt.total_seconds() / 3600.0 if pd.notnull(min_t) else 0.0
                
                st.session_state[f"{reactor_name}_df_blanks"] = df_bl
                st.session_state[f"{reactor_name}_df_reacts"] = df_re
                st.success(f"{reactor_name} Processing Complete!")

    # 4. Reactive Section (Editor -> Calc -> Display)
    if not st.session_state[f"{reactor_name}_df_blanks"].empty:
        st.markdown("---")
        
        # A. Blank Data Editor
        st.markdown("### 📋 Blank Runs")
        st.info("Filter your blank runs here. The baseline will update automatically.")
        
        # Define columns to show and hide
        blank_display_cols = ["Include in Calc", "Elapsed_Time_Hrs"] + \
                             [f"{s}_RT" for s in blank_species] + \
                             [f"{s}_Area" for s in blank_species] + \
                             ["Filename"]
        
        # Hide internal-only columns by setting to None in config
        all_blank_cols = st.session_state[f"{reactor_name}_df_blanks"].columns
        blank_config = {c: None for c in all_blank_cols if c not in blank_display_cols}
        
        df_blanks_edited = st.data_editor(
            st.session_state[f"{reactor_name}_df_blanks"],
            key=f"ed_bl_{reactor_name}",
            use_container_width=True, hide_index=True,
            column_order=blank_display_cols,
            column_config=blank_config,
            disabled=[c for c in all_blank_cols if c != 'Include in Calc']
        )
        # Update state immediately
        st.session_state[f"{reactor_name}_df_blanks"] = df_blanks_edited

        # B. Baseline Calculation (Reactive)
        active_blanks = df_blanks_edited[df_blanks_edited['Include in Calc'] == True]
        if not active_blanks.empty:
            active_blanks = active_blanks.copy()
            # Calculate Ratio for each row based on active selection
            active_blanks['CO_Ar_Ratio'] = active_blanks['CO_Area'] / active_blanks['Ar_Area']
            baseline = active_blanks['CO_Ar_Ratio'].mean()
            st.markdown(f"""
                <div class="metric-card">
                    <h3 style="margin-top:0;">📊 Current Baseline (CO/Ar)</h3>
                    <p style="font-size: 2rem; font-weight: 700; color: #007bff; margin: 0;">{baseline:.4f}</p>
                    <p style="color: #64748b; font-size: 0.9rem;">Calculated from {len(active_blanks)} active runs</p>
                </div>
            """, unsafe_allow_html=True)
        else:
            baseline = 1.0
            st.warning("No active blanks. Baseline defaulting to 1.0.")

        # C. React Data Editor
        st.markdown("### 📋 React Runs")
        st.info("Filter your reaction runs below. Charts and conversions will update in real-time.")
        
        # Define columns to show and hide
        # Note: We use the same name "Elapsed_Time_Hrs" in the editor
        react_display_cols = ["Include in Calc", "Elapsed_Time_Hrs"] + \
                             [f"{s}_RT" for s in react_species] + \
                             [f"{s}_Area" for s in react_species] + \
                             ["Filename"]
        
        all_react_cols = st.session_state[f"{reactor_name}_df_reacts"].columns
        react_config = {c: None for c in all_react_cols if c not in react_display_cols}
        
        df_reacts_edited = st.data_editor(
            st.session_state[f"{reactor_name}_df_reacts"],
            key=f"ed_re_{reactor_name}",
            use_container_width=True, hide_index=True,
            column_order=react_display_cols,
            column_config=react_config,
            disabled=[c for c in all_react_cols if c != 'Include in Calc']
        )
        st.session_state[f"{reactor_name}_df_reacts"] = df_reacts_edited

        # D. Dynamic Relative Time & Conversion Calculation (Reactive)
        # 1. Filter active react rows
        active_reacts = df_reacts_edited[df_reacts_edited['Include in Calc'] == True].copy()
        
        if not active_reacts.empty:
            # 2. Dynamic Min_Active_Time
            min_active_time = active_reacts['Absolute_Time'].min()
            
            # 3. Calculate Relative Time & xCO for ALL rows (to keep table consistent if needed)
            # But we apply shifts based on MIN of ACTIVE
            df_reacts_all = df_reacts_edited.copy()
            if pd.notnull(min_active_time):
                df_reacts_all['Elapsed_Time_Hrs'] = (df_reacts_all['Absolute_Time'] - min_active_time).dt.total_seconds() / 3600.0
            else:
                df_reacts_all['Elapsed_Time_Hrs'] = 0.0
            
            df_reacts_all['xCO'] = 1 - ((df_reacts_all['CO_Area'] / df_reacts_all['Ar_Area']) / baseline)
            
            # 4. Filter again for plotting
            df_plot = df_reacts_all[df_reacts_all['Include in Calc'] == True].copy()

            # E. Plotting
            st.markdown("### 📊 Dynamic Analysis Chart")
            metric_map = {
                'Conversion (xCO)': 'xCO',
                'Peak Area': '_Area',
                'Retention Time (RT)': '_RT',
                'Peak Height': '_Height'
            }
            sel_metric = st.selectbox("Y-Axis Metric", options=list(metric_map.keys()), key=f"met_{reactor_name}")
            y_col = metric_map[sel_metric]
            
            if y_col.startswith('_'): # Species specific
                sel_sp = st.selectbox("Species", options=react_species, key=f"sp_{reactor_name}")
                y_col = f"{sel_sp}{y_col}"
            
            fig = px.line(df_plot, x='Elapsed_Time_Hrs', y=y_col, 
                         title=f"{reactor_name} Experiment: {sel_metric} Over Time",
                         labels={'Elapsed_Time_Hrs': 'Hours on Stream', y_col: sel_metric},
                         markers=True, hover_data=['Filename', 'Absolute_Time'])
            
            # Apply Custom Y-Axis Range if enabled
            if st.session_state.custom_y_range:
                fig.update_yaxes(range=[st.session_state.y_min, st.session_state.y_max])

            # Apply Custom X-Axis Range if enabled
            if st.session_state.custom_x_range:
                fig.update_xaxes(range=[st.session_state.x_min, st.session_state.x_max])
                
            fig.update_layout(template="plotly_white")
            st.plotly_chart(fig, use_container_width=True)

            # F. Downloads
            st.markdown("### 📥 Export & Share")
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.download_button(f"React Results (CSV)", df_reacts_all.to_csv(index=False).encode('utf-8'), f"{reactor_name}_reacts.csv", "text/csv", key=f"dlr_{reactor_name}")
            with col_d2:
                st.download_button(f"Blank Results (CSV)", df_blanks_edited.to_csv(index=False).encode('utf-8'), f"{reactor_name}_blanks.csv", "text/csv", key=f"dlb_{reactor_name}")

# --- Main UI ---
st.title("🧪 GC Catalyst Analysis")
st.markdown("##### Modern Gas Chromatography Analysis Platform")

# --- Sidebar Controls ---
st.sidebar.title("🛠️ Settings")
st.sidebar.info("Upload your .asc files and define species to begin. 'Ar' is required as internal standard.")

st.sidebar.markdown("---")
st.sidebar.header("📊 Axis Settings")

# Y-Axis Range
st.session_state.custom_y_range = st.sidebar.checkbox("Custom Y-Axis Range", value=False)
if st.session_state.custom_y_range:
    st.session_state.y_min = st.sidebar.number_input("Y-Min", value=0.0)
    st.session_state.y_max = st.sidebar.number_input("Y-Max", value=1.0)

# X-Axis Range
st.session_state.custom_x_range = st.sidebar.checkbox("Custom X-Axis Range", value=False)
if st.session_state.custom_x_range:
    st.session_state.x_min = st.sidebar.number_input("X-Min (Hrs)", value=0.0)
    st.session_state.x_max = st.sidebar.number_input("X-Max (Hrs)", value=10.0)

tab1, tab2 = st.tabs(["Reactor A", "Reactor B"])
with tab1: run_reactor_ui("Reactor A")
with tab2: run_reactor_ui("Reactor B")
