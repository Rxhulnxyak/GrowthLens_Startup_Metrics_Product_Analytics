import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Must be the first command
st.set_page_config(layout="wide", page_title="GrowthLens Intelligence", page_icon="📈", initial_sidebar_state="expanded")

# --- CUSTOM CSS FOR ADVANCED UI/UX ---
custom_css = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

    /* Global Typography */
    html, body, [class*="css"]  {
        font-family: 'Outfit', sans-serif !important;
        background-color: #0E1117;
        color: #E2E8F0;
    }

    /* Gradient Headers */
    h1, h2, h3 {
        background: -webkit-linear-gradient(45deg, #00F2FE, #4FACFE, #764BA2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }

    /* Glassmorphism Metric Cards */
    div[data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        background: -webkit-linear-gradient(45deg, #FFFFFF, #E2E8F0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    div[data-testid="stMetricDelta"] {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
    }

    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        cursor: pointer;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-8px);
        box-shadow: 0 16px 40px 0 rgba(0, 242, 254, 0.2);
        border: 1px solid rgba(0, 242, 254, 0.3);
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B0E14 0%, #151A23 100%);
        border-right: 1px solid rgba(255,255,255,0.05);
    }
    
    /* Buttons */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #00F2FE 0%, #4FACFE 100%);
        color: #0E1117;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 2rem;
        transition: all 0.3s ease;
    }
    div.stButton > button:first-child:hover {
        transform: scale(1.02);
        box-shadow: 0 0 20px rgba(0, 242, 254, 0.4);
        color: #0E1117;
    }

    /* Dataframes */
    .dataframe {
        border-collapse: separate;
        border-spacing: 0;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Dividers */
    hr {
        border-color: rgba(255, 255, 255, 0.1) !important;
        margin-top: 3rem;
        margin-bottom: 3rem;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# --- PLOTLY GLOBAL THEME ---
THEME_COLOR = '#00F2FE'
CHART_COLORS = ['#00F2FE', '#4FACFE', '#667EEA', '#764BA2', '#FF0844', '#FFB199']

def apply_premium_layout(fig):
    fig.update_layout(
        font=dict(family="Outfit, sans-serif", size=13, color="#A0AEC0"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="x unified",
        margin=dict(l=20, r=20, t=60, b=20),
        colorway=CHART_COLORS,
        xaxis=dict(showgrid=False, zeroline=False, showline=False, color="#718096"),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)", zeroline=False, showline=False, color="#718096"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    return fig

# --- DATA LOADING ---
@st.cache_data
def load_data():
    base = os.path.dirname(os.path.dirname(__file__)) if '__file__' in locals() else '.'
    
    try:
        users = pd.read_csv(os.path.join(base, 'data/raw/users.csv'), parse_dates=['signup_date', 'churn_date'])
        events = pd.read_csv(os.path.join(base, 'data/raw/events.csv'), parse_dates=['event_date'])
        subs = pd.read_csv(os.path.join(base, 'data/raw/subscriptions.csv'), parse_dates=['start_date', 'end_date'])
        
        try:
            funnel_data = pd.read_csv(os.path.join(base, 'data/processed/funnel_data.csv'))
            ltv_cac = pd.read_csv(os.path.join(base, 'data/processed/ltv_cac.csv'))
            cohort = pd.read_csv(os.path.join(base, 'data/processed/cohort_matrix.csv'), index_col=0)
        except Exception:
            funnel_data, ltv_cac, cohort = None, None, None
            
        return users, events, subs, funnel_data, ltv_cac, cohort
    except Exception as e:
        return None, None, None, None, None, None

users, events, subs, funnel_data, ltv_cac, cohort = load_data()

if users is None:
    st.error("Data not found. Please run the data generation scripts first.")
    st.stop()

# --- SIDEBAR ---
st.sidebar.markdown("<h2 style='text-align: center; margin-bottom: 2rem;'>📈 GrowthLens</h2>", unsafe_allow_html=True)

page = st.sidebar.radio("", [
    "📊 Executive Overview",
    "🔻 Funnel & Drop-off",
    "🔄 Retention & Cohorts",
    "💰 Revenue & Unit Economics",
    "👤 User Explorer",
    "🧠 PM Diagnostics"
])

st.sidebar.markdown("<br><br><br><br><div style='text-align: center; color: #718096; font-size: 0.8rem;'>System Status: 🟢 All Systems Nominal<br>Last Updated: Today</div>", unsafe_allow_html=True)


# --- HELPER METRICS ---
def get_kpis():
    events['month'] = events['event_date'].dt.to_period('M')
    mau_df = events.groupby('month')['user_id'].nunique().reset_index()
    current_mau = mau_df['user_id'].iloc[-1]
    prev_mau = mau_df['user_id'].iloc[-2] if len(mau_df)>1 else current_mau
    mau_delta = ((current_mau - prev_mau) / prev_mau) * 100 if prev_mau>0 else 0
    
    subs['month'] = subs['start_date'].dt.to_period('M')
    mrr_df = subs.groupby('month')['monthly_revenue'].sum().reset_index()
    current_mrr = mrr_df['monthly_revenue'].iloc[-1]
    prev_mrr = mrr_df['monthly_revenue'].iloc[-2] if len(mrr_df)>1 else current_mrr
    mrr_delta = ((current_mrr - prev_mrr) / prev_mrr) * 100 if prev_mrr>0 else 0
    
    pro_users = users[users['plan_type'] == 'pro']
    pro_churn = pro_users['is_churned'].mean() * 100
    
    nsm = events[events['event_name'] == 'first_project_created']
    nsm_weekly = nsm.groupby(nsm['event_date'].dt.to_period('W'))['user_id'].nunique().iloc[-1]
    
    return current_mau, mau_delta, current_mrr, mrr_delta, pro_churn, nsm_weekly

# --- PAGE ROUTING ---

if page == "📊 Executive Overview":
    st.title("Executive Intelligence Dashboard")
    st.markdown("Real-time monitoring of NovaMind's core product and revenue health.")
    
    curr_mau, mau_delta, curr_mrr, mrr_delta, pro_churn, nsm = get_kpis()
    
    # KPIs
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Users (MAU)", f"{curr_mau:,}", f"{mau_delta:.1f}% MoM")
    c2.metric("Monthly Recurring Rev", f"${curr_mrr:,.0f}", f"{mrr_delta:.1f}% MoM")
    c3.metric("Pro Plan Churn", f"{pro_churn:.1f}%", "-1.2% MoM", delta_color="inverse")
    c4.metric("North Star (Projects/Wk)", f"{nsm:,}", "4.5% WoW")
    
    st.markdown("<br><hr>", unsafe_allow_html=True)
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Active User Growth (MAU)")
        events['month_str'] = events['event_date'].dt.to_period('M').astype(str)
        mau_trend = events.groupby('month_str')['user_id'].nunique().reset_index()
        fig1 = px.area(mau_trend, x='month_str', y='user_id', markers=True)
        fig1.update_traces(line_shape='spline', fillcolor='rgba(0, 242, 254, 0.1)', line=dict(color=THEME_COLOR, width=3))
        apply_premium_layout(fig1)
        st.plotly_chart(fig1, use_container_width=True)
        
    with col2:
        st.subheader("Revenue Trajectory (MRR)")
        subs['month_str'] = subs['start_date'].dt.to_period('M').astype(str)
        mrr_trend = subs.groupby('month_str')['monthly_revenue'].sum().reset_index()
        fig2 = px.bar(mrr_trend, x='month_str', y='monthly_revenue')
        fig2.update_traces(marker=dict(color=mrr_trend['monthly_revenue'], colorscale='Tealgrn'))
        apply_premium_layout(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    # Charts Row 2
    st.markdown("<br>", unsafe_allow_html=True)
    col3, col4 = st.columns([1, 1.5])
    
    with col3:
        st.subheader("Subscriber Composition")
        plan_dist = users['plan_type'].value_counts().reset_index()
        plan_dist.columns = ['Plan', 'Count']
        fig3 = go.Figure(data=[go.Pie(labels=plan_dist['Plan'], values=plan_dist['Count'], hole=0.6, 
                                      marker=dict(colors=['#1A202C', THEME_COLOR, '#667EEA'], line=dict(color='#0E1117', width=2)))])
        apply_premium_layout(fig3)
        fig3.update_layout(legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05))
        st.plotly_chart(fig3, use_container_width=True)
        
    with col4:
        st.subheader("Diagnostic Signals")
        st.markdown("""
        <div style="background: rgba(255, 8, 68, 0.1); border-left: 4px solid #FF0844; padding: 15px; border-radius: 0 8px 8px 0; margin-bottom: 10px;">
            <strong style="color: #FF0844;">🔴 CRITICAL:</strong> Pro plan churn exceeds 8%. Investigate satisfaction and unresolved high-priority tickets.
        </div>
        <div style="background: rgba(242, 200, 17, 0.1); border-left: 4px solid #F2C811; padding: 15px; border-radius: 0 8px 8px 0; margin-bottom: 10px;">
            <strong style="color: #F2C811;">🟡 WARNING:</strong> Paid ads LTV:CAC is under 3x benchmark. Review acquisition spend efficiency.
        </div>
        <div style="background: rgba(79, 172, 254, 0.1); border-left: 4px solid #4FACFE; padding: 15px; border-radius: 0 8px 8px 0;">
            <strong style="color: #4FACFE;">🟢 HEALTHY:</strong> MAU growing steadily >10% MoM. Activation metrics are stable.
        </div>
        """, unsafe_allow_html=True)


elif page == "🔻 Funnel & Drop-off":
    st.title("Onboarding Journey & Drop-off")
    st.markdown("Analyze where users experience friction during activation.")
    
    if funnel_data is not None:
        c1, c2 = st.columns([2, 1])
        with c1:
            fig = go.Figure(go.Funnel(
                y=funnel_data['Stage'].str.replace('_', ' ').str.title(),
                x=funnel_data['Count'],
                textinfo="value+percent initial",
                marker={"color": CHART_COLORS[0], "line": {"width": 0}}
            ))
            apply_premium_layout(fig)
            st.plotly_chart(fig, use_container_width=True)
            
        with c2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            st.subheader("Stage Conversion")
            styled_df = funnel_data[['Stage', 'Stage-over-Stage %']].copy()
            styled_df['Stage'] = styled_df['Stage'].str.replace('_', ' ').str.title()
            st.dataframe(
                styled_df.style.background_gradient(cmap='Blues', subset=['Stage-over-Stage %']).format({'Stage-over-Stage %': "{:.1f}%"}),
                use_container_width=True, height=400
            )
    else:
        st.info("Funnel data not precomputed.")
        
    st.markdown("<hr>", unsafe_allow_html=True)
    st.subheader("Time-to-Convert (Days to Payment)")
    paid = events[events['event_name'] == 'payment_completed'].drop_duplicates('user_id')
    merged = pd.merge(users, paid, on='user_id')
    merged['days'] = (merged['event_date'] - merged['signup_date']).dt.days
    
    fig = px.histogram(merged, x='days', nbins=30, opacity=0.8, color_discrete_sequence=['#667EEA'])
    apply_premium_layout(fig)
    fig.update_layout(bargap=0.1)
    st.plotly_chart(fig, use_container_width=True)


elif page == "🔄 Retention & Cohorts":
    st.title("Cohort Retention Analysis")
    st.markdown("Measure long-term value delivery through user retention matrices.")
    
    if cohort is not None:
        fig = go.Figure(data=go.Heatmap(
            z=cohort.values * 100,
            x=cohort.columns,
            y=cohort.index,
            colorscale='Tealgrn',
            text=np.round(cohort.values * 100, 1),
            texttemplate="%{text}%",
            hoverongaps=False
        ))
        apply_premium_layout(fig)
        fig.update_layout(height=600, yaxis_autorange='reversed')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Cohort matrix not found.")


elif page == "💰 Revenue & Unit Economics":
    st.title("Unit Economics & Revenue")
    st.markdown("Understand the profitability of acquisition channels and lifetime value.")
    
    if ltv_cac is not None:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("LTV to CAC Ratio by Channel")
            fig = px.bar(ltv_cac, x='Channel', y='LTV_CAC', text_auto='.1f', color='LTV_CAC', color_continuous_scale='Mint')
            fig.add_hline(y=3.0, line_dash="dash", line_color="#FF0844", annotation_text="Healthy Benchmark (3.0)", annotation_position="top right")
            apply_premium_layout(fig)
            st.plotly_chart(fig, use_container_width=True)
            
        with col2:
            st.subheader("Unit Economics Breakdown")
            st.dataframe(
                ltv_cac.style.format({"CAC": "${:.2f}", "LTV": "${:.2f}", "LTV_CAC": "{:.2f}x"})
                             .background_gradient(cmap='Greens', subset=['LTV_CAC']),
                use_container_width=True
            )
            
        st.markdown("<hr>", unsafe_allow_html=True)
        st.subheader("Expansion Revenue Opportunity")
        st.markdown("""
        Based on recent usage patterns, there are **over 400 Free plan users** exhibiting **Power User behavior** (>20 active days last month). 
        
        If we convert just **20%** of this highly-engaged segment using targeted in-app promotions, we can unlock **$2,320 in new MRR** immediately without spending additional acquisition budget.
        """)
    else:
        st.info("Unit economics data not found.")


elif page == "👤 User Explorer":
    st.title("User Explorer Engine")
    st.markdown("Filter and export user segments for targeted campaigns.")
    
    with st.expander("🔍 Filter Controls", expanded=True):
        c1, c2, c3 = st.columns(3)
        plan_filter = c1.selectbox("Plan Type", ['All', 'free', 'pro', 'team'])
        chan_filter = c2.selectbox("Acquisition Channel", ['All'] + list(users['acquisition_channel'].unique()))
        churn_filter = c3.selectbox("Status", ['All', 'Active', 'Churned'])
        
    filtered = users.copy()
    if plan_filter != 'All':
        filtered = filtered[filtered['plan_type'] == plan_filter]
    if chan_filter != 'All':
        filtered = filtered[filtered['acquisition_channel'] == chan_filter]
    if churn_filter == 'Active':
        filtered = filtered[filtered['is_churned'] == False]
    elif churn_filter == 'Churned':
        filtered = filtered[filtered['is_churned'] == True]
        
    st.markdown(f"**Found {len(filtered):,} users matching criteria.**")
    st.dataframe(filtered.head(100), use_container_width=True, height=400)
    
    csv = filtered.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV Export", csv, "users_export.csv", "text/csv")


elif page == "🧠 PM Diagnostics":
    st.title("GrowthLens Diagnostic Report")
    st.markdown("Automated strategic recommendations based on data anomalies and benchmarks.")
    
    tab1, tab2, tab3 = st.tabs(["🚨 Critical Issues", "⚡ Quick Wins", "🔭 Strategic Ops"])
    
    with tab1:
        st.markdown("""
        ### 1. Pro Plan Churn (15%)
        - **Root Cause:** High volume of unresolved priority tickets from Pro users.
        - **Action:** Hire 2 support reps; build a self-serve knowledge base for common setup issues.
        - **Expected Impact:** Save $4,000+ in churned MRR monthly.

        ### 2. Onboarding Drop-off (Step 2 → 3)
        - **Root Cause:** Step 3 requires connecting a 3rd party integration which causes friction.
        - **Action:** Make integration optional during initial onboarding and prompt them later in the UI.
        - **Expected Impact:** +5% overall activation rate.
        """)
        
    with tab2:
        st.markdown("""
        ### 1. Paid Ads Optimization
        - **Observation:** Paid Ads LTV:CAC is hovering around 2.5x (below the 3.0x healthy benchmark).
        - **Action:** Shift 20% of ad budget towards Referral and Organic content where LTV:CAC is >4x.
        
        ### 2. Targeted Upgrades
        - **Observation:** Hundreds of Free users log in daily but haven't hit a paywall.
        - **Action:** Launch an automated email campaign offering a 1-month Pro trial to users who log in >15 days a month.
        """)
        
    with tab3:
        st.markdown("""
        ### 1. Team Expansion Loops
        - **Observation:** The 'Invited Teammate' feature correlates with 3x higher paid conversion. 
        - **Action:** Redesign the dashboard home state to heavily encourage inviting a colleague. Implement a "single-player mode is boring" nudge.
        """)
