from io import BytesIO

import pytest

from pypdf import PdfReader

from financial_guardrails import (
    FinancialRequest,
    execute_calculation,
)

from professional_report import (
    generate_pdf,
    generate_markdown,
)


# 1. Prepare validated financial results
@pytest.fixture
def risk_result():

    request = FinancialRequest(
        task="var_es",
        portfolio_value=1_000_000,
        volatility=0.02,
        confidence=0.99,
        holding_period_days=1,
    )

    return execute_calculation(request)


# 2. Test PDF file validity
def test_pdf_format(risk_result):

    pdf_bytes = generate_pdf(risk_result)

    assert pdf_bytes.startswith(b"%PDF-")

    reader = PdfReader(
        BytesIO(pdf_bytes)
    )

    assert len(reader.pages) >= 1


# 3. Test financial values in PDF
def test_pdf_financial_values(risk_result):

    reader = PdfReader(
        BytesIO(generate_pdf(risk_result))
    )

    text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    assert "46,526.96" in text

    assert "53,304.28" in text


# 4. Test absence of internal prompts
def test_no_internal_prompt(risk_result):

    reader = PdfReader(
        BytesIO(generate_pdf(risk_result))
    )

    text = "\n".join(
        page.extract_text() or ""
        for page in reader.pages
    ).lower()

    assert "conversation history:" not in text

    assert "treat historical messages" not in text


# 5. Test Markdown values
def test_markdown_values(risk_result):

    markdown = generate_markdown(risk_result)

    assert "46,526.96" in markdown

    assert "53,304.28" in markdown

    assert "## Risk Metrics" in markdown


# 6. Reject failed financial calculations
def test_invalid_report_data():

    with pytest.raises(ValueError):

        generate_pdf({
            "status": "missing_parameters"
        })