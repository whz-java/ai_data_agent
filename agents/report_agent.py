import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Template

from config import DEFAULT_OUTPUT_DIR

logger = logging.getLogger("ai_data_agent")

HTML_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>数据分析报告 - {{ generated_at }}</title>
<style>
  body { font-family: 'Segoe UI', Arial, sans-serif; margin: 40px; color: #333; background: #f8f9fa; }
  h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
  h2 { color: #2c3e50; margin-top: 30px; border-bottom: 1px solid #ddd; padding-bottom: 6px; }
  .meta { color: #888; font-size: 14px; margin-bottom: 20px; }
  table { border-collapse: collapse; width: 100%; margin: 10px 0 20px; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
  th { background: #3498db; color: #fff; padding: 10px 12px; text-align: left; }
  td { padding: 8px 12px; border-bottom: 1px solid #eee; }
  tr:hover { background: #f1f8ff; }
  .trend-up { color: #27ae60; }
  .trend-down { color: #e74c3c; }
  .trend-stable { color: #888; }
  .card { background: #fff; border-radius: 8px; padding: 20px; margin: 15px 0; box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
  .card h3 { margin-top: 0; color: #3498db; }
  .rec { background: #fff3cd; border-left: 4px solid #f39c12; padding: 8px 12px; margin: 6px 0; }
</style>
</head>
<body>
<h1>AI 自动化数据分析报告</h1>
<p class="meta">生成时间: {{ generated_at }} | 数据: {{ shape.rows }} 行 × {{ shape.columns }} 列</p>

<h2>1. 数据概览</h2>
<div class="card">
  <p><strong>行数:</strong> {{ shape.rows }}</p>
  <p><strong>列数:</strong> {{ shape.columns }}</p>
  <p><strong>字段:</strong> {{ columns | join(", ") }}</p>
</div>

{% if numeric_summary %}
<h2>2. 数值字段统计</h2>
{% for col, stats in numeric_summary.items() %}
<div class="card">
  <h3>{{ col }}</h3>
  <table>
    <tr><th>指标</th><th>值</th></tr>
    <tr><td>总数</td><td>{{ stats["count"] }}</td></tr>
    <tr><td>均值</td><td>{{ stats["mean"] }}</td></tr>
    <tr><td>标准差</td><td>{{ stats["std"] }}</td></tr>
    <tr><td>最小值</td><td>{{ stats["min"] }}</td></tr>
    <tr><td>25%分位</td><td>{{ stats["25%"] }}</td></tr>
    <tr><td>中位数</td><td>{{ stats["50%"] }}</td></tr>
    <tr><td>75%分位</td><td>{{ stats["75%"] }}</td></tr>
    <tr><td>最大值</td><td>{{ stats["max"] }}</td></tr>
  </table>
</div>
{% endfor %}
{% endif %}

{% if trends %}
<h2>3. 趋势分析</h2>
<table>
  <tr><th>字段</th><th>平均增长率</th><th>方向</th></tr>
  {% for col, t in trends.items() %}
  <tr>
    <td>{{ col }}</td>
    <td>{{ "%.2f%%" | format(t.growth_rate * 100) if t.growth_rate is not none else "N/A" }}</td>
    <td class="trend-{{ t.direction }}">{{ {"up": "↑ 上升", "down": "↓ 下降", "stable": "→ 平稳"}.get(t.direction, t.direction) }}</td>
  </tr>
  {% endfor %}
</table>
{% endif %}

{% if correlation.pairs %}
<h2>4. 相关性分析</h2>
<table>
  <tr><th>字段 A</th><th>字段 B</th><th>相关系数</th></tr>
  {% for p in correlation.pairs %}
  <tr>
    <td>{{ p.col_a }}</td>
    <td>{{ p.col_b }}</td>
    <td>{{ "%.3f" | format(p.coefficient) }}</td>
  </tr>
  {% endfor %}
</table>
{% endif %}

{% if extremes %}
<h2>5. 极值分析</h2>
{% for col, ext in extremes.items() %}
<div class="card">
  <h3>{{ col }}</h3>
  <p><strong>最大值:</strong> {{ ext.max.value }} ({{ ext.max.label }})</p>
  <p><strong>最小值:</strong> {{ ext.min.value }} ({{ ext.min.label }})</p>
</div>
{% endfor %}
{% endif %}

<h2>6. 建议</h2>
<div class="rec">📈 关注高增长指标，加大投入</div>
<div class="rec">📉 对下降趋势及时分析原因并制定对策</div>
<div class="rec">🔗 强相关指标可用来做交叉验证和预测</div>
<div class="rec">📊 建议定期（每周/每月）运行本报告追踪变化</div>
</body>
</html>""")


def generate_report(analysis_result: dict, fmt: str = "text") -> str:
    if fmt == "html":
        return _html_report(analysis_result)
    return _text_report(analysis_result)


def _text_report(result: dict) -> str:
    lines = []
    lines.append("=" * 50)
    lines.append("       AI 自动化数据分析报告")
    lines.append("=" * 50)
    lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    shape = result.get("shape", {})
    lines.append(f"数据规模: {shape.get('rows', '?')} 行 × {shape.get('columns', '?')} 列")
    lines.append(f"数据字段: {', '.join(result.get('columns', []))}")

    num_sum = result.get("numeric_summary", {})
    if num_sum:
        lines.append("\n[数值统计]")
        for col, stats in num_sum.items():
            lines.append(f"  {col}: 均值={stats['mean']}, 中位数={stats['50%']}, "
                         f"标准差={stats['std']}, 范围=[{stats['min']}, {stats['max']}]")

    trends = result.get("trends", {})
    if trends:
        lines.append("\n[趋势分析]")
        direction_map = {"up": "↑ 上升", "down": "↓ 下降", "stable": "→ 平稳"}
        for col, t in trends.items():
            if t["growth_rate"] is not None:
                lines.append(f"  {col}: 增长率={t['growth_rate']*100:.1f}% {direction_map.get(t['direction'], t['direction'])}")

    corr = result.get("correlation", {})
    if corr.get("pairs"):
        lines.append("\n[相关性 Top 3]")
        for p in corr["pairs"][:3]:
            lines.append(f"  {p['col_a']} ↔ {p['col_b']}: r={p['coefficient']:.3f}")

    extremes = result.get("extremes", {})
    if extremes:
        lines.append("\n[极值分析]")
        for col, ext in extremes.items():
            lines.append(f"  {col}: 最高={ext['max']['value']} ({ext['max']['label']}), "
                         f"最低={ext['min']['value']} ({ext['min']['label']})")

    lines.append("\n[建议]")
    lines.append("  - 关注高增长指标，加大投入")
    lines.append("  - 对下降趋势及时分析原因并制定对策")
    lines.append("  - 强相关指标可用来做交叉验证和预测")
    lines.append("  - 定期运行本报告追踪数据变化")

    return "\n".join(lines)


def _html_report(result: dict) -> str:
    return HTML_TEMPLATE.render(
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        shape=result.get("shape", {}),
        columns=result.get("columns", []),
        numeric_summary=result.get("numeric_summary", {}),
        trends=result.get("trends", {}),
        correlation=result.get("correlation", {}),
        extremes=result.get("extremes", {}),
    )


def save_report(report: str, output_path: str | None = None, fmt: str = "text") -> Path:
    DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if output_path is None:
        ext = "html" if fmt == "html" else "txt"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = str(DEFAULT_OUTPUT_DIR / f"report_{timestamp}.{ext}")
    out = Path(output_path)
    out.write_text(report, encoding="utf-8")
    logger.info("Report saved to %s", out)
    return out
