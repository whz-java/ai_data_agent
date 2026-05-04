from agents.data_fetch_agent import fetch_data
from agents.data_clean_agent import clean_data
from agents.analysis_agent import analyze_data
from agents.report_agent import generate_report

def run_pipeline():
    print("[1] Fetching data...")
    raw = fetch_data()

    print("[2] Cleaning data...")
    clean = clean_data(raw)

    print("[3] Analyzing data...")
    result = analyze_data(clean)

    print("[4] Generating report...")
    report = generate_report(result)

    print("\n===== REPORT =====")
    print(report)
