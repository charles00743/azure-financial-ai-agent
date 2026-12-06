from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)


# 1. Add a footer to each page
def add_footer(canvas, doc):

    canvas.saveState()

    canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
    canvas.line(50, 45, A4[0] - 50, 45)

    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        50,
        30,
        "Financial Risk AI Agent | Educational Prototype",
    )

    canvas.drawRightString(
        A4[0] - 50,
        30,
        f"Page {doc.page}",
    )

    canvas.restoreState()


# 2. Convert report text into PDF bytes
def generate_pdf(report: str) -> bytes:

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=60,
        title="Financial Risk Report",
        author="Financial Risk AI Agent",
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = colors.HexColor(
        "#17365D"
    )

    styles["Heading2"].textColor = colors.HexColor(
        "#17365D"
    )

    styles["BodyText"].fontSize = 10
    styles["BodyText"].leading = 15

    story = []

    # 3. Convert basic Markdown elements
    for line in report.splitlines():

        line = line.strip()

        if not line:

            story.append(Spacer(1, 8))
            continue

        if line.startswith("# "):

            story.append(
                Paragraph(
                    escape(line[2:]),
                    styles["Title"],
                )
            )

        elif line.startswith("## "):

            story.append(
                Paragraph(
                    escape(line[3:]),
                    styles["Heading2"],
                )
            )

        elif line.startswith("### "):

            story.append(
                Paragraph(
                    escape(line[4:]),
                    styles["Heading3"],
                )
            )

        else:

            story.append(
                Paragraph(
                    escape(line),
                    styles["BodyText"],
                )
            )

        story.append(Spacer(1, 5))

    # 4. Build the PDF
    document.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer,
    )

    # 5. Return the generated PDF bytes
    pdf_bytes = buffer.getvalue()

    buffer.close()

    return pdf_bytes