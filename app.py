import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. 页面基本配置
# ==========================================
st.set_page_config(page_title="Fringe Pricing Strategy Dashboard", page_icon="🎭", layout="wide")


# ==========================================
# 2. 数据加载与预聚合 (云端适配版)
# ==========================================
@st.cache_data
def load_and_preprocess_data():
    # 🌟 极速读取：直接读取已经拼好、瘦身完的 Parquet 数据！
    merged_df = pd.read_parquet('FringeMergedData.parquet')

    # 核心清洗
    merged_df['Ticket Face Value'] = pd.to_numeric(merged_df['Ticket Face Value'], errors='coerce')
    merged_df['Transaction Date'] = pd.to_datetime(merged_df['Transaction Date'], errors='coerce')
    merged_df['Date'] = merged_df['Transaction Date'].dt.date

    # 提前汇总数据 (保持不变)
    base_info = merged_df[['Genre', 'Artist type']].copy()
    paid_data = merged_df[merged_df['Ticket Face Value'] > 0][['Genre', 'Artist type', 'Ticket Face Value']]

    type_data = merged_df.dropna(subset=['Genre', 'type'])
    type_agg = type_data.groupby(['Genre', 'type']).size().reset_index(name='Tickets Sold')

    daily_data = merged_df.dropna(subset=['Date', 'Genre'])
    daily_agg = daily_data.groupby(['Date', 'Genre']).size().reset_index(name='Tickets Sold').sort_values('Date')

    return base_info, paid_data, type_agg, daily_agg
# 加载数据
try:
    base_info, paid_data, type_agg, daily_agg = load_and_preprocess_data()
except Exception as e:
    st.error(f"数据文件读取失败，请确保 ZIP/CSV/Excel 文件与 app.py 在同一目录下。报错详情: {e}")
    st.stop()

# ==========================================
# 3. 侧边栏：全局条件输入 (Sidebar)
# ==========================================
st.sidebar.header("🎯 Define Your Show")

available_genres = base_info['Genre'].dropna().unique().tolist()
available_artist_types = base_info['Artist type'].dropna().unique().tolist()

user_genre = st.sidebar.selectbox("Select Genre:", options=sorted(available_genres))
user_type = st.sidebar.selectbox("Select Artist Type:", options=sorted(available_artist_types))

user_price = st.sidebar.slider(
    "Expected Full Price (£):",
    min_value=0.0, max_value=100.0, value=12.0, step=0.5
)

# ==========================================
# 4. 实时计算商业建议
# ==========================================
st.title("🎭 Edinburgh Fringe: Artist Pricing & Strategy Dashboard")
st.markdown("---")

specific_group = paid_data[(paid_data['Genre'] == user_genre) & (paid_data['Artist type'] == user_type)]

if specific_group.empty:
    st.warning(f"No paid transaction data found for {user_type} in {user_genre}.")
    benchmark_median = 0
    benchmark_q3 = 0
else:
    benchmark_median = specific_group['Ticket Face Value'].median()
    benchmark_q3 = specific_group['Ticket Face Value'].quantile(0.75)

col1, col2, col3 = st.columns(3)
col1.metric("Your Expected Price", f"£{user_price:.2f}")
col2.metric(f"Market Median ({user_type})", f"£{benchmark_median:.2f}")
col3.metric("Upper Market (Q3)", f"£{benchmark_q3:.2f}")

if benchmark_median > 0:
    if user_price > benchmark_q3:
        st.error(
            f"⚠️ **High Price Alert**: Your price is higher than 75% of your peers. Ensure strong marketing to justify the premium.")
    elif user_price < benchmark_median * 0.8:
        st.warning(
            f"💡 **Value Opportunity**: Your price is significantly below the market median. Consider raising it slightly or using it as a limited 'Early Bird' offer.")
    else:
        st.success(
            f"✅ **Optimal Pricing**: Your price aligns perfectly with the current market standards for your genre and tier.")

st.markdown("<br>", unsafe_allow_html=True)

# ==========================================
# 5. 核心图表区
# ==========================================
tab1, tab2, tab3 = st.tabs(["📊 1. Pricing Benchmark", "🎟️ 2. Discount Reality", "📈 3. Booking Trend"])

with tab1:
    st.subheader("Market Pricing Distribution")
    plot_data_1 = paid_data[paid_data['Artist type'] == user_type]

    if not plot_data_1.empty:
        fig1 = px.box(
            plot_data_1, x='Genre', y='Ticket Face Value',
            title=f'Pricing Benchmark for {user_type}',
            points='outliers'
        )
        fig1.add_hline(y=benchmark_median, line_dash="dash", line_color="black",
                       annotation_text=f"Median: £{benchmark_median:.2f}")
        fig1.add_hline(y=user_price, line_dash="solid", line_color="red", annotation_text="Your Price",
                       annotation_font_color="red")

        fig1.update_layout(yaxis=dict(range=[0, 45]), height=500)
        st.plotly_chart(fig1, width='stretch')

with tab2:
    st.subheader("Ticket Type Distribution")

    view_mode = st.radio("Select View Mode:", ["Percentage View (100% Stacked)", "Absolute Volume View"],
                         horizontal=True)
    barnorm = 'percent' if "Percentage" in view_mode else None
    y_title = "Percentage (%)" if "Percentage" in view_mode else "Ticket Volume"

    fig2 = px.bar(
        type_agg, x='Genre', y='Tickets Sold', color='type',
        title='Ticket Type Sales Distribution',
        color_discrete_sequence=px.colors.qualitative.Safe
    )

    fig2.update_layout(barmode='relative', barnorm=barnorm, yaxis_title=y_title, height=500)
    st.plotly_chart(fig2, width='stretch')

with tab3:
    st.subheader("Daily Sales Trend by Genre")

    fig3 = px.line(
        daily_agg, x='Date', y='Tickets Sold', color='Genre',
        title='Daily Ticket Sales Trend'
    )

    for trace in fig3.data:
        if trace.name == user_genre:
            trace.line.width = 4
            trace.opacity = 1.0
        else:
            trace.line.width = 1
            trace.opacity = 0.2

    fig3.update_layout(hovermode='x unified', height=500)
    fig3.update_xaxes(rangeslider_visible=True)
    st.plotly_chart(fig3, width='stretch')