import logging
import traceback
from pathlib import Path
from typing import Any

from config import setup_logging
from agents.data_fetch_agent import fetch_data
from agents.data_clean_agent import clean_data
from agents.analysis_agent import analyze_data
from agents.report_agent import generate_report, save_report

logger = logging.getLogger("ai_data_agent")


class PipelineError(Exception):
    """Raised when a pipeline step fails."""


def run_pipeline(
    source: str = "sample",
    missing_strategy: str = "fill",
    outlier_method: str = "iqr",
    ratio_pairs: list[tuple[str, str, str]] | None = None,
    report_format: str = "text",
    output_path: str | None = None,
    log_level: str = "INFO",
) -> dict[str, Any]:
    """Run the full data analysis pipeline.

    Returns a dict with keys: raw, clean, analysis, report, report_path.
    """
    setup_logging(log_level)
    logger.info("=" * 50)
    logger.info("Pipeline started: source=%s, format=%s", source, report_format)

    result: dict[str, Any] = {}

    # Step 1: Fetch
    try:
        logger.info("[Step 1/4] Fetching data...")
        raw = fetch_data(source)
        logger.info("Fetched: %d rows × %d columns", raw.shape[0], raw.shape[1])
        result["raw"] = raw
    except Exception as e:
        logger.error("Fetch failed: %s", e)
        raise PipelineError(f"Data fetch failed: {e}") from e

    # Step 2: Clean
    try:
        logger.info("[Step 2/4] Cleaning data...")
        clean = clean_data(
            raw,
            missing_strategy=missing_strategy,
            outlier_method=outlier_method,
            ratio_pairs=ratio_pairs,
        )
        logger.info("Cleaned: %d rows × %d columns", clean.shape[0], clean.shape[1])
        result["clean"] = clean
    except Exception as e:
        logger.error("Clean failed: %s\n%s", e, traceback.format_exc())
        raise PipelineError(f"Data cleaning failed: {e}") from e

    # Step 3: Analyze
    try:
        logger.info("[Step 3/4] Analyzing data...")
        analysis = analyze_data(clean)
        result["analysis"] = analysis
        logger.info("Analysis complete: %d metrics computed", len(analysis.get("numeric_summary", {})))
    except Exception as e:
        logger.error("Analysis failed: %s\n%s", e, traceback.format_exc())
        raise PipelineError(f"Analysis failed: {e}") from e

    # Step 4: Report
    try:
        logger.info("[Step 4/4] Generating report...")
        report = generate_report(analysis, fmt=report_format)
        report_path = save_report(report, output_path, fmt=report_format)
        result["report"] = report
        result["report_path"] = report_path
        logger.info("Report saved: %s", report_path)
    except Exception as e:
        logger.error("Report generation failed: %s\n%s", e, traceback.format_exc())
        raise PipelineError(f"Report generation failed: {e}") from e

    logger.info("Pipeline completed successfully")
    return result
