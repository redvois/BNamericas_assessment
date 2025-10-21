"""
BNAmericas User Insights - EXECUTIVE DASHBOARD
Interactive presentation for executive audience (5-10 min)

Usage: streamlit run streamlit_executive.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Page config
st.set_page_config(
    page_title="BNAmericas User Insights",
    page_icon="📊",
    layout="wide"
)

# Custom CSS - Clean executive style
st.markdown("""
<style>
    .big-metric {font-size: 2.5rem; font-weight: bold; color: #2E86AB;}
    .insight-card {background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                   padding: 20px; border-radius: 15px; color: white; margin: 10px 0;}
    .key-finding {background-color: #fff3cd; padding: 15px; border-left: 5px solid #ffc107;
                  border-radius: 5px; margin: 10px 0;}
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    return pd.read_csv('dataset_assessment.csv')

df = load_data()

# ============================================================================
# SIDEBAR - INTERACTIVE FILTERS
# ============================================================================

with st.sidebar:
    st.markdown("# 🎯 Live Filters")
    st.markdown("**Adjust and watch data update in real-time**")
    st.markdown("---")

    # Segment filter
    show_providers = st.checkbox("Large Providers", value=True)
    show_operators = st.checkbox("Large Operators", value=True)

    selected_segments = []
    if show_providers:
        selected_segments.append('large_providers')
    if show_operators:
        selected_segments.append('large_operators')

    st.markdown("---")

    # Time slider
    time_range = st.slider(
        "Time Period (Months)",
        1, 6, (1, 6),
        help="Drag to filter time period"
    )

    st.markdown("---")

    # Cohort filter
    cohort_filter = st.radio(
        "Account Age",
        ["All Accounts", "First-Year Only", "Established Only"]
    )

    st.markdown("---")
    st.info("**💡 Tip:** Change filters above to see interactive charts update")

# ============================================================================
# NAVIGATION
# ============================================================================

st.markdown("# 📊 BNAmericas User Insights")
st.markdown("### AI-Orchestrated Analysis + Human-Centered Insights")

tab1, tab2, tab3 = st.tabs(["📈 Overview & Insights", "🎯 Key Findings", "💡 Recommendation & ROI"])

# Apply filters
segments_df = df[df['account_segment'].isin(selected_segments)] if selected_segments else df
months = [f'2024_{i}' for i in range(time_range[0], time_range[1] + 1)]
segments_df = segments_df[segments_df['year_month'].isin(months)]

# Apply cohort filter
if cohort_filter == "First-Year Only":
    segments_df = segments_df[segments_df['account_first_year'] == True]
elif cohort_filter == "Established Only":
    segments_df = segments_df[segments_df['account_first_year'] == False]

# ============================================================================
# TAB 1: OVERVIEW & INSIGHTS
# ============================================================================

with tab1:
    st.markdown("## 📊 Dataset Overview")

    # Top metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Events", f"{segments_df['count'].sum():,.0f}")
    with col2:
        st.metric("Accounts", f"{segments_df['account_hashed'].nunique()}")
    with col3:
        st.metric("Event Types", f"{segments_df['event'].nunique()}")
    with col4:
        avg_engagement = segments_df['count'].sum() / segments_df['account_hashed'].nunique()
        st.metric("Avg Engagement", f"{avg_engagement:,.0f}")

    st.markdown("---")

    # Main visualization - Segment comparison
    st.markdown("## 🔍 Segment Comparison")

    if len(selected_segments) >= 2:
        engagement = segments_df.groupby('account_segment').apply(
            lambda x: pd.Series({
                'Avg Events': x['count'].sum() / x['account_hashed'].nunique(),
                'Accounts': x['account_hashed'].nunique(),
                'Features': x['event'].nunique()
            }), include_groups=False
        )

        # Side by side: Chart + Metrics
        chart_col, metric_col = st.columns([2, 1])

        with chart_col:
            fig = go.Figure()

            colors = {'large_providers': '#2E86AB', 'large_operators': '#A23B72'}

            for segment in engagement.index:
                fig.add_trace(go.Bar(
                    name=segment.replace('_', ' ').title(),
                    x=['Average Events per Account'],
                    y=[engagement.loc[segment, 'Avg Events']],
                    text=[f"{engagement.loc[segment, 'Avg Events']:,.0f}"],
                    textposition='outside',
                    marker_color=colors.get(segment, '#999999'),
                    hovertemplate=f'<b>{segment.replace("_", " ").title()}</b><br>Avg Events: %{{y:,.0f}}<extra></extra>'
                ))

            fig.update_layout(
                title='Engagement by Segment',
                height=400,
                showlegend=True,
                template='plotly_white',
                yaxis_title='Average Events'
            )

            st.plotly_chart(fig, use_container_width=True)

        with metric_col:
            st.markdown("### 📊 Key Stats")

            for segment in engagement.index:
                with st.container():
                    st.markdown(f"**{segment.replace('_', ' ').title()}**")
                    st.metric("Accounts", f"{int(engagement.loc[segment, 'Accounts'])}")
                    st.metric("Avg Events", f"{int(engagement.loc[segment, 'Avg Events']):,}")
                    st.markdown("---")

            if 'large_providers' in engagement.index and 'large_operators' in engagement.index:
                ratio = engagement.loc['large_providers', 'Avg Events'] / engagement.loc['large_operators', 'Avg Events']
                st.success(f"**Providers engage {ratio:.1f}x more than Operators**")

    st.markdown("---")

    # Temporal trends
    st.markdown("## 📅 Engagement Over Time")

    fy_df = segments_df[segments_df['account_first_year'].notna()].copy()

    if len(fy_df) > 0:
        temporal = fy_df.groupby(['year_month', 'account_first_year']).agg({
            'count': 'sum',
            'account_hashed': 'nunique'
        }).reset_index()
        temporal['avg_per_account'] = temporal['count'] / temporal['account_hashed']

        fig = go.Figure()

        colors = {False: '#06A77D', True: '#D81E5B'}
        names = {False: 'Established Accounts', True: 'First-Year Accounts'}

        for fy_status in [False, True]:
            data = temporal[temporal['account_first_year'] == fy_status]
            if len(data) > 0:
                fig.add_trace(go.Scatter(
                    x=data['year_month'],
                    y=data['avg_per_account'],
                    mode='lines+markers',
                    name=names[fy_status],
                    line=dict(color=colors[fy_status], width=4),
                    marker=dict(size=12),
                    hovertemplate='<b>%{x}</b><br>Avg: %{y:,.0f} events<extra></extra>'
                ))

        # Annotate Month 3 drop
        fy_data = temporal[temporal['account_first_year'] == True]
        if len(fy_data) >= 3:
            month_3_val = fy_data.iloc[2]['avg_per_account']
            fig.add_annotation(
                x='2024_3',
                y=month_3_val,
                text="⚠️ Month 3 Crisis<br>-41% Drop",
                showarrow=True,
                arrowhead=2,
                arrowcolor='red',
                bgcolor='rgba(255,0,0,0.15)',
                bordercolor='red',
                borderwidth=2,
                font=dict(size=14, color='red')
            )

        fig.update_layout(
            title='Monthly Engagement: First-Year vs Established',
            xaxis_title='Month',
            yaxis_title='Average Events per Account',
            height=500,
            template='plotly_white',
            hovermode='x unified'
        )

        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB 2: KEY FINDINGS
# ============================================================================

with tab2:
    st.markdown("## 🎯 Critical Insights")
    st.markdown("### *What the data reveals about user behavior*")
    st.markdown("---")

    # Finding 1 - The Gap
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown('<div class="insight-card">', unsafe_allow_html=True)
        st.markdown("### 📉 The Engagement Gap")
        st.markdown("**First-year accounts engage 57% LESS**")
        st.markdown("- Established: ~6,700 events")
        st.markdown("- First-year: ~2,900 events")
        st.markdown("- **Gap: -57%**")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="insight-card">', unsafe_allow_html=True)
        st.markdown("### 🚨 The Month 3 Crisis")
        st.markdown("**41% engagement drop in Month 3**")
        st.markdown("- Users hit learning wall")
        st.markdown("- Motivation exhausted")
        st.markdown("- Make-or-break moment")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Feature discovery visualization
    st.markdown("## 🔍 Feature Discovery Gap")

    fy_df_clean = segments_df[segments_df['account_first_year'].notna()].copy()

    if len(fy_df_clean) > 0:
        event_diversity = fy_df_clean.groupby('account_hashed').agg({
            'event': 'nunique',
            'account_first_year': 'first'
        }).reset_index()

        fig = go.Figure()

        for fy_status, color, name in [(False, '#06A77D', 'Established'), (True, '#D81E5B', 'First-Year')]:
            data = event_diversity[event_diversity['account_first_year'] == fy_status]['event']
            if len(data) > 0:
                fig.add_trace(go.Box(
                    y=data,
                    name=name,
                    marker_color=color,
                    boxmean='sd',
                    hovertemplate='<b>%{fullData.name}</b><br>Event Types: %{y}<extra></extra>'
                ))

        fig.update_layout(
            title='Feature Types Explored by Account Age',
            yaxis_title='Unique Event Types Used',
            height=450,
            template='plotly_white'
        )

        st.plotly_chart(fig, use_container_width=True)

        # Stats
        diversity_stats = event_diversity.groupby('account_first_year')['event'].mean()

        metric_col1, metric_col2, metric_col3 = st.columns(3)

        with metric_col1:
            if True in diversity_stats.index:
                st.metric("First-Year Discovery", f"{diversity_stats[True]:.1f} features")

        with metric_col2:
            if False in diversity_stats.index:
                st.metric("Established Discovery", f"{diversity_stats[False]:.1f} features")

        with metric_col3:
            if True in diversity_stats.index and False in diversity_stats.index:
                gap = ((diversity_stats[True] - diversity_stats[False]) / diversity_stats[False] * 100)
                st.metric("Discovery Gap", f"{gap:.0f}%", delta=f"{gap:.0f}%", delta_color="inverse")

    st.markdown("---")

    # Key insight boxes
    st.markdown("## 💡 What This Means")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="key-finding">', unsafe_allow_html=True)
        st.markdown("#### 🧠 Root Cause")
        st.markdown("**This is a LEARNING problem, not a product problem**")
        st.markdown("- Features work well")
        st.markdown("- Users don't discover them")
        st.markdown("- Onboarding abandons users after Week 1")
        st.markdown("- Month 3: Competence frustration → Disengagement")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="key-finding">', unsafe_allow_html=True)
        st.markdown("#### 🎯 Opportunity")
        st.markdown("**Power users (top 20%) engage 15x more**")
        st.markdown("- They discovered features")
        st.markdown("- They had breakthrough moments")
        st.markdown("- We can engineer this for everyone")
        st.markdown("- Massive retention & expansion opportunity")
        st.markdown('</div>', unsafe_allow_html=True)

# ============================================================================
# TAB 3: RECOMMENDATION & ROI
# ============================================================================

with tab3:
    st.markdown("## 💡 Strategic Recommendation")
    st.markdown("### 90-Day Tiered Onboarding Program")
    st.markdown("---")

    # Visual program overview
    phase_col1, phase_col2, phase_col3 = st.columns(3)

    with phase_col1:
        st.markdown("### 🚀 Phase 1")
        st.markdown("**Days 1-30**")
        st.markdown("**Core Value Activation**")
        st.markdown("- Segment-specific paths")
        st.markdown("- 'Five Wins' checklist")
        st.markdown("- Quick success moments")
        st.markdown("- Build initial habit")

    with phase_col2:
        st.markdown("### 📈 Phase 2")
        st.markdown("**Days 31-60**")
        st.markdown("**Feature Expansion**")
        st.markdown("- Contextual guidance")
        st.markdown("- Discovery challenges")
        st.markdown("- Month 2 CSM check-in")
        st.markdown("- **Prevent Month 3 crisis**")

    with phase_col3:
        st.markdown("### 🏆 Phase 3")
        st.markdown("**Days 61-90**")
        st.markdown("**Power User Development**")
        st.markdown("- Advanced training")
        st.markdown("- Community building")
        st.markdown("- Usage benchmarking")
        st.markdown("- Close engagement gap")

    st.markdown("---")

    # Expected impact
    st.markdown("## 📊 Expected Impact")

    impact_col1, impact_col2, impact_col3, impact_col4 = st.columns(4)

    with impact_col1:
        st.metric(
            "Engagement Gap",
            "-30%",
            delta="+27pp",
            help="From -57% to -30%"
        )

    with impact_col2:
        st.metric(
            "Month 3 Drop",
            "0%",
            delta="+41pp",
            help="Eliminate the crisis"
        )

    with impact_col3:
        st.metric(
            "Feature Discovery",
            "15+ types",
            delta="+16%",
            help="From 12.9 to 15+"
        )

    with impact_col4:
        st.metric(
            "First-Year Churn",
            "15%",
            delta="-50%",
            help="From 30% to 15%"
        )

    st.markdown("---")

    # Business case
    st.markdown("## 💰 Business Impact & ROI")

    business_col1, business_col2 = st.columns([2, 1])

    with business_col1:
        # ROI visualization
        categories = ['Without Program', 'With 90-Day Program']
        retained_arr = [3.5, 4.25]  # Millions
        expansion_revenue = [0.5, 1.0]

        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Retained ARR',
            x=categories,
            y=retained_arr,
            marker_color='#2E86AB',
            text=[f'${v}M' for v in retained_arr],
            textposition='inside'
        ))

        fig.add_trace(go.Bar(
            name='Expansion Revenue',
            x=categories,
            y=expansion_revenue,
            marker_color='#06A77D',
            text=[f'+${v}M' for v in expansion_revenue],
            textposition='inside'
        ))

        fig.update_layout(
            title='Annual Revenue Impact',
            yaxis_title='Revenue ($M)',
            barmode='stack',
            height=400,
            template='plotly_white'
        )

        st.plotly_chart(fig, use_container_width=True)

    with business_col2:
        st.markdown("### 📈 Key Numbers")
        st.markdown("**Assumptions:**")
        st.markdown("- 100 new customers/year")
        st.markdown("- $50K avg contract")
        st.markdown("")
        st.markdown("**Current State:**")
        st.markdown("- 30% first-year churn")
        st.markdown("- Lost ARR: $1.5M")
        st.markdown("")
        st.markdown("**With Program:**")
        st.markdown("- 15% churn (50% reduction)")
        st.markdown("- **+$750K retained ARR**")
        st.markdown("- **+$500K expansion**")
        st.markdown("")
        st.success("**ROI: 12x in Year 1**")

    st.markdown("---")

    # Investment summary
    st.markdown("## 💵 Investment Required")

    invest_col1, invest_col2, invest_col3 = st.columns(3)

    with invest_col1:
        st.metric("Total Investment", "$100K")
        st.markdown("- Product: $50K")
        st.markdown("- Content: $30K")
        st.markdown("- CS Training: $20K")

    with invest_col2:
        st.metric("Timeline", "6 months")
        st.markdown("- Design + Pilot: 3mo")
        st.markdown("- Rollout: 3mo")
        st.markdown("- Impact visible: 9mo")

    with invest_col3:
        st.metric("ROI", "12x")
        st.markdown("- Year 1: $1.25M gain")
        st.markdown("- Year 2: $2.5M+ cumulative")
        st.markdown("- Compounds annually")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown("### 🤖 + 🧠 = Modern Analysis")

footer_col1, footer_col2 = st.columns(2)

with footer_col1:
    st.markdown("**AI Orchestrated:**")
    st.markdown("- Data processing (45K events)")
    st.markdown("- Pattern detection")
    st.markdown("- Visualization generation")
    st.markdown("- Statistical analysis")

with footer_col2:
    st.markdown("**Human Provided:**")
    st.markdown("- User psychology insights")
    st.markdown("- Behavioral frameworks")
    st.markdown("- Strategic recommendations")
    st.markdown("- Business impact analysis")

st.info("**The value:** AI finds patterns. Humans understand what they mean for people.")
