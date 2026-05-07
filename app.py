import argparse
import sys

from agents.pipeline import run_pipeline, PipelineError


def main():
    parser = argparse.ArgumentParser(
        description="AI 自动化数据分析 Agent — 多 Agent 数据流水线",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python app.py                              # 使用示例数据
  python app.py -s data/sales.csv            # 从 CSV 加载
  python app.py -s data/sales.json           # 从 JSON 加载
  python app.py -s https://api.example.com/data  # 从 API 加载
  python app.py --report-format html         # 生成 HTML 报告
  python app.py -o output/my_report.html     # 指定输出路径
  python app.py --missing drop --no-outliers # 参数配置
        """,
    )
    parser.add_argument(
        "-s", "--source", default="sample",
        help="数据源: sample / path/to/file.csv / path/to/file.json / https://...",
    )
    parser.add_argument(
        "--missing", choices=["fill", "drop"], default="fill",
        help="缺失值处理策略 (默认: fill)",
    )
    parser.add_argument(
        "--outlier", choices=["iqr", "none"], default="iqr",
        help="异常值检测方法 (默认: iqr)",
    )
    parser.add_argument(
        "--no-outliers", action="store_true",
        help="禁用异常值检测 (等同于 --outlier none)",
    )
    parser.add_argument(
        "--ratio", nargs=3, action="append", metavar=("NUM", "DEN", "NEW_COL"),
        help="计算比率列: 分子列 分母列 新列名 (可多次指定)",
    )
    parser.add_argument(
        "--report-format", choices=["text", "html"], default="text",
        help="报告格式 (默认: text)",
    )
    parser.add_argument(
        "-o", "--output", default=None,
        help="报告输出路径",
    )
    parser.add_argument(
        "--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], default="INFO",
        help="日志级别 (默认: INFO)",
    )

    args = parser.parse_args()

    outlier_method = "none" if args.no_outliers else args.outlier
    ratio_pairs = None
    if args.ratio:
        ratio_pairs = [(r[0], r[1], r[2]) for r in args.ratio]

    try:
        result = run_pipeline(
            source=args.source,
            missing_strategy=args.missing,
            outlier_method=outlier_method,
            ratio_pairs=ratio_pairs,
            report_format=args.report_format,
            output_path=args.output,
            log_level=args.log_level,
        )
        print(f"\n报告已生成: {result['report_path']}")
    except PipelineError as e:
        print(f"流水线执行失败: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n用户中断", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    main()
