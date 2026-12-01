import json
import shutil

from datetime import datetime, date

import pandas as pd

from src.data.loader import ROOT, RAW_DATA, load_processed_data
from src.data.validation import validate_cleaned_data

from src.analytics.kpis import calculate_kpis, product_kpis
from src.analytics.divisions import analyze_divisions
from src.analytics.cost_analysis import analyze_cost_structure
from src.analytics.pareto import analyze_concentration
from src.analytics.volatility import analyze_volatility
from src.analytics.geography import analyze_geography
from src.analytics.recommendations import build_recommendations

from src.reporting.figures import create_figures
from src.reporting.content import build_documents
from src.reporting.exporters import write_docx, write_pdf


OUTPUT = ROOT / "reports/submission"
DOCUMENTS = OUTPUT / "documents"
METADATA = OUTPUT / "metadata.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def get_metadata():
    old = read_json(METADATA) if METADATA.exists() else {}

    prompts = {
        "student": "Student full name",
        "internship_id": "Internship ID (optional)",
        "submission_date": "Actual submission date (YYYY-MM-DD, if known)",
        "github": "GitHub repository URL (optional for now)",
        "live_url": "Live website URL (optional for now)",
    }

    defaults = {
        "student": "Not provided",
        "internship_id": "Not provided",
        "submission_date": "To be confirmed",
        "github": "Pending repository publication",
        "live_url": "Pending deployment",
    }

    result = {}

    for key, prompt in prompts.items():
        default = old.get(key, defaults[key])

        value = input(
            f"{prompt} [{default}]: "
        ).strip()

        result[key] = value or default

    if result["submission_date"] != "To be confirmed":
        date.fromisoformat(result["submission_date"])

    for key in ["github", "live_url"]:
        value = result[key]

        if value != defaults[key] and not value.startswith("https://"):
            raise ValueError(f"Use a valid HTTPS URL for {key}.")

    METADATA.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8",
    )

    return result


def browser_status(audit):
    path = ROOT / "reports/testing/browser_qa.json"

    if path.exists():
        report = read_json(path)

        if (
            report.get("status") == "PASS"
            and report.get("audit_id") == audit["audit_id"]
            and report.get("confirmed_checks") == 12
        ):
            return "User-confirmed PASS"

    print("\nManual browser QA has no matching confirmation.")
    print("Enter PASS only if all 12 browser checks were completed successfully.")

    answer = input("Browser QA (PASS or Enter to leave pending): ").strip()

    if answer != "PASS":
        return "Pending manual verification"

    path.write_text(
        json.dumps({
            "project": "Nassau Intelligence",
            "audit_id": audit["audit_id"],
            "status": "PASS",
            "verification_type": "User-confirmed manual browser testing",
            "confirmed_checks": 12,
            "verified_at": datetime.now().astimezone().isoformat(),
        }, indent=2),
        encoding="utf-8",
    )

    return "User-confirmed PASS"


def main():
    DOCUMENTS.mkdir(parents=True, exist_ok=True)

    audit = read_json(ROOT / "reports/testing/final_audit.json")

    if audit["automated_status"] != "PASS":
        raise RuntimeError("Automated audit must pass.")

    regression = next(
        item["details"]
        for item in audit["checks"]
        if item["check"] == "Complete regression suite"
        and item["status"] == "PASS"
    )

    metadata = get_metadata()
    browser = browser_status(audit)

    df = load_processed_data()
    validate_cleaned_data(df)

    kpis = calculate_kpis(df)
    products = product_kpis(df)
    divisions = analyze_divisions(df)

    costs, _ = analyze_cost_structure(
        df,
        margin_threshold=65,
    )

    revenue, profit, concentration = analyze_concentration(df)

    volatility_tables, volatility = analyze_volatility(df)

    _, geography = analyze_geography(df)

    recommendations = build_recommendations(
        df,
        margin_threshold=65,
    )

    figures = create_figures(
        products,
        volatility_tables["monthly_performance"],
        revenue,
        profit,
        OUTPUT / "figures",
    )

    context = {
        "metadata": metadata,
        "kpis": kpis,
        "products": products,
        "divisions": divisions,
        "costs": costs,
        "concentration": concentration,
        "volatility": volatility,
        "yearly": volatility_tables["yearly_performance"],
        "geography": geography,
        "recommendations": recommendations,
        "figures": figures,
        "raw_records": len(pd.read_csv(RAW_DATA)),
        "date_start": df["Order Date"].min().strftime("%d %b %Y"),
        "date_end": df["Order Date"].max().strftime("%d %b %Y"),
        "shipping_anomalies": int(
            (df["Ship Date"] - df["Order Date"]).dt.days.gt(30).sum()
        ),
        "tests_passed": regression["passed_tests"],
        "audit_passed": audit["passed_checks"],
        "audit_total": audit["total_checks"],
        "browser_status": browser,
    }

    paper, executive = build_documents(context)

    existing = list(DOCUMENTS.glob("*.docx")) + list(DOCUMENTS.glob("*.pdf"))

    if existing:
        backup = ROOT / "backups" / (
            "documents-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        )
        backup.mkdir(parents=True, exist_ok=True)

        for path in existing:
            shutil.copy2(path, backup / path.name)

    results = []

    for name, pages in [
        ("Nassau Intelligence - Research Paper", paper),
        ("Nassau Intelligence - Executive Summary", executive),
    ]:
        word_path = DOCUMENTS / f"{name}.docx"
        pdf_path = DOCUMENTS / f"{name}.pdf"

        images = write_docx(pages, word_path)
        pdf_pages = write_pdf(pages, pdf_path)

        for path in [word_path, pdf_path]:
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"Document generation failed: {path}")

            print(f"[PASS] {path.name}")

        results.append({
            "document": name,
            "pdf_pages": pdf_pages,
            "word_embedded_figures": images,
        })

    manifest = {
        "document_status": "Generated; visual review required",
        "publication_status": "Not claimed",
        "browser_qa": browser,
        "automated_tests_passed": regression["passed_tests"],
        "documents": results,
        "figures": [str(path.relative_to(ROOT)) for path in figures.values()],
        "pending_metadata": [
            key for key, value in metadata.items()
            if value.startswith(("Pending", "Not provided", "To be confirmed"))
        ],
    }

    (OUTPUT / "document_manifest.json").write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print(" NASSAU INTELLIGENCE | DOCUMENT GENERATION")
    print("=" * 60)

    for result in results:
        print(result["document"])
        print("PDF pages:", result["pdf_pages"])
        print("Embedded Word figures:", result["word_embedded_figures"])

    print("\nDocuments generated: 4")
    print("Research figures:", len(figures))
    print("Automated tests passed:", regression["passed_tests"])
    print("Browser QA:", browser)
    print("Visual document review: PENDING")
    print("Output:", DOCUMENTS)


if __name__ == "__main__":
    main()