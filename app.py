# ============================================================
# Nassau Candy Distributor — Profitability Dashboard
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── PAGE CONFIG ─────────────────────────────────────────────
st.set_page_config(
    page_title="Nassau Candy — Profitability Dashboard",
    page_icon="🍬",
    layout="wide"
)

# ── CUSTOM CSS (makes it look professional) ──────────────────
st.markdown("""
<style>
    .main { background-color: #0f0f1a; }
    .block-container { padding-top: 1rem; }
    .metric-card {
        background: linear-gradient(135deg, #1e1e2e, #2a2a3e);
        border: 1px solid #3a3a5c;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 5px;
    }
    .metric-value { font-size: 2rem; font-weight: bold; color: #a78bfa; }
    .metric-label { font-size: 0.85rem; color: #888; margin-top: 5px; }
    .section-title {
        font-size: 1.3rem;
        font-weight: bold;
        color: #a78bfa;
        border-left: 4px solid #a78bfa;
        padding-left: 10px;
        margin: 20px 0 10px 0;
    }
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e, #16213e);
    }
    h1, h2, h3 { color: #e2e8f0 !important; }
    .stSelectbox label, .stSlider label, .stDateInput label {
        color: #a78bfa !important;
    }
</style>
""", unsafe_allow_html=True)


# ── LOAD & CLEAN DATA ────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv")
    df['Order Date'] = pd.to_datetime(df['Order Date'], dayfirst=True)
    df['Gross Margin (%)'] = (df['Gross Profit'] / df['Sales'] * 100).round(2)
    df['Profit per Unit'] = (df['Gross Profit'] / df['Units']).round(2)
    df['Revenue Share (%)'] = (df['Sales'] / df['Sales'].sum() * 100).round(4)
    df['Month'] = df['Order Date'].dt.to_period('M').astype(str)
    df['Quarter'] = df['Order Date'].dt.to_period('Q').astype(str)
    return df

df = load_data()


# ── SIDEBAR FILTERS ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🍬 Nassau Candy")
    st.markdown("## 🎛️ Filters")

    # Date Range
    st.markdown("**📅 Date Range**")
    min_date = df['Order Date'].min().date()
    max_date = df['Order Date'].max().date()
    date_range = st.date_input(
        "Select Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Division Filter
    st.markdown("**🏭 Division**")
    all_divisions = ['All'] + sorted(df['Division'].unique().tolist())
    selected_division = st.selectbox("Select Division", all_divisions)

    # Region Filter
    st.markdown("**🌍 Region**")
    all_regions = ['All'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Select Region", all_regions)

    # Margin Threshold
    st.markdown("**📊 Min Gross Margin (%)**")
    margin_threshold = st.slider("", 0, 100, 0, 5)

    # Product Search
    st.markdown("**🔎 Product Search**")
    product_search = st.text_input("Type product name...", "")

    st.markdown("---")
    st.markdown("<small style='color:#666'>Nassau Candy Analytics v1.0</small>", 
                unsafe_allow_html=True)


# ── APPLY FILTERS ────────────────────────────────────────────
filtered = df.copy()

if len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    filtered = filtered[(filtered['Order Date'] >= start) & 
                        (filtered['Order Date'] <= end)]

if selected_division != 'All':
    filtered = filtered[filtered['Division'] == selected_division]

if selected_region != 'All':
    filtered = filtered[filtered['Region'] == selected_region]

filtered = filtered[filtered['Gross Margin (%)'] >= margin_threshold]

if product_search:
    filtered = filtered[
        filtered['Product Name'].str.contains(product_search, case=False, na=False)
    ]


# ── HEADER ───────────────────────────────────────────────────
st.markdown("""
<h1 style='text-align:center; color:#a78bfa; font-size:2.2rem;'>
    🍬 Nassau Candy Distributor
</h1>
<p style='text-align:center; color:#888; margin-top:-10px;'>
    Product Line Profitability & Margin Performance Dashboard
</p>
<hr style='border-color:#3a3a5c;'>
""", unsafe_allow_html=True)


# ── KPI CARDS ────────────────────────────────────────────────
total_sales      = filtered['Sales'].sum()
total_profit     = filtered['Gross Profit'].sum()
avg_margin       = filtered['Gross Margin (%)'].mean()
total_units      = filtered['Units'].sum()
total_orders     = filtered['Order ID'].nunique()
best_product     = (filtered.groupby('Product Name')['Gross Profit']
                    .sum().idxmax() if not filtered.empty else "N/A")

col1, col2, col3, col4, col5 = st.columns(5)

def kpi(col, label, value):
    col.markdown(f"""
    <div class='metric-card'>
        <div class='metric-value'>{value}</div>
        <div class='metric-label'>{label}</div>
    </div>""", unsafe_allow_html=True)

kpi(col1, "💰 Total Sales",    f"${total_sales:,.0f}")
kpi(col2, "📈 Total Profit",   f"${total_profit:,.0f}")
kpi(col3, "📊 Avg Margin",     f"{avg_margin:.1f}%")
kpi(col4, "📦 Units Sold",     f"{total_units:,}")
kpi(col5, "🛒 Total Orders",   f"{total_orders:,}")

st.markdown("<br>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# TAB LAYOUT
# ════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Product Profitability",
    "🏭 Division Performance",
    "🔍 Cost Diagnostics",
    "📈 Pareto Analysis"
])

COLORS = px.colors.qualitative.Vivid
TEMPLATE = "plotly_dark"


# ════════════════════════════════════════════════════════════
# TAB 1 — PRODUCT PROFITABILITY
# ════════════════════════════════════════════════════════════
with tab1:
    st.markdown("<div class='section-title'>🏆 Product Profitability Leaderboard</div>",
                unsafe_allow_html=True)

    # Aggregate by product
    prod = (filtered.groupby('Product Name')
            .agg(
                Total_Sales=('Sales', 'sum'),
                Total_Profit=('Gross Profit', 'sum'),
                Total_Units=('Units', 'sum'),
                Avg_Margin=('Gross Margin (%)', 'mean'),
                Orders=('Order ID', 'count')
            )
            .reset_index()
            .sort_values('Total_Profit', ascending=False))

    prod['Profit_per_Unit'] = (prod['Total_Profit'] / prod['Total_Units']).round(2)
    prod['Avg_Margin'] = prod['Avg_Margin'].round(2)

    col_a, col_b = st.columns(2)

    with col_a:
        fig1 = px.bar(
            prod.head(10),
            x='Total_Profit', y='Product Name',
            orientation='h',
            title='Top Products by Total Gross Profit',
            color='Total_Profit',
            color_continuous_scale='Purples',
            template=TEMPLATE,
            text='Total_Profit'
        )
        fig1.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig1.update_layout(showlegend=False, height=420,
                           yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig1, use_container_width=True)

    with col_b:
        fig2 = px.bar(
            prod.sort_values('Avg_Margin', ascending=False).head(10),
            x='Avg_Margin', y='Product Name',
            orientation='h',
            title='Top Products by Gross Margin (%)',
            color='Avg_Margin',
            color_continuous_scale='Greens',
            template=TEMPLATE,
            text='Avg_Margin'
        )
        fig2.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig2.update_layout(showlegend=False, height=420,
                           yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig2, use_container_width=True)

    # Profit per Unit
    st.markdown("<div class='section-title'>💎 Profit per Unit — Who's Most Efficient?</div>",
                unsafe_allow_html=True)
    fig3 = px.bar(
        prod.sort_values('Profit_per_Unit', ascending=False),
        x='Product Name', y='Profit_per_Unit',
        title='Profit Earned per Unit Sold',
        color='Profit_per_Unit',
        color_continuous_scale='Teal',
        template=TEMPLATE,
        text='Profit_per_Unit'
    )
    fig3.update_traces(texttemplate='$%{text:.2f}', textposition='outside')
    fig3.update_layout(height=380)
    st.plotly_chart(fig3, use_container_width=True)

    # Monthly trend
    st.markdown("<div class='section-title'>📅 Monthly Profit Trend</div>",
                unsafe_allow_html=True)
    monthly = (filtered.groupby(['Month', 'Product Name'])['Gross Profit']
               .sum().reset_index())
    fig4 = px.line(
        monthly, x='Month', y='Gross Profit',
        color='Product Name',
        title='Monthly Gross Profit by Product',
        template=TEMPLATE, markers=True
    )
    fig4.update_layout(height=380)
    st.plotly_chart(fig4, use_container_width=True)

    # Data Table
    st.markdown("<div class='section-title'>📋 Full Product Table</div>",
                unsafe_allow_html=True)
    display_prod = prod.copy()
    display_prod.columns = ['Product', 'Total Sales ($)', 'Total Profit ($)',
                             'Total Units', 'Avg Margin (%)', 'Orders', 'Profit/Unit ($)']
    st.dataframe(display_prod.style.background_gradient(
        subset=['Total Profit ($)', 'Avg Margin (%)'], cmap='Purples'),
        use_container_width=True)


# ════════════════════════════════════════════════════════════
# TAB 2 — DIVISION PERFORMANCE
# ════════════════════════════════════════════════════════════
with tab2:
    st.markdown("<div class='section-title'>🏭 Division-Level Performance Overview</div>",
                unsafe_allow_html=True)

    div = (filtered.groupby('Division')
           .agg(
               Total_Sales=('Sales', 'sum'),
               Total_Profit=('Gross Profit', 'sum'),
               Total_Cost=('Cost', 'sum'),
               Avg_Margin=('Gross Margin (%)', 'mean'),
               Total_Units=('Units', 'sum'),
               Orders=('Order ID', 'count')
           )
           .reset_index())
    div['Avg_Margin'] = div['Avg_Margin'].round(2)

    col_a, col_b = st.columns(2)

    with col_a:
        fig5 = px.bar(
            div, x='Division',
            y=['Total_Sales', 'Total_Profit', 'Total_Cost'],
            title='Revenue vs Profit vs Cost by Division',
            barmode='group',
            template=TEMPLATE,
            color_discrete_sequence=['#a78bfa', '#34d399', '#f87171']
        )
        fig5.update_layout(height=400)
        st.plotly_chart(fig5, use_container_width=True)

    with col_b:
        fig6 = px.pie(
            div, names='Division', values='Total_Profit',
            title='Profit Share by Division',
            template=TEMPLATE,
            color_discrete_sequence=COLORS,
            hole=0.4
        )
        fig6.update_layout(height=400)
        st.plotly_chart(fig6, use_container_width=True)

    # Margin by division
    fig7 = px.bar(
        div.sort_values('Avg_Margin', ascending=False),
        x='Division', y='Avg_Margin',
        title='Average Gross Margin (%) by Division',
        color='Avg_Margin',
        color_continuous_scale='Purples',
        template=TEMPLATE,
        text='Avg_Margin'
    )
    fig7.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig7.update_layout(height=350)
    st.plotly_chart(fig7, use_container_width=True)

    # Region breakdown
    st.markdown("<div class='section-title'>🌍 Regional Performance</div>",
                unsafe_allow_html=True)
    region = (filtered.groupby(['Region', 'Division'])
              .agg(Total_Profit=('Gross Profit', 'sum'),
                   Avg_Margin=('Gross Margin (%)', 'mean'))
              .reset_index())

    fig8 = px.bar(
        region, x='Region', y='Total_Profit',
        color='Division',
        title='Profit by Region and Division',
        template=TEMPLATE,
        barmode='stack',
        color_discrete_sequence=COLORS
    )
    fig8.update_layout(height=380)
    st.plotly_chart(fig8, use_container_width=True)

    # Division table
    st.markdown("<div class='section-title'>📋 Division Summary Table</div>",
                unsafe_allow_html=True)
    st.dataframe(div.style.background_gradient(
        subset=['Total_Profit', 'Avg_Margin'], cmap='Purples'),
        use_container_width=True)


# ════════════════════════════════════════════════════════════
# TAB 3 — COST DIAGNOSTICS
# ════════════════════════════════════════════════════════════
with tab3:
    st.markdown("<div class='section-title'>🔍 Cost vs Margin Scatter — Find Problem Products</div>",
                unsafe_allow_html=True)

    prod_diag = (filtered.groupby('Product Name')
                 .agg(
                     Avg_Cost=('Cost', 'mean'),
                     Avg_Margin=('Gross Margin (%)', 'mean'),
                     Total_Sales=('Sales', 'sum'),
                     Total_Profit=('Gross Profit', 'sum'),
                     Division=('Division', 'first')
                 ).reset_index())

    # Risk flag
    avg_cost_all   = prod_diag['Avg_Cost'].mean()
    avg_margin_all = prod_diag['Avg_Margin'].mean()

    def flag(row):
        if row['Avg_Cost'] > avg_cost_all and row['Avg_Margin'] < avg_margin_all:
            return '🔴 High Risk'
        elif row['Avg_Cost'] < avg_cost_all and row['Avg_Margin'] > avg_margin_all:
            return '🟢 Star Product'
        elif row['Avg_Margin'] < avg_margin_all:
            return '🟡 Monitor'
        else:
            return '🔵 Stable'

    prod_diag['Risk Flag'] = prod_diag.apply(flag, axis=1)

    fig9 = px.scatter(
        prod_diag,
        x='Avg_Cost', y='Avg_Margin',
        size='Total_Sales',
        color='Risk Flag',
        text='Product Name',
        title='Cost vs Gross Margin — Risk Quadrant Map',
        template=TEMPLATE,
        color_discrete_map={
            '🔴 High Risk':    '#f87171',
            '🟢 Star Product': '#34d399',
            '🟡 Monitor':      '#fbbf24',
            '🔵 Stable':       '#60a5fa'
        },
        hover_data=['Total_Sales', 'Total_Profit']
    )
    fig9.add_hline(y=avg_margin_all, line_dash='dash',
                   line_color='white', opacity=0.4,
                   annotation_text='Avg Margin')
    fig9.add_vline(x=avg_cost_all, line_dash='dash',
                   line_color='white', opacity=0.4,
                   annotation_text='Avg Cost')
    fig9.update_traces(textposition='top center')
    fig9.update_layout(height=500)
    st.plotly_chart(fig9, use_container_width=True)

    # Risk table
    st.markdown("<div class='section-title'>⚠️ Product Risk Flags</div>",
                unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    for flag_type, col in [('🔴 High Risk', col_a), ('🟢 Star Product', col_b)]:
        with col:
            st.markdown(f"**{flag_type}**")
            flagged = prod_diag[prod_diag['Risk Flag'] == flag_type][
                ['Product Name', 'Avg_Cost', 'Avg_Margin', 'Total_Profit']
            ].round(2)
            st.dataframe(flagged, use_container_width=True)

    # Cost breakdown bar
    st.markdown("<div class='section-title'>💸 Average Cost per Product</div>",
                unsafe_allow_html=True)
    fig10 = px.bar(
        prod_diag.sort_values('Avg_Cost', ascending=False),
        x='Product Name', y='Avg_Cost',
        color='Risk Flag',
        title='Average Cost per Product',
        template=TEMPLATE,
        color_discrete_map={
            '🔴 High Risk':    '#f87171',
            '🟢 Star Product': '#34d399',
            '🟡 Monitor':      '#fbbf24',
            '🔵 Stable':       '#60a5fa'
        }
    )
    fig10.update_layout(height=380)
    st.plotly_chart(fig10, use_container_width=True)


# ════════════════════════════════════════════════════════════
# TAB 4 — PARETO ANALYSIS
# ════════════════════════════════════════════════════════════
with tab4:
    st.markdown("<div class='section-title'>📈 Pareto Analysis — The 80/20 Rule</div>",
                unsafe_allow_html=True)

    st.info("💡 The Pareto Principle: ~20% of products usually generate ~80% of profit. "
            "This chart reveals exactly which products carry the company.")

    # Product Pareto
    pareto = (filtered.groupby('Product Name')['Gross Profit']
              .sum().reset_index()
              .sort_values('Gross Profit', ascending=False))
    pareto['Cumulative Profit (%)'] = (
        pareto['Gross Profit'].cumsum() / pareto['Gross Profit'].sum() * 100
    ).round(2)
    pareto['Profit Contribution (%)'] = (
        pareto['Gross Profit'] / pareto['Gross Profit'].sum() * 100
    ).round(2)

    fig11 = make_subplots(specs=[[{"secondary_y": True}]])
    fig11.add_trace(
        go.Bar(x=pareto['Product Name'], y=pareto['Gross Profit'],
               name='Gross Profit', marker_color='#a78bfa'),
        secondary_y=False
    )
    fig11.add_trace(
        go.Scatter(x=pareto['Product Name'], y=pareto['Cumulative Profit (%)'],
                   name='Cumulative %', mode='lines+markers',
                   line=dict(color='#f87171', width=2)),
        secondary_y=True
    )
    fig11.add_hline(y=80, line_dash='dash', line_color='yellow',
                    secondary_y=True, annotation_text='80% Line')
    fig11.update_layout(
        title='Pareto Chart — Product Profit Concentration',
        template=TEMPLATE, height=450
    )
    fig11.update_yaxes(title_text='Gross Profit ($)', secondary_y=False)
    fig11.update_yaxes(title_text='Cumulative Profit (%)', secondary_y=True)
    st.plotly_chart(fig11, use_container_width=True)

    # Which products hit 80%?
    hit_80 = pareto[pareto['Cumulative Profit (%)'] <= 80]
    st.success(f"✅ **{len(hit_80)} out of {len(pareto)} products** contribute to 80% of total profit!")

    col_a, col_b = st.columns(2)

    with col_a:
        # Sales Pareto
        sales_pareto = (filtered.groupby('Product Name')['Sales']
                        .sum().reset_index()
                        .sort_values('Sales', ascending=False))
        sales_pareto['Cumulative Sales (%)'] = (
            sales_pareto['Sales'].cumsum() / sales_pareto['Sales'].sum() * 100
        ).round(2)

        fig12 = px.bar(
            sales_pareto, x='Product Name', y='Sales',
            title='Revenue Concentration by Product',
            color='Sales', color_continuous_scale='Blues',
            template=TEMPLATE
        )
        fig12.update_layout(height=380)
        st.plotly_chart(fig12, use_container_width=True)

    with col_b:
        # Division Pareto pie
        div_pareto = (filtered.groupby('Division')['Gross Profit']
                      .sum().reset_index())
        fig13 = px.pie(
            div_pareto, names='Division', values='Gross Profit',
            title='Profit Concentration by Division',
            template=TEMPLATE,
            color_discrete_sequence=['#a78bfa', '#34d399', '#f87171'],
            hole=0.5
        )
        fig13.update_layout(height=380)
        st.plotly_chart(fig13, use_container_width=True)

    # Pareto table
    st.markdown("<div class='section-title'>📋 Pareto Detail Table</div>",
                unsafe_allow_html=True)
    st.dataframe(
        pareto[['Product Name', 'Gross Profit',
                'Profit Contribution (%)', 'Cumulative Profit (%)']
        ].style.background_gradient(subset=['Profit Contribution (%)'], cmap='Purples'),
        use_container_width=True
    )


# ── FOOTER ───────────────────────────────────────────────────
st.markdown("""
<hr style='border-color:#3a3a5c; margin-top:40px;'>
<p style='text-align:center; color:#555; font-size:0.8rem;'>
    Nassau Candy Distributor · Profitability Analytics Dashboard · Built with Streamlit & Plotly
</p>
""", unsafe_allow_html=True)