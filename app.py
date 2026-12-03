import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# 1. 頁面基本設定
st.set_page_config(
    page_title="企業 ESG 永續揭露與數據分析平台",
    page_icon="🌱",
    layout="wide"
)

# 取得 app.py 所在的實際資料夾絕對路徑
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. 載入資料函式
@st.cache_data
def load_esg_csv(file_path):
    return pd.read_csv(file_path)

@st.cache_data
def load_guide_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

# 自動在 app.py 同層資料夾中搜尋任何 .csv 與 .txt 檔案（排除 requirement.txt）
all_files = os.listdir(BASE_DIR)
csv_file = next((os.path.join(BASE_DIR, f) for f in all_files if f.endswith(".csv")), None)
txt_file = next((os.path.join(BASE_DIR, f) for f in all_files if f.endswith(".txt") and "requirement" not in f.lower()), None)

if not csv_file or not txt_file:
    st.error(f"找不到資料檔案！目前搜尋的資料夾路徑為：{BASE_DIR}")
    st.write("資料夾內現有檔案：", all_files)
    st.stop()

df = load_esg_csv(csv_file)
guide_text = load_guide_txt(txt_file)

# 輔助函式：從 DataFrame 取得特定指標數值
def get_metric_val(metric_name):
    val = df.loc[df["指標項目"] == metric_name, "數值或狀態"].values[0]
    return val

# 3. 側邊欄設計
with st.sidebar:
    st.title("🌱 ESG 永續管理平台")
    st.markdown("---")
    company_name = get_metric_val("公司名稱")
    stock_id = get_metric_val("股票代號")
    industry = get_metric_val("產業別")
    
    st.subheader("分析標的資訊")
    st.write(f"**企業名稱**：{company_name} ({stock_id})")
    st.write(f"**所屬產業**：{industry}")
    st.write(f"**適用準則**：{get_metric_val('適用準則')}")
    
    is_assured = str(get_metric_val('第三方確信')).upper() == 'TRUE'
    st.write(f"**第三方確信**：{'✅ 已取得' if is_assured else '❌ 未取得'}")
    st.markdown("---")
    st.info("💡 本網站整合公開永續報告書數據與金管會法規架構，提供視覺化分析與合規查詢。")

# 4. 主畫面標題與分頁導覽
st.title(f"📊 {company_name} ({stock_id}) ESG 績效儀表板與建置指南")

tab1, tab2, tab3 = st.tabs([
    "📈 企業 ESG 數據儀表板", 
    "🧮 碳費與減碳情境模擬", 
    "📚 上市公司 ESG 建置指南"
])

# ==========================================
# 分頁一：企業 ESG 數據儀表板
# ==========================================
with tab1:
    st.subheader("核心永續關鍵指標 (KPI)")
    col1, col2, col3, col4 = st.columns(4)
    
    scope_1_2 = float(get_metric_val("範疇一加二總排放量_噸CO2e"))
    achieved_red = float(get_metric_val("已達成減碳幅度_百分比"))
    target_red = float(get_metric_val("2030減碳目標_百分比"))
    median_salary = float(get_metric_val("非主管薪資中位數_萬元"))
    fssc_rate = float(get_metric_val("FSSC22000食安驗證率_百分比"))

    col1.metric("營運總碳排 (範疇一+二)", f"{scope_1_2:,.0f} 噸", "已通過第三方確信")
    col2.metric("減碳目標達成率 (基準年2005)", f"{achieved_red}%", f"2030 目標: {target_red}%")
    col3.metric("非主管薪資中位數", f"{median_salary} 萬元", f"平均年薪: {get_metric_val('非主管平均年薪_萬元')} 萬元")
    col4.metric("FSSC 22000 食安驗證率", f"{fssc_rate}%", "SASB 食品業核心指標")

    st.markdown("---")

    # 圖表區：左欄碳排結構、右欄減碳進度
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("#### 溫室氣體各範疇排放結構")
        s1 = float(get_metric_val("範疇一排放量_噸CO2e"))
        s2 = float(get_metric_val("範疇二排放量_噸CO2e"))
        s3 = float(get_metric_val("範疇三排放量_噸CO2e"))

        fig_pie = px.pie(
            names=["範疇一 (直接排放)", "範疇二 (能源間接)", "範疇三 (價值鏈)"],
            values=[s1, s2, s3],
            hole=0.4,
            color_discrete_sequence=["#2E7D32", "#66BB6A", "#A5D6A7"]
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        st.markdown("#### 2030 階段性減碳目標進度")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=achieved_red,
            title={'text': "減碳達成幅度 (%)"},
            delta={'reference': target_red, 'increasing': {'color': "green"}},
            gauge={
                'axis': {'range': [None, 50]},
                'bar': {'color': "#2E7D32"},
                'steps': [
                    {'range': [0, target_red], 'color': "#E8F5E9"},
                    {'range': [target_red, 50], 'color': "#C8E6C9"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': target_red
                }
            }
        ))
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.markdown("---")
    st.markdown("#### 完整揭露指標明細表")
    selected_dim = st.multiselect(
        "篩選 ESG 構面：",
        options=df["構面"].unique(),
        default=df["構面"].unique()
    )
    filtered_df = df[df["構面"].isin(selected_dim)]
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

# ==========================================
# 分頁二：碳費與減碳情境模擬
# ==========================================
with tab2:
    st.subheader("🧮 碳費財務衝擊與減碳效益試算")
    st.write("調整下方參數，模擬不同碳費費率與減碳幅度下，企業每年需負擔的潛在碳費成本（以範疇一+二為計算基礎）：")

    sim_col1, sim_col2 = st.columns(2)
    with sim_col1:
        carbon_fee = st.slider("預估碳費費率 (新台幣 元 / 噸 CO2e)", min_value=100, max_value=1500, value=300, step=50)
    with sim_col2:
        extra_reduction = st.slider("額外自主減碳幅度 (%)", min_value=0, max_value=50, value=10, step=5)

    # 計算邏輯（假設免徵額為 2.5 萬噸）
    free_allowance = 25000
    base_taxable_emission = max(0, scope_1_2 - free_allowance)
    simulated_emission = max(0, (scope_1_2 * (1 - extra_reduction / 100)) - free_allowance)

    base_cost = base_taxable_emission * carbon_fee / 10000  # 換算為萬元
    simulated_cost = simulated_emission * carbon_fee / 10000
    saved_cost = base_cost - simulated_cost

    res_col1, res_col2, res_col3 = st.columns(3)
    res_col1.metric("基準情境預估碳費", f"{base_cost:,.0f} 萬元 / 年")
    res_col2.metric("減碳後預估碳費", f"{simulated_cost:,.0f} 萬元 / 年", f"-{saved_cost:,.0f} 萬元")
    res_col3.metric("每年節省碳費支出", f"{saved_cost:,.0f} 萬元", f"減少 {scope_1_2 * (extra_reduction/100):,.0f} 噸碳排")

# ==========================================
# 分頁三：上市公司 ESG 建置指南
# ==========================================
with tab3:
    st.subheader("📚 台灣上市公司 ESG 建置內容與實務重點")
    
    search_query = st.text_input("🔍 輸入關鍵字搜尋法規或實務重點（例如：IFRS、碳盤查、供應鏈、薪資）：")
    
    if search_query:
        lines = guide_text.split("\n")
        matched_lines = [line for line in lines if search_query.lower() in line.lower()]
        st.write(f"找到 **{len(matched_lines)}** 筆相關內容：")
        for line in matched_lines:
            st.info(line)
    else:
        sections = guide_text.split("====================================================================")
        for sec in sections:
            if sec.strip():
                st.markdown(sec.strip())
                st.markdown("---")
