# AI 自动化数据分析 Agent

基于多 Agent 架构的自动化数据分析系统，实现数据获取、清洗、分析、报告生成全流程自动化。

## 功能

- **多数据源支持**: 示例数据、CSV、JSON、Excel、API
- **智能数据清洗**: 去重、缺失值填充/删除、IQR 异常值检测、安全比率计算
- **深度分析**: 描述性统计、趋势分析、相关性矩阵、极值分析
- **多格式报告**: 文本报告 + HTML 可视化报告
- **完善日志**: 分级日志记录，便于追踪和调试
- **CLI 参数化**: 通过命令行参数灵活配置流水线

## 快速开始

```bash
pip install -r requirements.txt
python app.py
```

## 使用方式

```bash
# 使用内置示例数据
python app.py

# 从文件加载
python app.py -s data/sales.csv
python app.py -s data/sales.json
python app.py -s data/sales.xlsx

# 从 API 加载
python app.py -s https://api.example.com/data

# 生成 HTML 报告
python app.py --report-format html

# 指定输出路径
python app.py -o output/my_report.html

# 配置清洗参数
python app.py --missing drop --no-outliers

# 计算比率列
python app.py --ratio sales users sales_per_user --ratio cost sales cost_ratio
```

## 项目结构

```
├── app.py                      # CLI 入口
├── config.py                   # 配置 & 日志
├── requirements.txt
├── agents/
│   ├── __init__.py
│   ├── pipeline.py             # 流水线编排
│   ├── data_fetch_agent.py     # 数据获取 Agent
│   ├── data_clean_agent.py     # 数据清洗 Agent
│   ├── analysis_agent.py       # 数据分析 Agent
│   └── report_agent.py         # 报告生成 Agent
└── output/                     # 报告输出目录
```

## 效果

每日自动生成报告，节省约 80% 人工时间。
