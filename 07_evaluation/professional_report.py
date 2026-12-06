from io import BytesIO
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


# 1. Configure report colors
NAVY = colors.HexColor("#183153")

LIGHT_BLUE = colors.HexColor("#EDF3F9")

GRAY = colors.HexColor("#64748B")


# 2. Validate supported report data
def validate_report_data(result):

    if result.get("status") != "success":

        raise ValueError(
            "A successful calculation is required."
        )

    if result.get("task") not in [
        "var", "es", "var_es"
    ]:

        raise ValueError(
            "This template supports portfolio risk only."
        )


# 3. Prepare report sections
def build_report_data(result):

    validate_report_data(result)

    parameters = result["parameters"]

    metrics = result["metrics"]

    return {
        "title": "Financial Risk Report",
        "generated_at": datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M UTC"),

        "portfolio": [
            [
                "Portfolio Value",
                f"EUR {parameters['portfolio_value']:,.2f}",
            ],
            [
                "Daily Volatility",
                f"{parameters['volatility']:.2%}",
            ],
            [
                "Confidence Level",
                f"{parameters['confidence']:.2%}",
            ],
            [
                "Holding Period",
                "One day",
            ],
        ],

        "metrics": [
            [name, f"EUR {value:,.2f}"]
            for name, value in metrics.items()
        ],

        "methodology": [
            "The parametric risk model assumes "
            "normally distributed portfolio returns "
            "with zero mean.",
            "VaR is calculated as V x sigma x z.",
            "Expected Shortfall is calculated as "
            "V x sigma x phi(z) / (1 - alpha).",
            "V denotes portfolio value, sigma denotes "
            "daily volatility, alpha denotes the "
            "confidence level, and z is the "
            "corresponding standard normal quantile.",
        ],

        "limitations": [
            "Normality may underestimate tail risk.",
            "Volatility is assumed to remain constant.",
            "Liquidity risk and nonlinear exposures "
            "are not explicitly modeled.",
            "These one-day parametric estimates do "
            "not constitute Basel regulatory "
            "capital calculations.",
        ],
    }


# 4. Generate a Markdown report
def generate_markdown(result):

    data = build_report_data(result)

    lines = [
        f"# {data['title']}",
        "",
        f"Generated: {data['generated_at']}",
        "",
        "## Portfolio Overview",
        "",
        "| Parameter | Value |",
        "|---|---|",
    ]

    for name, value in data["portfolio"]:

        lines.append(
            f"| {name} | {value} |"
        )

    lines.extend([
        "",
        "## Risk Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ])

    for name, value in data["metrics"]:

        lines.append(
            f"| {name} | {value} |"
        )

    lines.extend([
        "",
        "## Methodology",
        "",
    ])

    lines.extend(
        f"- {item}"
        for item in data["methodology"]
    )

    lines.extend([
        "",
        "## Limitations",
        "",
    ])

    lines.extend(
        f"- {item}"
        for item in data["limitations"]
    )

    lines.extend([
        "",
        "Educational prototype. Independent "
        "financial verification is required.",
    ])

    return "\n".join(lines)


# 5. Create formatted PDF tables
def make_table(headers, rows, width):

    table = Table(
        [headers] + rows,
        colWidths=[
            width * 0.50,
            width * 0.50,
        ],
        repeatRows=1,
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),

        ("FONTSIZE", (0, 0), (-1, -1), 10),

        ("TOPPADDING", (0, 0), (-1, -1), 9),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [LIGHT_BLUE, colors.white],
        ),

        (
            "LINEBELOW",
            (0, -1),
            (-1, -1),
            0.5,
            colors.lightgrey,
        ),

        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
    ]))

    return table


# 6. Add a consistent page footer
def draw_footer(canvas, document):

    canvas.saveState()

    canvas.setStrokeColor(colors.lightgrey)

    canvas.line(
        42,
        42,
        A4[0] - 42,
        42,
    )

    canvas.setFont("Helvetica", 8)

    canvas.setFillColor(GRAY)

    canvas.drawString(
        42,
        28,
        "Financial Risk AI Agent | Educational Prototype",
    )

    canvas.drawRightString(
        A4[0] - 42,
        28,
        f"Page {document.page}",
    )

    canvas.restoreState()


# 7. Generate the professional PDF
def generate_pdf(result):

    data = build_report_data(result)

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=38,
        bottomMargin=60,
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = NAVY

    styles["Heading2"].textColor = NAVY

    styles["BodyText"].fontSize = 10

    styles["BodyText"].leading = 14

    story = [
        Paragraph(
            data["title"],
            styles["Title"],
        ),

        Paragraph(
            f"Generated: {data['generated_at']}",
            styles["Normal"],
        ),

        Spacer(1, 14),

        Paragraph(
            "Portfolio Overview",
            styles["Heading2"],
        ),

        make_table(
            ["Parameter", "Value"],
            data["portfolio"],
            document.width,
        ),

        Spacer(1, 12),

        Paragraph(
            "Risk Metrics",
            styles["Heading2"],
        ),

        make_table(
            ["Metric", "Value"],
            data["metrics"],
            document.width,
        ),

        Spacer(1, 12),

        Paragraph(
            "Methodology",
            styles["Heading2"],
        ),
    ]

    for item in data["methodology"]:

        story.append(
            Paragraph(item, styles["BodyText"])
        )

    story.append(
        Paragraph(
            "Limitations",
            styles["Heading2"],
        )
    )

    for item in data["limitations"]:

        story.append(
            Paragraph(item, styles["BodyText"])
        )

    document.build(
        story,
        onFirstPage=draw_footer,
        onLaterPages=draw_footer,
    )

    return buffer.getvalue()