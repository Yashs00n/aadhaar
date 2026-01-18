import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import glob
import os

# Set page config
st.set_page_config(
    page_title="One Nation One ID ONE LIFE",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stCard {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #4F46E5;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #111827;
    }
    .metric-label {
        font-size: 14px;
        color: #6B7280;
    }
    h1, h2, h3 {
        color: #1F2937;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and merge data from CSV files."""
    data_dir = "."  # Current directory
    
    # Helper to load all chunks for a pattern
    def load_chunks(pattern):
        files = glob.glob(os.path.join(data_dir, pattern))
        if not files:
            return pd.DataFrame()
        dfs = []
        for f in files:
            try:
                # Read specific columns if needed, or all
                df = pd.read_csv(f)
                dfs.append(df)
            except Exception as e:
                st.error(f"Error reading {f}: {e}")
        if dfs:
            return pd.concat(dfs, ignore_index=True)
        return pd.DataFrame()

    with st.spinner('Loading data... This may take a moment.'):
        # Load datasets
        df_demo = load_chunks("api_data_aadhar_demographic_*.csv")
        df_bio = load_chunks("api_data_aadhar_biometric_*.csv")
        df_enrol = load_chunks("api_data_aadhar_enrolment_*.csv")

        # Standardize join keys
        join_keys = ['date', 'state', 'district', 'pincode']
        
        # Ensure date format is consistent
        for df in [df_demo, df_bio, df_enrol]:
            if not df.empty and 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
            # Ensure pincode is string
            if not df.empty and 'pincode' in df.columns:
                df['pincode'] = df['pincode'].astype(str)

        # Merge Logic
        # We start with the largest or most granular. Assuming Enrolment might be the base or we merge all.
        # Outer merge is safest to keep all data points.
        
        # Merge Demo and Bio
        if not df_demo.empty and not df_bio.empty:
            df_merged = pd.merge(df_demo, df_bio, on=join_keys, how='outer', suffixes=('_demo', '_bio'))
        elif not df_demo.empty:
            df_merged = df_demo
        else:
            df_merged = df_bio # Fallback
            
        # Merge Enrolment
        if not df_enrol.empty:
            if not df_merged.empty:
                df_merged = pd.merge(df_merged, df_enrol, on=join_keys, how='outer')
            else:
                df_merged = df_enrol
        
        return df_merged

@st.cache_data
def load_unified_data():
    """Load the synthetic Unified Identity data."""
    data_dir = "./mock_data"
    try:
        df_cit = pd.read_csv(os.path.join(data_dir, "unified_citizens.csv"))
        df_bank = pd.read_csv(os.path.join(data_dir, "unified_bank.csv"))
        df_dl = pd.read_csv(os.path.join(data_dir, "unified_dl.csv"))
        df_health = pd.read_csv(os.path.join(data_dir, "unified_health.csv"))
        return df_cit, df_bank, df_dl, df_health
    except Exception as e:
        return None, None, None, None

# --- NAVIGATION ---
page = st.sidebar.radio("Navigate", ["One Nation One ID ONE LIFE", "Dashboard Overview"])

# Date Range (Global Placeholders)
start_date, end_date = None, None
selected_states, selected_districts = [], []

# Additional Navigation Logic moved inside pages to allow lazy loading

if page == "One Nation One ID ONE LIFE":
    st.title("One Nation One ID ONE LIFE")
    st.markdown("Search for a citizen to view their Unified Digital Identity and linked services.")
    
    df_cit, df_bank, df_dl, df_health = load_unified_data()
    
    if df_cit is None:
        st.error("Unified Data not found. Please generate the data first.")
    else:
        # Search Bar
        col_search, col_btn = st.columns([3, 1])
        with col_search:
            search_query = st.text_input("Search by Name or Unified ID", "")
        with col_btn:
            st.write("") # Spacer
            st.write("")
            random_btn = st.button("🎲 Random Profile")
        
        selected_user = None
        
        if random_btn:
            selected_user = df_cit.sample(1).iloc[0]
            st.success(f"Selected Random User: {selected_user['Name']}")
        
        elif search_query:
            # Filter
            res = df_cit[df_cit['Name'].str.contains(search_query, case=False, na=False) | 
                         df_cit['Unified_ID'].str.contains(search_query, case=False, na=False)]
            
            if res.empty:
                st.warning("No records found.")
            else:
                selected_user = res.iloc[0] # Take first match

        if selected_user is not None:
            uid = selected_user['Unified_ID']
            
            # --- Profile Header ---
            st.markdown("### Core Identity")
            p1, p2, p3 = st.columns([1, 2, 1])
            with p1:
                st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=150)
            with p2:
                st.success(f"**Unified ID:** {uid}")
                st.write(f"**Name:** {selected_user['Name']}")
                st.write(f"**DOB/Age:** {selected_user['Age']} years")
                st.write(f"**Gender:** {selected_user['Gender']}")
                st.write(f"**Location:** {selected_user['City']}, {selected_user['State']}")
            with p3:
                st.metric("Trust Score", "98/100", delta="Verified")

            st.markdown("---")
            
            # --- Linked Services Grid ---
            st.subheader("Linked Services (Interoperability)")
            
            l1, l2, l3 = st.columns(3)
            
            # 1. Banking
            with l1:
                st.info("💰 **Banking**")
                bank_rec = df_bank[df_bank['Unified_ID'] == uid]
                if not bank_rec.empty:
                    b = bank_rec.iloc[0]
                    st.write(f"**Bank:** {b['Bank_Name']}")
                    st.write(f"**Acct:** {b['Account_Number']}")
                    st.write(f"**Status:** Active ✅")
                else:
                    st.warning("No Bank Account Linked")

            # 2. Transport
            with l2:
                st.warning("🚗 **Transport (DL)**")
                dl_rec = df_dl[df_dl['Unified_ID'] == uid]
                if not dl_rec.empty:
                    d = dl_rec.iloc[0]
                    st.write(f"**DL No:** {d['DL_Number']}")
                    st.write(f"**Class:** {d['Vehicle_Class']}")
                    st.write(f"**Valid Until:** {d['Validity']}")
                else:
                    st.error("No Driving License Linked")

            # 3. Health
            with l3:
                st.error("🏥 **Healthcare (ABHA)**")
                hl_rec = df_health[df_health['Unified_ID'] == uid]
                if not hl_rec.empty:
                    h = hl_rec.iloc[0]
                    st.write(f"**ABHA:** {h['ABHA_Number']}")
                    st.write(f"**Blood:** {h['Blood_Group']}")
                else:
                    st.warning("No Health ID Linked")

            # --- Access Logs (Mock) ---
            with st.expander("View Access Logs (Privacy & Governance)"):
                st.table(pd.DataFrame({
                    "Timestamp": ["2023-10-01 10:00", "2023-10-05 14:30", "2025-01-10 09:15"],
                    "Requester": ["HDFC Bank", "Traffic Police", "Apollo Hospital"],
                    "Purpose": ["KYC Update", "License Check", "OPD Registration"],
                    "Access Granted": ["Yes", "Yes", "Yes"]
                }))

elif page == "Dashboard Overview":
    # --- MAIN DASHBOARD ---
    st.title("Aadhar Analytics Dashboard")
    st.markdown("Interactive analysis of Demographic, Biometric, and Enrolment trends across India.")

    # Load Data conditionally
    with st.spinner("Loading Analytics Data..."):
        df = load_data()

    if df.empty:
        st.info("⚠️ Analytics data not found (Large files excluded from repo). Please check the 'One Nation One ID' tab for the prototype demo.")
    else:
        # --- FILTERS (Specific to Dashboard) ---
        st.sidebar.header("Filter Data")
        
        min_date = df['date'].min()
        max_date = df['date'].max()
        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if len(date_range) == 2:
            start_date, end_date = date_range
            df_filtered = df[(df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))]
        else:
            df_filtered = df

        all_states = sorted(df['state'].dropna().unique())
        selected_states = st.sidebar.multiselect("Select State", all_states, default=all_states[:1] if all_states else None)

        if selected_states:
            df_filtered = df_filtered[df_filtered['state'].isin(selected_states)]
            
        available_districts = sorted(df_filtered['district'].dropna().unique())
        selected_districts = st.sidebar.multiselect("Select District", available_districts)

        if selected_districts:
            df_filtered = df_filtered[df_filtered['district'].isin(selected_districts)]

        # 1. Key Metrics
        st.subheader("Overview")
        col1, col2, col3, col4 = st.columns(4)

        # Calculate metrics (Handling NaN with fillna(0))
        total_enrolments = df_filtered[['age_0_5', 'age_5_17', 'age_18_greater']].fillna(0).sum().sum()
        total_demo_updates = df_filtered[['demo_age_5_17', 'demo_age_17_']].fillna(0).sum().sum()
        total_bio_updates = df_filtered[['bio_age_5_17', 'bio_age_17_']].fillna(0).sum().sum()
        unique_districts = df_filtered['district'].nunique()

        def metric_card(label, value, color="#4F46E5"):
            return f"""
            <div class="metric-card" style="border-left-color: {color};">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value:,.0f}</div>
            </div>
            """

        with col1:
            st.markdown(metric_card("Total Enrolments", total_enrolments, "#10B981"), unsafe_allow_html=True)
        with col2:
            st.markdown(metric_card("Demographic Updates", total_demo_updates, "#3B82F6"), unsafe_allow_html=True)
        with col3:
            st.markdown(metric_card("Biometric Updates", total_bio_updates, "#F59E0B"), unsafe_allow_html=True)
        with col4:
            st.markdown(metric_card("Active Districts", unique_districts, "#8B5CF6"), unsafe_allow_html=True)

        st.markdown("---")

        # 2. Time Series Analysis
        st.subheader("Trends Over Time")
        tab1, tab2, tab3 = st.tabs(["Enrolments", "Demographic Updates", "Biometric Updates"])

        # Aggregate by date
        daily_data = df_filtered.groupby('date').sum(numeric_only=True).reset_index()

        with tab1:
            fig_enrol = px.line(daily_data, x='date', y=['age_0_5', 'age_5_17', 'age_18_greater'],
                                title="Enrolment Trends by Age Group",
                                labels={'value': 'Count', 'variable': 'Age Group'},
                                color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_enrol.update_layout(xaxis_title="Date", yaxis_title="Number of Enrolments")
            st.plotly_chart(fig_enrol, use_container_width=True)

        with tab2:
            fig_demo = px.line(daily_data, x='date', y=['demo_age_5_17', 'demo_age_17_'],
                               title="Demographic Updates Trends",
                               labels={'value': 'Count', 'variable': 'Category'},
                               color_discrete_sequence=px.colors.qualitative.Safe)
            st.plotly_chart(fig_demo, use_container_width=True)

        with tab3:
            fig_bio = px.line(daily_data, x='date', y=['bio_age_5_17', 'bio_age_17_'],
                              title="Biometric Updates Trends",
                              labels={'value': 'Count', 'variable': 'Category'},
                              color_discrete_sequence=px.colors.qualitative.Vivid)
            st.plotly_chart(fig_bio, use_container_width=True)

        # 3. Geographical Analysis
        st.subheader("Geographical Distribution")
        col_geo1, col_geo2 = st.columns(2)

        # Group by State
        state_data = df_filtered.groupby('state').sum(numeric_only=True).reset_index()
        state_data['Total Enrolment'] = state_data[['age_0_5', 'age_5_17', 'age_18_greater']].sum(axis=1)
        state_data['Total Updates'] = state_data[['demo_age_5_17', 'demo_age_17_', 'bio_age_5_17', 'bio_age_17_']].sum(axis=1)

        with col_geo1:
            fig_state_enrol = px.bar(state_data.sort_values("Total Enrolment", ascending=False).head(10), 
                                     x='Total Enrolment', y='state', orientation='h',
                                     title="Top 10 States by Enrolment",
                                     color='Total Enrolment', color_continuous_scale='Viridis')
            st.plotly_chart(fig_state_enrol, use_container_width=True)

        with col_geo2:
            fig_state_updates = px.bar(state_data.sort_values("Total Updates", ascending=False).head(10), 
                                       x='Total Updates', y='state', orientation='h',
                                       title="Top 10 States by Updates (Demo + Bio)",
                                       color='Total Updates', color_continuous_scale='Magma')
            st.plotly_chart(fig_state_updates, use_container_width=True)

        # 4. Detailed Data View
        with st.expander("View Raw Data"):
            st.dataframe(df_filtered.head(100), use_container_width=True)
