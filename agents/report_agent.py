def generate_report(res):
    return f'''
📊 自动化数据分析报告

总销售额: {res['total_sales']}
平均销售额: {res['avg_sales']:.2f}
最佳日期: {res['best_day']}

建议:
- 加大高峰日投入
- 优化用户转化
'''
