from pathlib import Path

from financial_guardrails import (
    FinancialRequest,
    execute_calculation,
)

from professional_report import (
    generate_markdown,
    generate_pdf,
)


# 1. Configure output paths
BASE_DIR = Path(__file__).resolve().parent

RESULT_DIR = BASE_DIR / "results"

RESULT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# 2. Define validated financial inputs
request = FinancialRequest(
    task="var_es",
    portfolio_value=1_000_000,
    volatility=0.02,
    confidence=0.99,
    holding_period_days=1,
)


# 3. Execute deterministic calculations
result = execute_calculation(request)


# 4. Generate Markdown
markdown_path = (
    RESULT_DIR / "professional_risk_report.md"
)

markdown_path.write_text(
    generate_markdown(result),
    encoding="utf-8",
)


# 5. Generate PDF
pdf_path = (
    RESULT_DIR / "professional_risk_report.pdf"
)

pdf_path.write_bytes(
    generate_pdf(result)
)


# 6. Display output information
print("Financial report generated successfully.")

print(f"Markdown: {markdown_path}")

print(f"PDF: {pdf_path}")

print(f"PDF size: {pdf_path.stat().st_size} bytes")