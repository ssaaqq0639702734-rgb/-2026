"""
Jin's Quant Manager v3.0 - 量化交易管理应用
设计哲学: 客观与高效 - 精准提供数据和计算，将最终决策权完全交给用户
核心框架: 金氏财报六要素 + 神奇公式 (Magic Formula)
"""

import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
import os
import io

# ==================== 配置 ====================
DB_PATH = os.path.join(os.path.dirname(__file__), "portfolio.db")
CACHE_TTL = 300  # 5分钟缓存

# Streamlit 页面配置
st.set_page_config(
    page_title="Jin's Quant Manager",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 优化后的深色主题样式
st.markdown("""
<style>
    /* 全局深色主题 */
    .stApp {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
        color: #e6edf3;
    }
    
    /* 侧边栏美化 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #161b22 0%, #0d1117 100%);
        border-right: 1px solid #30363d;
    }
    
    [data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        border: none;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 4px 0;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    [data-testid="stSidebar"] .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(46, 160, 67, 0.4);
    }
    
    /* 页面标题样式 */
    .page-header {
        background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        border: 1px solid #30363d;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }
    
    .page-title {
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin: 0 0 8px 0;
    }
    
    .page-subtitle {
        font-size: 14px;
        color: #8b949e;
        margin: 0;
    }
    
    /* 说明卡片 */
    .info-card {
        background: linear-gradient(135deg, #1e3a5f 0%, #1a365d 100%);
        border-radius: 12px;
        padding: 16px 20px;
        margin: 16px 0;
        border-left: 4px solid #58a6ff;
        color: #e6edf3;
    }
    
    .info-card h4 {
        color: #58a6ff;
        margin: 0 0 8px 0;
        font-size: 14px;
        font-weight: 600;
    }
    
    .info-card p {
        margin: 0;
        font-size: 13px;
        line-height: 1.6;
        color: #b1bac4;
    }
    
    /* 指标卡片 - 大号 */
    .metric-card-lg {
        background: linear-gradient(135deg, #21262d 0%, #161b22 100%);
        border-radius: 16px;
        padding: 20px;
        border: 1px solid #30363d;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
        text-align: center;
        transition: all 0.3s ease;
        height: 100%;
    }
    
    .metric-card-lg:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
    }
    
    .metric-label-lg {
        font-size: 12px;
        color: #8b949e;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    
    .metric-value-lg {
        font-size: 28px;
        font-weight: 700;
        margin: 8px 0;
        font-family: 'SF Mono', 'Consolas', monospace;
    }
    
    .metric-change {
        font-size: 12px;
        padding: 4px 10px;
        border-radius: 20px;
        display: inline-block;
        margin-top: 8px;
    }
    
    /* 六要素卡片 */
    .factor-card {
        background: linear-gradient(135deg, #21262d 0%, #161b22 100%);
        border-radius: 12px;
        padding: 16px;
        border: 1px solid #30363d;
        margin: 8px 0;
        transition: all 0.3s ease;
    }
    
    .factor-card:hover {
        border-color: #58a6ff;
    }
    
    .factor-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
    }
    
    .factor-title {
        font-size: 14px;
        font-weight: 600;
        color: #e6edf3;
    }
    
    .factor-badge {
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
    }
    
    .factor-value {
        font-size: 24px;
        font-weight: 700;
        font-family: 'SF Mono', 'Consolas', monospace;
        margin: 8px 0;
    }
    
    .factor-desc {
        font-size: 11px;
        color: #8b949e;
        line-height: 1.4;
    }
    
    /* 颜色类 */
    .positive { color: #3fb950 !important; }
    .negative { color: #f85149 !important; }
    .neutral { color: #8b949e !important; }
    .warning { color: #d29922 !important; }
    .info { color: #58a6ff !important; }
    
    .bg-positive { background-color: rgba(63, 185, 80, 0.15); color: #3fb950; }
    .bg-negative { background-color: rgba(248, 81, 73, 0.15); color: #f85149; }
    .bg-warning { background-color: rgba(210, 153, 34, 0.15); color: #d29922; }
    .bg-info { background-color: rgba(88, 166, 255, 0.15); color: #58a6ff; }
    
    /* 信号标签 */
    .signal-tag {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        margin: 4px;
        letter-spacing: 0.5px;
    }
    
    .signal-bullish {
        background: linear-gradient(135deg, rgba(63, 185, 80, 0.2) 0%, rgba(63, 185, 80, 0.1) 100%);
        color: #3fb950;
        border: 1px solid rgba(63, 185, 80, 0.3);
    }
    
    .signal-bearish {
        background: linear-gradient(135deg, rgba(248, 81, 73, 0.2) 0%, rgba(248, 81, 73, 0.1) 100%);
        color: #f85149;
        border: 1px solid rgba(248, 81, 73, 0.3);
    }
    
    .signal-neutral {
        background: linear-gradient(135deg, rgba(139, 148, 158, 0.2) 0%, rgba(139, 148, 158, 0.1) 100%);
        color: #8b949e;
        border: 1px solid rgba(139, 148, 158, 0.3);
    }
    
    /* 位置条 */
    .position-bar-container {
        background: #21262d;
        border-radius: 8px;
        padding: 4px;
        margin: 8px 0;
    }
    
    .position-bar {
        height: 10px;
        border-radius: 6px;
        transition: width 0.5s ease;
    }
    
    /* 表格样式 */
    .dataframe {
        background-color: #161b22 !important;
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* 按钮样式 */
    .stButton > button {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(46, 160, 67, 0.4);
    }
    
    /* Tab 样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #161b22;
        padding: 8px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        padding: 12px 24px;
        color: #8b949e;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        color: white;
    }
    
    /* 隐藏 Streamlit 默认元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 分隔线 */
    .divider {
        height: 1px;
        background: linear-gradient(90deg, transparent 0%, #30363d 50%, transparent 100%);
        margin: 24px 0;
    }
    
    /* 分析模块标题 */
    .section-title {
        font-size: 18px;
        font-weight: 600;
        color: #e6edf3;
        margin: 24px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid #30363d;
    }
    
    /* 持仓行 */
    .ticker-badge {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%);
        color: white;
        padding: 6px 12px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 14px;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)


# ==================== 数据库操作 ====================
def init_db():
    """初始化 SQLite 数据库"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS holdings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL UNIQUE,
            shares REAL NOT NULL,
            avg_cost REAL NOT NULL,
            target_growth REAL DEFAULT 0.3,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS account (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            cash_balance REAL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("INSERT OR IGNORE INTO account (id, cash_balance) VALUES (1, 0)")
    
    conn.commit()
    conn.close()


def get_holdings() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM holdings ORDER BY ticker", conn)
    conn.close()
    return df


def get_cash_balance() -> float:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT cash_balance FROM account WHERE id = 1")
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0.0


def update_cash_balance(amount: float):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE account SET cash_balance = ?, updated_at = CURRENT_TIMESTAMP WHERE id = 1", (amount,))
    conn.commit()
    conn.close()


def add_holding(ticker: str, shares: float, avg_cost: float, target_growth: float = 0.3):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO holdings (ticker, shares, avg_cost, target_growth, updated_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (ticker.upper(), shares, avg_cost, target_growth))
    conn.commit()
    conn.close()


def update_holding(ticker: str, shares: float, avg_cost: float, target_growth: float):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE holdings SET shares = ?, avg_cost = ?, target_growth = ?, updated_at = CURRENT_TIMESTAMP WHERE ticker = ?
    """, (shares, avg_cost, target_growth, ticker.upper()))
    conn.commit()
    conn.close()


def delete_holding(ticker: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM holdings WHERE ticker = ?", (ticker.upper(),))
    conn.commit()
    conn.close()


def clear_all_holdings():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM holdings")
    conn.commit()
    conn.close()


def import_holdings_from_df(df: pd.DataFrame):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for _, row in df.iterrows():
        ticker = str(row.get('ticker', row.get('Ticker', row.get('股票代码', '')))).upper().strip()
        shares = float(row.get('shares', row.get('Shares', row.get('股数', row.get('持有数量', 0)))))
        avg_cost = float(row.get('avg_cost', row.get('Cost', row.get('成本', row.get('平均成本', 0)))))
        target_growth = float(row.get('target_growth', row.get('Target', row.get('目标增长率', 0.3))))
        
        if ticker and shares > 0 and avg_cost > 0:
            cursor.execute("""
                INSERT OR REPLACE INTO holdings (ticker, shares, avg_cost, target_growth, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (ticker, shares, avg_cost, target_growth))
    
    conn.commit()
    conn.close()


def reset_db_with_samples():
    clear_all_holdings()
    sample_data = [
        ("AAPL", 100, 175.50, 0.25),
        ("NVDA", 50, 450.00, 0.35),
        ("MSFT", 80, 380.00, 0.20),
        ("GOOGL", 30, 140.00, 0.25),
        ("META", 40, 350.00, 0.30),
    ]
    for ticker, shares, avg_cost, target_growth in sample_data:
        add_holding(ticker, shares, avg_cost, target_growth)
    update_cash_balance(10000.0)


# ==================== 数据获取 ====================
@st.cache_data(ttl=CACHE_TTL)
def get_stock_info(ticker: str) -> Dict[str, Any]:
    """获取股票基本信息"""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "price": info.get("currentPrice") or info.get("regularMarketPrice", 0),
            "forward_pe": info.get("forwardPE"),
            "trailing_pe": info.get("trailingPE"),
            "earnings_growth": info.get("earningsGrowth"),
            "peg_ratio": info.get("pegRatio"),
            "52w_high": info.get("fiftyTwoWeekHigh"),
            "52w_low": info.get("fiftyTwoWeekLow"),
            "name": info.get("shortName", ticker),
            "market_cap": info.get("marketCap"),
            "enterprise_value": info.get("enterpriseValue"),
            "total_debt": info.get("totalDebt"),
            "total_cash": info.get("totalCash"),
            "free_cash_flow": info.get("freeCashflow"),
            "operating_cash_flow": info.get("operatingCashflow"),
            "net_income": info.get("netIncomeToCommon"),
            "ebitda": info.get("ebitda"),
            "total_revenue": info.get("totalRevenue"),
            "gross_profit": info.get("grossProfits"),
            "operating_income": info.get("operatingIncome"),
            "book_value": info.get("bookValue"),
            "shares_outstanding": info.get("sharesOutstanding"),
            "return_on_equity": info.get("returnOnEquity"),
            "return_on_assets": info.get("returnOnAssets"),
            "current_ratio": info.get("currentRatio"),
            "debt_to_equity": info.get("debtToEquity"),
            "profit_margins": info.get("profitMargins"),
            "operating_margins": info.get("operatingMargins"),
            "gross_margins": info.get("grossMargins"),
        }
    except Exception as e:
        return {"price": 0, "error": str(e)}


@st.cache_data(ttl=CACHE_TTL)
def get_financial_data(ticker: str) -> Dict[str, Any]:
    """
    从 Yahoo Finance 获取财务报表数据
    
    数据来源: yfinance API -> Yahoo Finance
    报表类型: 
        - balance_sheet: 资产负债表 (Total Assets, Total Debt, Cash, Equity 等)
        - income_stmt: 利润表 (Revenue, Gross Profit, Operating Income, Net Income 等)
        - cashflow: 现金流量表 (Operating Cash Flow, Free Cash Flow 等)
    数据时效: 最近一期年报/季报数据 (iloc[:, 0] 取最新一期)
    
    注意: 所有数据直接来自 Yahoo Finance，未经人工修改
    """
    try:
        stock = yf.Ticker(ticker)
        
        # 获取财务报表
        balance_sheet = stock.balance_sheet
        income_stmt = stock.income_stmt
        cash_flow = stock.cashflow
        
        data = {}
        
        # 从资产负债表获取数据
        if not balance_sheet.empty:
            latest = balance_sheet.iloc[:, 0]
            data['total_assets'] = latest.get('Total Assets', 0)
            data['total_liabilities'] = latest.get('Total Liabilities Net Minority Interest', 0) or latest.get('Total Liab', 0)
            data['total_debt'] = latest.get('Total Debt', 0)
            data['long_term_debt'] = latest.get('Long Term Debt', 0)
            data['short_term_debt'] = latest.get('Current Debt', 0) or latest.get('Short Long Term Debt', 0)
            data['cash_and_equivalents'] = latest.get('Cash And Cash Equivalents', 0)
            data['short_term_investments'] = latest.get('Other Short Term Investments', 0) or latest.get('Short Term Investments', 0)
            data['goodwill'] = latest.get('Goodwill', 0)
            data['intangible_assets'] = latest.get('Intangible Assets', 0)
            data['stockholders_equity'] = latest.get('Stockholders Equity', 0) or latest.get('Total Stockholder Equity', 0)
            data['net_tangible_assets'] = latest.get('Net Tangible Assets', 0)
            data['working_capital'] = latest.get('Working Capital', 0)
            data['net_ppe'] = latest.get('Net PPE', 0)  # 净固定资产
            data['current_assets'] = latest.get('Current Assets', 0)
            data['current_liabilities'] = latest.get('Current Liabilities', 0)
        
        # 从利润表获取数据
        if not income_stmt.empty:
            latest = income_stmt.iloc[:, 0]
            data['total_revenue'] = latest.get('Total Revenue', 0)
            data['gross_profit'] = latest.get('Gross Profit', 0)
            data['operating_income'] = latest.get('Operating Income', 0)
            data['ebit'] = latest.get('EBIT', 0) or data.get('operating_income', 0)
            data['net_income'] = latest.get('Net Income', 0)
            data['selling_general_admin'] = latest.get('Selling General And Administration', 0)
            data['research_development'] = latest.get('Research And Development', 0)
            data['interest_expense'] = latest.get('Interest Expense', 0)
        
        # 从现金流量表获取数据
        if not cash_flow.empty:
            latest = cash_flow.iloc[:, 0]
            data['operating_cash_flow'] = latest.get('Operating Cash Flow', 0) or latest.get('Total Cash From Operating Activities', 0)
            data['free_cash_flow'] = latest.get('Free Cash Flow', 0)
            data['capital_expenditure'] = latest.get('Capital Expenditure', 0)
        
        return data
    except Exception as e:
        return {"error": str(e)}


@st.cache_data(ttl=CACHE_TTL)
def get_vix() -> float:
    try:
        vix = yf.Ticker("^VIX")
        return vix.info.get("regularMarketPrice", 0) or 0
    except:
        return 0


@st.cache_data(ttl=CACHE_TTL)
def get_stock_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    try:
        stock = yf.Ticker(ticker)
        return stock.history(period=period)
    except:
        return pd.DataFrame()


# ==================== 金氏六要素分析 ====================
def analyze_jin_six_factors(info: Dict, fin_data: Dict) -> Dict[str, Dict]:
    """
    金氏财报六要素分析
    1. 负债（偿债能力）
    2. 净现金（财务安全垫）
    3. 经营活动现金流（盈利质量）
    4. 开销合理性（管理效率）
    5. 真实利润（核心造血能力）
    6. 扣除商誉的净资产（资产真实性）
    """
    results = {}
    
    # 1. 负债分析
    total_debt = fin_data.get('total_debt', 0) or info.get('total_debt', 0) or 0
    total_assets = fin_data.get('total_assets', 0) or 1
    equity = fin_data.get('stockholders_equity', 0) or 1
    debt_ratio = (total_debt / total_assets * 100) if total_assets else 0
    debt_to_equity = info.get('debt_to_equity', 0) or (total_debt / equity * 100 if equity else 0)
    
    debt_status = "positive" if debt_ratio < 30 else "warning" if debt_ratio < 50 else "negative"
    results['debt'] = {
        'title': '负债水平',
        'value': f"{debt_ratio:.1f}%",
        'status': debt_status,
        'badge': '低负债' if debt_status == 'positive' else '中等' if debt_status == 'warning' else '高负债',
        'detail': f"总负债: ${total_debt/1e9:.2f}B | D/E: {debt_to_equity:.1f}%",
        'desc': '有息负债是定时炸弹，低负债公司抗风险能力强'
    }
    
    # 2. 净现金分析
    cash = fin_data.get('cash_and_equivalents', 0) or info.get('total_cash', 0) or 0
    short_invest = fin_data.get('short_term_investments', 0) or 0
    net_cash = cash + short_invest - total_debt
    
    cash_status = "positive" if net_cash > 0 else "negative"
    results['net_cash'] = {
        'title': '净现金',
        'value': f"${net_cash/1e9:.2f}B",
        'status': cash_status,
        'badge': '现金充裕' if cash_status == 'positive' else '净负债',
        'detail': f"现金: ${cash/1e9:.2f}B | 短投: ${short_invest/1e9:.2f}B",
        'desc': '净现金为正意味着有能力并购、回购或分红'
    }
    
    # 3. 经营现金流 vs 净利润
    ocf = fin_data.get('operating_cash_flow', 0) or info.get('operating_cash_flow', 0) or 0
    net_income = fin_data.get('net_income', 0) or info.get('net_income', 0) or 1
    ocf_ratio = (ocf / net_income * 100) if net_income and net_income != 0 else 0
    
    ocf_status = "positive" if ocf_ratio > 80 else "warning" if ocf_ratio > 50 else "negative"
    results['cash_flow'] = {
        'title': '现金流质量',
        'value': f"{ocf_ratio:.0f}%",
        'status': ocf_status,
        'badge': '优质' if ocf_status == 'positive' else '一般' if ocf_status == 'warning' else '存疑',
        'detail': f"经营现金流: ${ocf/1e9:.2f}B | 净利润: ${net_income/1e9:.2f}B",
        'desc': '现金流/净利润 > 80% 说明利润是真金白银'
    }
    
    # 4. 费用率分析
    revenue = fin_data.get('total_revenue', 0) or info.get('total_revenue', 0) or 1
    gross_profit = fin_data.get('gross_profit', 0) or info.get('gross_profit', 0) or revenue
    sga = fin_data.get('selling_general_admin', 0) or 0
    rd = fin_data.get('research_development', 0) or 0
    
    expense_ratio = ((sga + rd) / gross_profit * 100) if gross_profit else 0
    
    expense_status = "positive" if expense_ratio < 50 else "warning" if expense_ratio < 70 else "negative"
    results['expense'] = {
        'title': '费用控制',
        'value': f"{expense_ratio:.1f}%",
        'status': expense_status,
        'badge': '高效' if expense_status == 'positive' else '一般' if expense_status == 'warning' else '偏高',
        'detail': f"销管费: ${sga/1e9:.2f}B | 研发: ${rd/1e9:.2f}B",
        'desc': '费用占毛利比例反映管理效率和竞争力'
    }
    
    # 5. 真实利润（营业利润）
    operating_income = fin_data.get('operating_income', 0) or info.get('operating_income', 0) or 0
    op_margin = info.get('operating_margins', 0) or (operating_income / revenue * 100 if revenue else 0)
    if isinstance(op_margin, float) and op_margin < 1:
        op_margin = op_margin * 100
    
    profit_status = "positive" if op_margin > 20 else "warning" if op_margin > 10 else "negative"
    results['real_profit'] = {
        'title': '营业利润率',
        'value': f"{op_margin:.1f}%",
        'status': profit_status,
        'badge': '优秀' if profit_status == 'positive' else '一般' if profit_status == 'warning' else '偏低',
        'detail': f"营业利润: ${operating_income/1e9:.2f}B",
        'desc': '扣除非经常性损益后的主营业务盈利能力'
    }
    
    # 6. 扣除商誉的净资产 & 真实ROE
    goodwill = fin_data.get('goodwill', 0) or 0
    intangibles = fin_data.get('intangible_assets', 0) or 0
    tangible_equity = equity - goodwill - intangibles
    
    roe = info.get('return_on_equity', 0) or 0
    if isinstance(roe, float) and roe < 1:
        roe = roe * 100
    
    # 计算真实ROE（基于有形净资产）
    true_roe = (net_income / tangible_equity * 100) if tangible_equity > 0 else 0
    
    roe_status = "positive" if true_roe > 15 else "warning" if true_roe > 10 else "negative"
    results['tangible_equity'] = {
        'title': '真实ROE',
        'value': f"{true_roe:.1f}%",
        'status': roe_status,
        'badge': '优秀' if roe_status == 'positive' else '一般' if roe_status == 'warning' else '偏低',
        'detail': f"有形净资产: ${tangible_equity/1e9:.2f}B | 商誉: ${goodwill/1e9:.2f}B",
        'desc': '扣除商誉后的ROE更能反映真实家底'
    }
    
    return results


# ==================== 神奇公式分析 ====================
def analyze_magic_formula(info: Dict, fin_data: Dict) -> Dict[str, Any]:
    """
    神奇公式 (Magic Formula) 分析
    1. ROC (资本回报率) = EBIT / (净营运资本 + 净固定资产)
    2. EY (收益率) = EBIT / 企业价值 (EV)
    """
    results = {}
    
    # 获取EBIT
    ebit = fin_data.get('ebit', 0) or fin_data.get('operating_income', 0) or info.get('operating_income', 0) or 0
    
    # 计算净营运资本 = 流动资产 - 流动负债
    current_assets = fin_data.get('current_assets', 0) or 0
    current_liabilities = fin_data.get('current_liabilities', 0) or 0
    net_working_capital = current_assets - current_liabilities
    
    # 净固定资产
    net_ppe = fin_data.get('net_ppe', 0) or 0
    
    # 投入资本
    invested_capital = net_working_capital + net_ppe
    
    # 1. ROC (资本回报率)
    roc = (ebit / invested_capital * 100) if invested_capital > 0 else 0
    
    roc_status = "positive" if roc > 20 else "warning" if roc > 10 else "negative"
    results['roc'] = {
        'value': roc,
        'status': roc_status,
        'label': '印钞机' if roc > 20 else '一般生意' if roc > 10 else '苦生意',
        'detail': f"EBIT: ${ebit/1e9:.2f}B | 投入资本: ${invested_capital/1e9:.2f}B"
    }
    
    # 2. EY (收益率) = EBIT / EV
    ev = info.get('enterprise_value', 0) or 0
    ey = (ebit / ev * 100) if ev > 0 else 0
    
    # 与无风险利率对比 (假设10年期国债约4%)
    risk_free_rate = 4.0
    ey_premium = ey - risk_free_rate
    
    ey_status = "positive" if ey > 8 else "warning" if ey > 5 else "negative"
    results['ey'] = {
        'value': ey,
        'status': ey_status,
        'label': '极具吸引力' if ey > 8 else '合理' if ey > 5 else '偏贵',
        'premium': ey_premium,
        'detail': f"EV: ${ev/1e9:.2f}B | 风险溢价: {ey_premium:.1f}%"
    }
    
    # 综合评分
    score = 0
    if roc > 20: score += 2
    elif roc > 10: score += 1
    if ey > 8: score += 2
    elif ey > 5: score += 1
    
    results['score'] = score
    results['max_score'] = 4
    
    return results


# ==================== 技术指标 ====================
def calculate_macd(df: pd.DataFrame, fast: int = 6, slow: int = 13, signal: int = 5) -> pd.DataFrame:
    df = df.copy()
    df['EMA_fast'] = df['Close'].ewm(span=fast, adjust=False).mean()
    df['EMA_slow'] = df['Close'].ewm(span=slow, adjust=False).mean()
    df['DIF'] = df['EMA_fast'] - df['EMA_slow']
    df['DEA'] = df['DIF'].ewm(span=signal, adjust=False).mean()
    df['Histogram'] = (df['DIF'] - df['DEA']) * 2
    return df


def calculate_ma(df: pd.DataFrame, period: int = 200) -> pd.DataFrame:
    df = df.copy()
    df[f'MA{period}'] = df['Close'].rolling(window=period).mean()
    return df


def detect_macd_signals(df: pd.DataFrame) -> list:
    """
    检测 MACD 技术信号，返回信号列表
    每个信号包含: (信号名称, 信号类型, 详细解读)
    """
    signals = []
    if len(df) < 10:
        return signals
    
    dif = df['DIF'].iloc[-1]
    dea = df['DEA'].iloc[-1]
    dif_prev = df['DIF'].iloc[-2]
    dea_prev = df['DEA'].iloc[-2]
    histogram = df['Histogram'].iloc[-1]
    histogram_prev = df['Histogram'].iloc[-2]
    
    # 1. 金叉/死叉信号
    if dif > dea and dif_prev <= dea_prev:
        if dif < 0 and dea < 0:
            signals.append(("Golden Cross", "bullish", 
                "金叉（零轴下）: DIF上穿DEA，位于零轴下方。这是较强的走强信号，表明空头势力减弱，可能开始反弹。"))
        else:
            signals.append(("Golden Cross", "bullish", 
                "金叉（零轴上）: DIF上穿DEA，位于零轴上方。这是强势中的加速信号，多头势力增强。"))
    
    if dif < dea and dif_prev >= dea_prev:
        if dif > 0 and dea > 0:
            signals.append(("Death Cross", "bearish", 
                "死叉（零轴上）: DIF下穿DEA，位于零轴上方。这是走弱信号，多头势力减弱，可能开始回调。"))
        else:
            signals.append(("Death Cross", "bearish", 
                "死叉（零轴下）: DIF下穿DEA，位于零轴下方。这是较强的弱势信号，空头势力增强。"))
    
    # 2. 零轴位置信号
    if dif > 0 and dea > 0:
        signals.append(("Above Zero", "bullish", 
            "零轴上方: DIF和DEA均在零轴上方，表明当前处于多头市场，短期均线在长期均线上方。"))
    elif dif < 0 and dea < 0:
        signals.append(("Below Zero", "bearish", 
            "零轴下方: DIF和DEA均在零轴下方，表明当前处于空头市场，短期均线在长期均线下方。"))
    
    # 3. 柱状图趋势
    if histogram > 0 and histogram > histogram_prev:
        signals.append(("Histogram Expanding", "bullish", 
            "红柱放大: MACD柱状图正在放大，多头动能增强，上涨动力充足。"))
    elif histogram > 0 and histogram < histogram_prev:
        signals.append(("Histogram Shrinking", "neutral", 
            "红柱缩短: MACD柱状图正在缩短，多头动能减弱，上涨动力不足，需警惕回调。"))
    elif histogram < 0 and histogram < histogram_prev:
        signals.append(("Histogram Deepening", "bearish", 
            "绿柱加深: MACD柱状图负值加深，空头动能增强，下跌动力充足。"))
    elif histogram < 0 and histogram > histogram_prev:
        signals.append(("Histogram Recovering", "neutral", 
            "绿柱缩短: MACD柱状图负值减小，空头动能减弱，下跌动力不足，可能反弹。"))
    
    # 4. 背离检测（简化版）
    if len(df) >= 30:
        # 检查近期价格和MACD的背离
        recent_prices = df['Close'].tail(30)
        recent_dif = df['DIF'].tail(30)
        
        price_high_idx = recent_prices.idxmax()
        price_low_idx = recent_prices.idxmin()
        dif_high_idx = recent_dif.idxmax()
        dif_low_idx = recent_dif.idxmin()
        
        # 顶背离: 价格创新高但DIF未创新高
        if price_high_idx > dif_high_idx and recent_prices.iloc[-5:].max() >= recent_prices.max() * 0.98:
            if recent_dif.iloc[-5:].max() < recent_dif.max() * 0.9:
                signals.append(("Top Divergence", "bearish", 
                    "顶背离: 价格创新高但MACD未创新高，表明上涨动能衰竭，可能即将见顶回调。这是重要的警示信号。"))
        
        # 底背离: 价格创新低但DIF未创新低
        if price_low_idx > dif_low_idx and recent_prices.iloc[-5:].min() <= recent_prices.min() * 1.02:
            if recent_dif.iloc[-5:].min() > recent_dif.min() * 0.9:
                signals.append(("Bottom Divergence", "bullish", 
                    "底背离: 价格创新低但MACD未创新低，表明下跌动能衰竭，可能即将见底反弹。这是重要的走强信号。"))
    
    return signals


def detect_price_signals(df: pd.DataFrame, fib_levels: Dict[str, float]) -> list:
    """
    检测价格相关技术信号
    """
    signals = []
    if len(df) < 5:
        return signals
    
    current_price = df['Close'].iloc[-1]
    ma200 = df['MA200'].iloc[-1] if 'MA200' in df.columns and not pd.isna(df['MA200'].iloc[-1]) else None
    
    # MA200 信号
    if ma200:
        if current_price > ma200:
            pct_above = (current_price - ma200) / ma200 * 100
            if pct_above < 5:
                signals.append(("Near MA200 Support", "bullish", 
                    f"MA200支撑: 当前价格在MA200上方{pct_above:.1f}%，接近均线支撑位。MA200是重要的长期趋势线，在其上方表明长期趋势向好。"))
            else:
                signals.append(("Above MA200", "bullish", 
                    f"MA200上方: 当前价格在MA200上方{pct_above:.1f}%，处于长期上升趋势中。"))
        else:
            pct_below = (ma200 - current_price) / ma200 * 100
            if pct_below < 5:
                signals.append(("Near MA200 Resistance", "neutral", 
                    f"MA200压力: 当前价格在MA200下方{pct_below:.1f}%，接近均线压力位。突破MA200可能确认趋势反转。"))
            else:
                signals.append(("Below MA200", "bearish", 
                    f"MA200下方: 当前价格在MA200下方{pct_below:.1f}%，处于长期下降趋势中。"))
    
    # 斜波那契位置信号
    fib_618 = fib_levels.get("0.618", 0)
    fib_382 = fib_levels.get("0.382", 0)
    fib_5 = fib_levels.get("0.5", 0)
    
    tolerance = 0.02  # 2% 容差
    
    if abs(current_price - fib_618) / fib_618 < tolerance:
        signals.append(("At Fib 0.618", "neutral", 
            "斜波那契 0.618: 当前价格接近黄金分割位0.618，这是重要的支撑/压力位，常见反转点。"))
    elif abs(current_price - fib_382) / fib_382 < tolerance:
        signals.append(("At Fib 0.382", "neutral", 
            "斜波那契 0.382: 当前价格接近斜波那契位0.382，这是常见的回调位置。"))
    elif abs(current_price - fib_5) / fib_5 < tolerance:
        signals.append(("At Fib 0.5", "neutral", 
            "斜波那契 0.5: 当前价格接近50%回撒位，这是心理中位，常见支撑/压力位。"))
    
    return signals


def calculate_fibonacci_levels(high: float, low: float) -> Dict[str, float]:
    diff = high - low
    return {
        "0.0 (High)": high,
        "0.236": high - diff * 0.236,
        "0.382": high - diff * 0.382,
        "0.5": high - diff * 0.5,
        "0.618": high - diff * 0.618,
        "0.786": high - diff * 0.786,
        "1.0 (Low)": low
    }


# ==================== 页面组件 ====================
def render_page_header(icon: str, title: str, subtitle: str):
    st.markdown(f"""
    <div class="page-header">
        <h1 class="page-title">{icon} {title}</h1>
        <p class="page-subtitle">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def render_info_card(title: str, content: str):
    st.markdown(f"""
    <div class="info-card">
        <h4>💡 {title}</h4>
        <p>{content}</p>
    </div>
    """, unsafe_allow_html=True)


def render_factor_card(factor: Dict):
    status_class = factor['status']
    badge_class = f"bg-{status_class}"
    
    st.markdown(f"""
    <div class="factor-card">
        <div class="factor-header">
            <span class="factor-title">{factor['title']}</span>
            <span class="factor-badge {badge_class}">{factor['badge']}</span>
        </div>
        <div class="factor-value {status_class}">{factor['value']}</div>
        <div class="factor-desc">{factor['detail']}</div>
        <div class="factor-desc" style="margin-top: 8px; font-style: italic;">{factor['desc']}</div>
    </div>
    """, unsafe_allow_html=True)


# ==================== 页面: 资产指挥部 ====================
def page_portfolio_hq():
    render_page_header("📊", "资产指挥部", "Portfolio HQ - 高效的资产管理与监控中心")
    
    render_info_card(
        "功能说明",
        "管理您的股票持仓和现金。支持手动添加/编辑持仓，或通过 Excel/CSV 文件批量导入。"
        "系统自动获取实时价格并计算盈亏。点击「📊 分析」可跳转至战术分析页面深入研究。"
    )
    
    init_db()
    holdings = get_holdings()
    cash_balance = get_cash_balance()
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("🔄 刷新数据", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with col2:
        if st.button("📥 初始化示例", use_container_width=True):
            reset_db_with_samples()
            st.success("已加载示例数据")
            st.rerun()
    with col3:
        if st.button("➕ 添加持仓", use_container_width=True):
            st.session_state.show_add_form = True
    with col4:
        if st.button("📤 导入数据", use_container_width=True):
            st.session_state.show_import = True
    
    # 现金管理
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    with st.expander("💰 现金管理", expanded=False):
        col1, col2 = st.columns([3, 1])
        with col1:
            new_cash = st.number_input("现金余额 ($)", value=float(cash_balance), min_value=0.0, step=100.0, format="%.2f")
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("更新现金", use_container_width=True):
                update_cash_balance(new_cash)
                st.success("现金余额已更新")
                st.rerun()
    
    # 导入功能
    if st.session_state.get("show_import", False):
        with st.expander("📤 导入持仓数据", expanded=True):
            render_info_card("导入说明", "支持 Excel (.xlsx) 或 CSV 文件。需包含列：ticker/股票代码, shares/股数, avg_cost/成本。")
            
            uploaded_file = st.file_uploader("选择文件", type=['xlsx', 'xls', 'csv'], key="import_file")
            
            col1, col2 = st.columns(2)
            with col1:
                import_cash = st.number_input("同时设置现金余额 ($)", value=0.0, min_value=0.0, step=100.0)
            with col2:
                clear_before_import = st.checkbox("导入前清空现有持仓", value=False)
            
            if uploaded_file is not None:
                try:
                    if uploaded_file.name.endswith('.csv'):
                        df = pd.read_csv(uploaded_file)
                    else:
                        df = pd.read_excel(uploaded_file)
                    
                    st.write("预览数据：")
                    st.dataframe(df.head(10), use_container_width=True)
                    
                    if st.button("确认导入", type="primary"):
                        if clear_before_import:
                            clear_all_holdings()
                        import_holdings_from_df(df)
                        if import_cash > 0:
                            update_cash_balance(import_cash)
                        st.session_state.show_import = False
                        st.success(f"成功导入 {len(df)} 条持仓记录")
                        st.rerun()
                except Exception as e:
                    st.error(f"导入失败: {str(e)}")
            
            if st.button("取消"):
                st.session_state.show_import = False
                st.rerun()
    
    # 添加持仓表单
    if st.session_state.get("show_add_form", False):
        with st.expander("➕ 添加新持仓", expanded=True):
            with st.form("add_holding_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_ticker = st.text_input("股票代码", placeholder="如 AAPL")
                    new_shares = st.number_input("持有股数", min_value=0.0, step=1.0, format="%.2f")
                with col2:
                    new_cost = st.number_input("平均成本 ($)", min_value=0.0, step=0.01, format="%.2f")
                    new_growth = st.number_input("目标增长率", min_value=0.0, max_value=1.0, value=0.3, step=0.05)
                
                col1, col2 = st.columns(2)
                with col1:
                    submitted = st.form_submit_button("确认添加", use_container_width=True)
                with col2:
                    if st.form_submit_button("取消", use_container_width=True):
                        st.session_state.show_add_form = False
                        st.rerun()
                
                if submitted and new_ticker and new_shares > 0 and new_cost > 0:
                    add_holding(new_ticker, new_shares, new_cost, new_growth)
                    st.session_state.show_add_form = False
                    st.success(f"已添加 {new_ticker.upper()}")
                    st.rerun()
    
    if holdings.empty and cash_balance == 0:
        st.info("📭 暂无持仓数据，请点击「初始化示例」加载示例数据，或通过「导入数据」导入您的持仓")
        return
    
    # 计算实时数据
    portfolio_data = []
    total_cost = 0
    total_value = 0
    
    with st.spinner("正在获取实时行情..."):
        for _, row in holdings.iterrows():
            info = get_stock_info(row['ticker'])
            price = info.get('price', 0)
            if price == 0:
                continue
            
            cost = row['shares'] * row['avg_cost']
            value = row['shares'] * price
            pnl = value - cost
            pnl_pct = (pnl / cost * 100) if cost > 0 else 0
            
            peg = info.get('peg_ratio')
            
            portfolio_data.append({
                'ticker': row['ticker'],
                'name': info.get('name', row['ticker']),
                'shares': row['shares'],
                'avg_cost': row['avg_cost'],
                'price': price,
                'cost': cost,
                'value': value,
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'peg': peg,
                'target_growth': row['target_growth']
            })
            
            total_cost += cost
            total_value += value
    
    total_pnl = total_value - total_cost
    total_pnl_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0
    net_worth = total_value + cash_balance
    
    # 汇总指标
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">净资产</div>
            <div class="metric-value-lg">${net_worth:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">持仓市值</div>
            <div class="metric-value-lg">${total_value:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        pnl_class = "positive" if total_pnl >= 0 else "negative"
        pnl_sign = "+" if total_pnl >= 0 else ""
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">总盈亏</div>
            <div class="metric-value-lg {pnl_class}">{pnl_sign}${total_pnl:,.0f}</div>
            <div class="metric-change bg-{pnl_class}">{pnl_sign}{total_pnl_pct:.2f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">现金</div>
            <div class="metric-value-lg">${cash_balance:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # 持仓列表
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 持仓明细</div>', unsafe_allow_html=True)
    
    if portfolio_data:
        for item in portfolio_data:
            col1, col2, col3, col4, col5, col6 = st.columns([1.5, 2.5, 1.5, 1.5, 1.5, 1])
            
            with col1:
                st.markdown(f'<span class="ticker-badge">{item["ticker"]}</span>', unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"**{item['name'][:20]}**")
                st.caption(f"{item['shares']:.0f} 股 @ ${item['avg_cost']:.2f}")
            
            with col3:
                st.markdown(f"**${item['price']:.2f}**")
                st.caption(f"市值: ${item['value']:,.0f}")
            
            with col4:
                pnl_color = "positive" if item['pnl_pct'] >= 0 else "negative"
                pnl_sign = "+" if item['pnl_pct'] >= 0 else ""
                st.markdown(f'<span class="{pnl_color}" style="font-size: 18px; font-weight: 600;">{pnl_sign}{item["pnl_pct"]:.1f}%</span>', unsafe_allow_html=True)
                st.caption(f"{pnl_sign}${item['pnl']:,.0f}")
            
            with col5:
                if item['peg']:
                    peg_color = "negative" if item['peg'] > 2.0 else "positive" if item['peg'] < 1.0 else "warning"
                    st.markdown(f'<span class="{peg_color}">PEG: {item["peg"]:.2f}</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="neutral">PEG: N/A</span>', unsafe_allow_html=True)
            
            with col6:
                if st.button("📊", key=f"analyze_{item['ticker']}", help="分析"):
                    st.session_state.selected_ticker = item['ticker']
                    st.session_state.page = "strategy"
                    st.rerun()
            
            st.markdown("---")
    
    # 编辑持仓
    with st.expander("🔧 编辑持仓"):
        if portfolio_data:
            ticker_to_edit = st.selectbox("选择股票", options=[item['ticker'] for item in portfolio_data])
            
            if ticker_to_edit:
                current = next((item for item in portfolio_data if item['ticker'] == ticker_to_edit), None)
                if current:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        edit_shares = st.number_input("股数", value=float(current['shares']), min_value=0.0, step=1.0, format="%.2f")
                    with col2:
                        edit_cost = st.number_input("平均成本", value=float(current['avg_cost']), min_value=0.0, step=0.01, format="%.2f")
                    with col3:
                        edit_growth = st.number_input("目标增长率", value=float(current['target_growth']), min_value=0.0, max_value=1.0, step=0.05)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("💾 保存修改", use_container_width=True):
                            update_holding(ticker_to_edit, edit_shares, edit_cost, edit_growth)
                            st.success("已更新")
                            st.rerun()
                    with col2:
                        if st.button("🗑️ 删除持仓", use_container_width=True):
                            delete_holding(ticker_to_edit)
                            st.success("已删除")
                            st.rerun()


# ==================== 页面: 金氏战术分析 ====================
def page_strategy_dashboard():
    render_page_header("🎯", "金氏战术分析", "Strategy Dashboard - 金氏六要素 + 神奇公式 + 技术分析")
    
    render_info_card(
        "分析框架",
        "本页面整合三大分析视角：① 金氏财报六要素（负债、净现金、现金流、费用率、利润、净资产）"
        "② 神奇公式（ROC资本回报率 + EY收益率）③ 技术图表（K线、MA200、斜波那契、MACD）。所有指标均由代码客观计算。"
    )
    
    # 数据来源说明
    st.markdown('''
    <div style="background: linear-gradient(135deg, #1a1f2e 0%, #161b22 100%); border: 1px solid #30363d; border-radius: 8px; padding: 12px 16px; margin-bottom: 16px;">
        <div style="color: #8b949e; font-size: 12px;">
            <strong>📊 数据来源与保真说明</strong><br>
            • <strong>财务数据</strong>: 直接调用 yfinance API 从 Yahoo Finance 获取，包括资产负债表、利润表、现金流量表<br>
            • <strong>价格数据</strong>: 实时获取 Yahoo Finance 行情数据，延迟约 15 分钟<br>
            • <strong>指标计算</strong>: 所有指标由 Python 代码客观计算，公式透明可查<br>
            • <strong>数据缓存</strong>: 5 分钟缓存以提升性能，点击“刷新数据”可强制更新
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    holdings = get_holdings()
    ticker_options = holdings['ticker'].tolist() if not holdings.empty else []
    default_ticker = st.session_state.get("selected_ticker", "")
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        ticker = st.text_input("股票代码", value=default_ticker, placeholder="输入股票代码，如 AAPL、NVDA、MSFT").upper().strip()
    with col2:
        if ticker_options:
            selected = st.selectbox("从持仓选择", [""] + ticker_options)
            if selected:
                ticker = selected
    
    if not ticker:
        st.info("👆 请输入或选择股票代码开始分析")
        return
    
    # 获取数据
    with st.spinner(f"正在获取 {ticker} 数据..."):
        info = get_stock_info(ticker)
        fin_data = get_financial_data(ticker)
        history = get_stock_history(ticker, "1y")
        vix = get_vix()
    
    if history.empty or info.get('price', 0) == 0:
        st.error(f"❌ 无法获取 {ticker} 的数据，请检查股票代码是否正确")
        return
    
    current_price = info.get('price', history['Close'].iloc[-1])
    
    # ===== 神奇公式分析 =====
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🪄 神奇公式 (Magic Formula)</div>', unsafe_allow_html=True)
    
    render_info_card(
        "指标说明",
        "ROC（资本回报率）= EBIT / 投入资本，衡量企业盈利质量，>20% 为印钞机。"
        "EY（收益率）= EBIT / EV，衡量价格是否便宜，>8% 极具吸引力。综合评分满分4分。"
    )
    
    magic = analyze_magic_formula(info, fin_data)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        roc = magic['roc']
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">ROC 资本回报率</div>
            <div class="metric-value-lg {roc['status']}">{roc['value']:.1f}%</div>
            <div class="metric-change bg-{roc['status']}">{roc['label']}</div>
            <div style="font-size: 11px; color: #8b949e; margin-top: 8px;">{roc['detail']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        ey = magic['ey']
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">EY 收益率</div>
            <div class="metric-value-lg {ey['status']}">{ey['value']:.1f}%</div>
            <div class="metric-change bg-{ey['status']}">{ey['label']}</div>
            <div style="font-size: 11px; color: #8b949e; margin-top: 8px;">风险溢价: {ey['premium']:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        score = magic['score']
        score_status = "positive" if score >= 3 else "warning" if score >= 2 else "negative"
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">综合评分</div>
            <div class="metric-value-lg {score_status}">{score} / {magic['max_score']}</div>
            <div class="metric-change bg-{score_status}">{'优质便宜' if score >= 3 else '一般' if score >= 2 else '需谨慎'}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # ===== 金氏六要素 =====
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 金氏财报六要素</div>', unsafe_allow_html=True)
    
    render_info_card(
        "分析逻辑",
        "如同给企业做体检：负债和现金是血压心跳，现金流是血液循环，费用率反映新陈代谢，"
        "利润是造血能力，净资产是真实家底。先排除烂公司，再研究增长潜力。"
    )
    
    six_factors = analyze_jin_six_factors(info, fin_data)
    
    col1, col2, col3 = st.columns(3)
    
    factors_list = list(six_factors.values())
    with col1:
        render_factor_card(factors_list[0])  # 负债
        render_factor_card(factors_list[1])  # 净现金
    
    with col2:
        render_factor_card(factors_list[2])  # 现金流
        render_factor_card(factors_list[3])  # 费用
    
    with col3:
        render_factor_card(factors_list[4])  # 利润
        render_factor_card(factors_list[5])  # 净资产
    
    # ===== 宏观与位置 =====
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📍 宏观与位置</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        vix_color = "negative" if vix > 25 else "positive" if vix < 15 else "warning"
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">VIX 恐慌指数</div>
            <div class="metric-value-lg {vix_color}">{vix:.2f}</div>
            <div class="metric-change bg-{vix_color}">{'高波动' if vix > 25 else '低波动' if vix < 15 else '中等'}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        high_52w = info.get('52w_high') or history['High'].max()
        low_52w = info.get('52w_low') or history['Low'].min()
        position_pct = ((current_price - low_52w) / (high_52w - low_52w) * 100) if high_52w != low_52w else 50
        position_color = "#3fb950" if position_pct < 30 else "#f85149" if position_pct > 80 else "#d29922"
        
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">52周相对位置</div>
            <div class="metric-value-lg" style="color: {position_color}">{position_pct:.1f}%</div>
            <div class="position-bar-container">
                <div class="position-bar" style="width: {min(position_pct, 100)}%; background: {position_color};"></div>
            </div>
            <div style="font-size: 11px; color: #8b949e;">Low: ${low_52w:.2f} | High: ${high_52w:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        peg = info.get('peg_ratio')
        forward_pe = info.get('forward_pe')
        peg_color = "negative" if peg and peg > 2.0 else "positive" if peg and peg < 1.0 else "warning"
        
        st.markdown(f"""
        <div class="metric-card-lg">
            <div class="metric-label-lg">Forward PE / PEG</div>
            <div class="metric-value-lg {peg_color}">{f'{forward_pe:.1f}' if forward_pe else 'N/A'} / {f'{peg:.2f}' if peg else 'N/A'}</div>
            <div style="font-size: 11px; color: #8b949e; margin-top: 8px;">
                PEG {'< 1.0 低估' if peg and peg < 1.0 else '> 2.0 高估' if peg and peg > 2.0 else '1.0-2.0 合理' if peg else '数据不足'}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # ===== 技术图表 =====
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📈 技术图表</div>', unsafe_allow_html=True)
    
    df = history.copy()
    df = calculate_ma(df, 200)
    df = calculate_macd(df)
    
    recent_120 = df.tail(120)
    fib_high = recent_120['High'].max()
    fib_low = recent_120['Low'].min()
    fib_levels = calculate_fibonacci_levels(fib_high, fib_low)
    
    # 获取所有技术信号
    macd_signals = detect_macd_signals(df)
    price_signals = detect_price_signals(df, fib_levels)
    all_signals = macd_signals + price_signals
    
    # 显示信号标签
    if all_signals:
        signal_html = "<div style='margin: 16px 0;'><strong>技术信号：</strong>"
        for signal_item in all_signals:
            signal_name = signal_item[0]
            signal_type = signal_item[1]
            css_class = f"signal-{signal_type}"
            signal_html += f'<span class="signal-tag {css_class}">{signal_name}</span>'
        signal_html += "</div>"
        st.markdown(signal_html, unsafe_allow_html=True)
    
    # 显示详细解读面板
    if all_signals:
        with st.expander("📊 技术信号详细解读", expanded=True):
            st.markdown('''
            <div class="info-box">
            <strong>💡 解读说明</strong><br>
            以下信号由程序客观计算得出，仅供参考。技术分析是概率游戏，任何单一信号都不构成交易建议。
            </div>
            ''', unsafe_allow_html=True)
            
            for signal_item in all_signals:
                signal_name = signal_item[0]
                signal_type = signal_item[1]
                signal_desc = signal_item[2] if len(signal_item) > 2 else ""
                
                if signal_type == "bullish":
                    icon = "🟢"
                    color = "#3fb950"
                elif signal_type == "bearish":
                    icon = "🔴"
                    color = "#f85149"
                else:
                    icon = "🟡"
                    color = "#d29922"
                
                st.markdown(f'''
                <div style="background: #21262d; border-left: 3px solid {color}; padding: 12px 16px; margin: 8px 0; border-radius: 4px;">
                    <div style="font-weight: 600; color: {color}; margin-bottom: 6px;">{icon} {signal_name}</div>
                    <div style="color: #c9d1d9; font-size: 13px; line-height: 1.6;">{signal_desc}</div>
                </div>
                ''', unsafe_allow_html=True)
    
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        row_heights=[0.65, 0.35],
        subplot_titles=(f'{ticker} K线图 + MA200 + 斐波那契', 'MACD (6,13,5)')
    )
    
    fig.add_trace(
        go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'],
            name='K线', increasing_line_color='#3fb950', increasing_fillcolor='#3fb950',
            decreasing_line_color='#f85149', decreasing_fillcolor='#f85149'
        ), row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=df.index, y=df['MA200'], name='MA200', line=dict(color='#f0883e', width=2)),
        row=1, col=1
    )
    
    fib_colors = {"0.0 (High)": "#3fb950", "0.236": "#58a6ff", "0.382": "#a371f7", "0.5": "#f0883e", "0.618": "#f85149", "0.786": "#db61a2", "1.0 (Low)": "#8b949e"}
    
    for level, price in fib_levels.items():
        fig.add_hline(y=price, line_dash="dash", line_color=fib_colors.get(level, "#8b949e"), line_width=1.5,
                      annotation_text=f"{level}: ${price:.2f}", annotation_position="right",
                      annotation_font_size=12, annotation_font_color=fib_colors.get(level, "#8b949e"), row=1, col=1)
    
    colors = ['#3fb950' if val >= 0 else '#f85149' for val in df['Histogram']]
    fig.add_trace(go.Bar(x=df.index, y=df['Histogram'], name='Histogram', marker_color=colors, opacity=0.7), row=2, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['DIF'], name='DIF', line=dict(color='#58a6ff', width=2.5)), row=2, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['DEA'], name='DEA', line=dict(color='#f0883e', width=2.5)), row=2, col=1)
    fig.add_hline(y=0, line_dash="solid", line_color="#30363d", line_width=1, row=2, col=1)
    
    fig.update_layout(
        template='plotly_dark', paper_bgcolor='#0d1117', plot_bgcolor='#161b22', height=900,
        showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, bgcolor="rgba(22, 27, 34, 0.8)", font=dict(size=14)),
        xaxis_rangeslider_visible=False, margin=dict(l=70, r=140, t=100, b=70),
        font=dict(family="SF Mono, Consolas, monospace", size=14, color="#e6edf3"),
        title=dict(font=dict(size=18))
    )
    
    fig.update_yaxes(gridcolor='#21262d', zerolinecolor='#30363d')
    fig.update_xaxes(gridcolor='#21262d')
    
    config = {'modeBarButtonsToRemove': ['zoom2d', 'pan2d', 'select2d', 'lasso2d'], 'displayModeBar': True, 'displaylogo': False}
    st.plotly_chart(fig, use_container_width=True, config=config)


# ==================== 页面: 交易执行 ====================
def page_execution_lab():
    render_page_header("⚡", "交易执行", "Execution Lab - 纯粹的计算工具，辅助交易决策")
    
    render_info_card(
        "功能说明",
        "三种交易计算工具：金字塔买入（1:1:1.5:2:2.5分批建仓）、倒金字塔止盈（2-3-3-2分批止盈+负成本推演）、做T计算器（日内交易反推卖出价）。"
        "所有计算为纯数学运算，不受市场状态限制。"
    )
    
    holdings = get_holdings()
    ticker_options = holdings['ticker'].tolist() if not holdings.empty else []
    
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    with col1:
        ticker = st.text_input("股票代码", value=st.session_state.get("selected_ticker", ""), placeholder="输入股票代码").upper().strip()
    with col2:
        if ticker_options:
            selected = st.selectbox("从持仓选择", [""] + ticker_options, key="exec_select")
            if selected:
                ticker = selected
    
    current_price = 0.0
    if ticker:
        info = get_stock_info(ticker)
        current_price = float(info.get('price', 0))
        if current_price > 0:
            st.success(f"📊 {ticker} 当前价格: ${current_price:.2f}")
    
    tab1, tab2, tab3 = st.tabs(["🔺 金字塔买入", "🔻 倒金字塔止盈", "🔄 做T计算器"])
    
    with tab1:
        st.subheader("金字塔买入计划")
        render_info_card("策略说明", "采用 1:1:1.5:2:2.5 的比例分5档建仓。随着价格下跌，每档投入资金逐步增加，降低整体持仓成本。")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            base_price = st.number_input("基准价格 ($)", value=current_price if current_price > 0 else 100.0, min_value=0.01, step=0.01, format="%.2f", key="pyramid_base")
        with col2:
            total_budget = st.number_input("总预算 ($)", value=10000.0, min_value=100.0, step=100.0, format="%.2f")
        with col3:
            price_drop_pct = st.number_input("每档跌幅 (%)", value=5.0, min_value=1.0, max_value=20.0, step=1.0, format="%.1f")
        
        if st.button("📊 计算买入计划", use_container_width=True, key="calc_pyramid"):
            if base_price > 0 and total_budget > 0:
                ratios = [1, 1, 1.5, 2, 2.5]
                total_ratio = sum(ratios)
                
                results = []
                total_shares = 0
                total_cost = 0
                
                for i, ratio in enumerate(ratios):
                    level_price = base_price * (1 - price_drop_pct / 100 * i)
                    level_budget = total_budget * (ratio / total_ratio)
                    level_shares = level_budget / level_price
                    
                    results.append({
                        "档位": f"第{i+1}档", "比例": f"{ratio}", "目标价": f"${level_price:.2f}",
                        "预算": f"${level_budget:,.0f}", "股数": f"{level_shares:.1f}", "跌幅": f"-{price_drop_pct * i:.1f}%"
                    })
                    
                    total_shares += level_shares
                    total_cost += level_budget
                
                st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)
                
                avg_cost = total_cost / total_shares if total_shares > 0 else 0
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("综合成本", f"${avg_cost:.2f}")
                with col2:
                    st.metric("总股数", f"{total_shares:.1f}")
                with col3:
                    st.metric("总投入", f"${total_cost:,.0f}")
    
    with tab2:
        st.subheader("倒金字塔止盈计划")
        render_info_card("策略说明", "2-3-3-2 模型：+30%卖20%、+50%卖30%、+80%卖30%、+100%卖20%。逐步锁定利润，同时保留仓位享受后续涨幅。")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            cost_basis = st.number_input("持仓成本 ($)", value=100.0, min_value=0.01, step=0.01, format="%.2f", key="sell_cost")
        with col2:
            total_shares_held = st.number_input("持有股数", value=100.0, min_value=1.0, step=1.0, format="%.2f")
        with col3:
            current_price_sell = st.number_input("当前价格 ($)", value=current_price if current_price > 0 else 100.0, min_value=0.01, step=0.01, format="%.2f", key="sell_current")
        
        if st.button("📊 计算止盈计划", use_container_width=True, key="calc_sell"):
            if cost_basis > 0 and total_shares_held > 0:
                stages = [
                    {"name": "阶段一", "gain_pct": 30, "sell_pct": 20},
                    {"name": "阶段二", "gain_pct": 50, "sell_pct": 30},
                    {"name": "阶段三", "gain_pct": 80, "sell_pct": 30},
                    {"name": "阶段四", "gain_pct": 100, "sell_pct": 20},
                ]
                
                results = []
                remaining_shares = total_shares_held
                total_cash_recovered = 0
                
                for stage in stages:
                    target_price = cost_basis * (1 + stage["gain_pct"] / 100)
                    shares_to_sell = total_shares_held * (stage["sell_pct"] / 100)
                    cash_from_sale = shares_to_sell * target_price
                    
                    results.append({
                        "阶段": stage["name"], "涨幅": f"+{stage['gain_pct']}%", "目标价": f"${target_price:.2f}",
                        "卖出比例": f"{stage['sell_pct']}%", "卖出股数": f"{shares_to_sell:.1f}", "回笼现金": f"${cash_from_sale:,.0f}"
                    })
                    
                    remaining_shares -= shares_to_sell
                    total_cash_recovered += cash_from_sale
                
                st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)
                
                original_total_cost = total_shares_held * cost_basis
                remaining_cost = original_total_cost - total_cash_recovered
                remaining_cost_per_share = remaining_cost / remaining_shares if remaining_shares > 0 else 0
                
                st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("剩余成本/股", f"${remaining_cost_per_share:.2f}", f"剩余 {remaining_shares:.0f} 股")
                with col2:
                    st.metric("预计回笼现金", f"${total_cash_recovered:,.0f}")
                with col3:
                    st.metric("原始总成本", f"${original_total_cost:,.0f}")
    
    with tab3:
        st.subheader("做T计算器")
        render_info_card("策略说明", "输入买入价格、做T股数和目标利润率，系统反推需要达到的卖出价格和价差。")
        
        col1, col2 = st.columns(2)
        with col1:
            t_base_shares = st.number_input("底仓股数", value=100.0, min_value=1.0, step=1.0, format="%.2f", key="t_shares")
            t_buy_price = st.number_input("买入价格 ($)", value=current_price if current_price > 0 else 100.0, min_value=0.01, step=0.01, format="%.2f", key="t_buy")
        with col2:
            t_trade_shares = st.number_input("做T股数", value=50.0, min_value=1.0, step=1.0, format="%.2f", key="t_trade")
            t_target_profit_pct = st.number_input("目标利润率 (%)", value=2.0, min_value=0.1, max_value=20.0, step=0.1, format="%.1f")
        
        if st.button("📊 计算卖出价", use_container_width=True, key="calc_t"):
            if t_buy_price > 0 and t_trade_shares > 0:
                t_cost = t_trade_shares * t_buy_price
                t_target_profit = t_cost * (t_target_profit_pct / 100)
                t_sell_price = (t_cost + t_target_profit) / t_trade_shares
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("买入成本", f"${t_cost:,.2f}")
                with col2:
                    st.metric("目标卖出价", f"${t_sell_price:.2f}")
                with col3:
                    st.metric("预期利润", f"${t_target_profit:,.2f}")
                
                price_diff = t_sell_price - t_buy_price
                price_diff_pct = (price_diff / t_buy_price) * 100
                st.info(f"💡 需要价差: ${price_diff:.2f} ({price_diff_pct:.2f}%)")


# ==================== 主程序 ====================
def main():
    if "page" not in st.session_state:
        st.session_state.page = "portfolio"
    
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 20px 0;">
            <h1 style="font-size: 22px; margin: 0; color: #e6edf3;">📊 Jin's Quant</h1>
            <p style="font-size: 11px; color: #8b949e; margin: 4px 0;">Manager v3.0</p>
            <p style="font-size: 10px; color: #58a6ff; margin: 4px 0;">金氏六要素 + 神奇公式</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        if st.button("📊 资产指挥部", use_container_width=True):
            st.session_state.page = "portfolio"
            st.rerun()
        
        if st.button("🎯 金氏战术分析", use_container_width=True):
            st.session_state.page = "strategy"
            st.rerun()
        
        if st.button("⚡ 交易执行", use_container_width=True):
            st.session_state.page = "execution"
            st.rerun()
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; padding: 16px 0;">
            <p style="font-size: 11px; color: #8b949e; margin: 4px 0;">设计哲学</p>
            <p style="font-size: 13px; color: #58a6ff; margin: 4px 0; font-weight: 600;">客观与高效</p>
            <p style="font-size: 10px; color: #6e7681; margin: 8px 0;">数据来源: Yahoo Finance</p>
        </div>
        """, unsafe_allow_html=True)
    
    if st.session_state.page == "portfolio":
        page_portfolio_hq()
    elif st.session_state.page == "strategy":
        page_strategy_dashboard()
    elif st.session_state.page == "execution":
        page_execution_lab()


if __name__ == "__main__":
    main()
