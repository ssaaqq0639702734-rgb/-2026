# 📊 Jin's Quant Manager v3.0

> **量化交易管理应用** - 金氏六要素 + 神奇公式 + 技术分析

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/)

## 🎯 设计哲学

**客观与高效** - 精准提供数据和计算，将最终决策权完全交给用户。所有指标均由代码客观计算，不做主观判断。

## ✨ 核心功能

### 📊 资产指挥部 (Portfolio HQ)

资产管理与监控中心，提供以下功能：

| 功能 | 说明 |
|------|------|
| 持仓管理 | 添加、编辑、删除股票持仓 |
| 现金管理 | 记录和更新现金余额 |
| 实时数据 | 自动获取实时价格计算盈亏 |
| 数据导入 | 支持 Excel/CSV 批量导入持仓 |
| 快速分析 | 一键跳转至战术分析页面 |

### 🎯 金氏战术分析 (Strategy Dashboard)

整合三大分析视角的综合分析平台：

**金氏财报六要素**

| 要素 | 指标 | 说明 |
|------|------|------|
| 负债水平 | 负债率、D/E | 有息负债是定时炸弹，低负债公司抗风险能力强 |
| 净现金 | 现金 + 短投 - 负债 | 净现金为正意味着有能力并购、回购或分红 |
| 现金流质量 | 经营现金流/净利润 | >80% 说明利润是真金白银 |
| 费用控制 | 费用/毛利 | 反映管理效率和竞争力 |
| 营业利润率 | 营业利润/收入 | 扣除非经常性损益后的主营业务盈利能力 |
| 真实ROE | 净利润/有形净资产 | 扣除商誉后的ROE更能反映真实家底 |

**神奇公式 (Magic Formula)**

| 指标 | 公式 | 评判标准 |
|------|------|----------|
| ROC 资本回报率 | EBIT / 投入资本 | >20% 印钞机，10-20% 一般，<10% 苦生意 |
| EY 收益率 | EBIT / 企业价值 | >8% 极具吸引力，5-8% 合理，<5% 偏贵 |

**技术图表**

包含 K线图、MA200 均线、斐波那契回撤线、MACD(6,13,5) 指标，自动检测金叉、死叉等技术信号并提供详细解读。

### ⚡ 交易执行 (Execution Lab)

纯粹的计算工具，不受市场状态限制：

| 工具 | 模型 | 说明 |
|------|------|------|
| 金字塔买入 | 1:1:1.5:2:2.5 | 分5档建仓，随价格下跌逐步加仓 |
| 倒金字塔止盈 | 2-3-3-2 | +30%卖20%、+50%卖30%、+80%卖30%、+100%卖20% |
| 做T计算器 | 利润率反推 | 输入目标利润率，反推卖出价 |

## 📈 数据来源

- **财务数据**: yfinance API → Yahoo Finance（资产负债表、利润表、现金流量表）
- **价格数据**: Yahoo Finance 实时行情（延迟约 15 分钟）
- **指标计算**: Python 代码客观计算，公式透明可查

## 🚀 快速开始

### 本地运行

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/jins-quant-manager.git
cd jins-quant-manager

# 安装依赖
pip install -r requirements.txt

# 启动应用
streamlit run app.py
```

### Streamlit Cloud 部署

1. Fork 此仓库到您的 GitHub
2. 访问 [share.streamlit.io](https://share.streamlit.io)
3. 选择仓库和 `app.py` 文件
4. 点击 Deploy

## 📁 项目结构

```
jins-quant-manager/
├── app.py                 # 主应用程序
├── requirements.txt       # Python 依赖
├── README.md             # 项目说明
├── .gitignore            # Git 忽略文件
└── .streamlit/
    └── config.toml       # Streamlit 配置 (深色主题)
```

## 📥 数据导入

支持 Excel (.xlsx) 或 CSV 文件导入持仓数据，文件需包含以下列：

| 列名 | 别名 | 说明 |
|------|------|------|
| ticker | Ticker, 股票代码 | 股票代码 |
| shares | Shares, 股数, 持有数量 | 持有股数 |
| avg_cost | Cost, 成本, 平均成本 | 平均买入成本 |
| target_growth | Target, 目标增长率 | 目标增长率 (可选) |

## 🛠️ 技术栈

- **Frontend**: Streamlit (Mobile First)
- **Database**: SQLite
- **Data Source**: Yahoo Finance (yfinance)
- **Charts**: Plotly
- **Data Processing**: Pandas, NumPy

## ⚠️ 免责声明

本工具仅供学习和研究使用，所有数据和计算结果仅供参考，不构成任何投资建议。投资有风险，入市需谨慎。

## 📄 License

MIT License

---

*数据来源: Yahoo Finance | 设计哲学: 客观与高效*
