from io import BytesIO
from datetime import datetime

from docx import Document
from docx.shared import Pt

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


def generate_docx(
    original_text,
    rewritten_text,
    title="Rewritten Document"
):

    buffer = BytesIO()

    document = Document()

    document.add_heading(
        title,
        level=0
    )

    document.add_paragraph(
        "Generated using the AI Text Analysis "
        "and Writing Assistant."
    )

    document.add_heading(
        "Rewritten Text",
        level=1
    )

    for paragraph in rewritten_text.split("\n"):

        paragraph = paragraph.strip()

        if paragraph:

            p = document.add_paragraph(
                paragraph
            )

            for run in p.runs:
                run.font.size = Pt(11)

    if original_text:

        document.add_heading(
            "Original Text",
            level=1
        )

        for paragraph in original_text.split("\n"):

            paragraph = paragraph.strip()

            if paragraph:
                document.add_paragraph(
                    paragraph
                )

    document.save(buffer)

    buffer.seek(0)

    return buffer.getvalue()


def generate_txt_report(
    text,
    ai_result,
    plagiarism_results,
    matches
):

    lines = []

    lines.append(
        "AI TEXT & PLAGIARISM ANALYSIS REPORT"
    )

    lines.append("=" * 60)

    lines.append(
        f"Generated: "
        f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    lines.append("")

    lines.append("AI ANALYSIS")
    lines.append("-" * 60)

    score = ai_result.get("score")

    if score is None:
        lines.append(
            "AI-like indicator: N/A"
        )
    else:
        lines.append(
            f"AI-like indicator: {score}%"
        )

    lines.append(
        f"Assessment: {ai_result['label']}"
    )

    lines.append(
        f"Confidence: {ai_result['confidence']}"
    )

    lines.append("")

    lines.append("LINGUISTIC FEATURES")
    lines.append("-" * 60)

    for key, value in ai_result.get(
        "features",
        {}
    ).items():

        lines.append(
            f"{key}: {value}"
        )

    lines.append("")

    lines.append("SIMILARITY RESULTS")
    lines.append("-" * 60)

    if plagiarism_results:

        for result in plagiarism_results:

            lines.append(
                f"{result['source']}: "
                f"{result['similarity']}%"
            )

    else:

        lines.append(
            "No reference documents supplied."
        )

    lines.append("")

    lines.append(
        "POTENTIAL MATCHING PASSAGES"
    )

    lines.append("-" * 60)

    for index, match in enumerate(
        matches,
        1
    ):

        lines.append(
            f"\nMatch {index}"
        )

        lines.append(
            f"Source: {match['source']}"
        )

        lines.append(
            f"Similarity: {match['similarity']}%"
        )

        lines.append(
            f"Submitted: "
            f"{match['submitted_passage']}"
        )

        lines.append(
            f"Reference: "
            f"{match['matched_passage']}"
        )

    lines.append("")

    lines.append("DISCLAIMER")
    lines.append("-" * 60)

    lines.append(
        "AI-likelihood scores are statistical indicators "
        "and cannot prove authorship. Similarity scores "
        "also do not by themselves establish plagiarism."
    )

    return "\n".join(lines)


def generate_pdf_report(
    text,
    ai_result,
    plagiarism_results,
    matches,
    rewritten_text=""
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]

    title_style.alignment = TA_CENTER

    heading = styles["Heading2"]
    body = styles["BodyText"]

    story = []

    # Title
    story.append(
        Paragraph(
            "AI Text & Plagiarism Analysis Report",
            title_style
        )
    )

    story.append(
        Spacer(1, 15)
    )

    story.append(
        Paragraph(
            "Generated: "
            + datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            body
        )
    )

    story.append(
        Spacer(1, 20)
    )

    # AI analysis
    story.append(
        Paragraph(
            "1. AI-Likelihood Analysis",
            heading
        )
    )

    score = ai_result.get("score")

    score_text = (
        "N/A"
        if score is None
        else f"{score}%"
    )

    ai_data = [
        ["Metric", "Result"],
        [
            "AI-like indicator",
            score_text
        ],
        [
            "Assessment",
            ai_result["label"]
        ],
        [
            "Confidence",
            ai_result["confidence"]
        ],
    ]

    table = Table(
        ai_data,
        colWidths=[200, 300]
    )

    table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#2563EB")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                6
            ),
        ])
    )

    story.append(table)

    story.append(
        Spacer(1, 10)
    )

    story.append(
        Paragraph(
            ai_result.get(
                "warning",
                ""
            ),
            body
        )
    )

    story.append(
        Spacer(1, 20)
    )

    # Features
    story.append(
        Paragraph(
            "2. Linguistic Features",
            heading
        )
    )

    feature_rows = [
        ["Feature", "Value"]
    ]

    for key, value in ai_result.get(
        "features",
        {}
    ).items():

        feature_rows.append([
            key.replace(
                "_",
                " "
            ).title(),
            str(value)
        ])

    feature_table = Table(
        feature_rows,
        colWidths=[300, 200]
    )

    feature_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#475569")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                6
            ),
        ])
    )

    story.append(feature_table)

    story.append(
        PageBreak()
    )

    # Similarity
    story.append(
        Paragraph(
            "3. Similarity Analysis",
            heading
        )
    )

    story.append(
        Paragraph(
            "Similarity was calculated against the "
            "reference documents supplied to the application. "
            "Similarity alone does not establish plagiarism.",
            body
        )
    )

    story.append(
        Spacer(1, 10)
    )

    similarity_rows = [
        ["Reference", "Similarity"]
    ]

    for result in plagiarism_results:

        similarity_rows.append([
            result["source"],
            f"{result['similarity']}%"
        ])

    if len(similarity_rows) == 1:

        similarity_rows.append([
            "No reference documents",
            "N/A"
        ])

    similarity_table = Table(
        similarity_rows,
        colWidths=[350, 150]
    )

    similarity_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#DC2626")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                6
            ),
        ])
    )

    story.append(
        similarity_table
    )

    story.append(
        Spacer(1, 20)
    )

    # Matches
    story.append(
        Paragraph(
            "4. Potential Matching Passages",
            heading
        )
    )

    if not matches:

        story.append(
            Paragraph(
                "No passages exceeded the selected "
                "similarity threshold.",
                body
            )
        )

    else:

        for index, match in enumerate(
            matches,
            1
        ):

            story.append(
                Paragraph(
                    f"<b>Match {index}</b> — "
                    f"{match['source']} "
                    f"({match['similarity']}%)",
                    body
                )
            )

            story.append(
                Spacer(1, 4)
            )

            story.append(
                Paragraph(
                    "<b>Submitted:</b> "
                    + match["submitted_passage"],
                    body
                )
            )

            story.append(
                Spacer(1, 4)
            )

            story.append(
                Paragraph(
                    "<b>Reference:</b> "
                    + match["matched_passage"],
                    body
                )
            )

            story.append(
                Spacer(1, 12)
            )

    # Rewrite
    if rewritten_text:

        story.append(
            PageBreak()
        )

        story.append(
            Paragraph(
                "5. Rewritten Text",
                heading
            )
        )

        for paragraph in rewritten_text.split(
            "\n"
        ):

            paragraph = paragraph.strip()

            if paragraph:

                story.append(
                    Paragraph(
                        paragraph,
                        body
                    )
                )

                story.append(
                    Spacer(1, 6)
                )

    story.append(
        PageBreak()
    )

    story.append(
        Paragraph(
            "6. Methodological Disclaimer",
            heading
        )
    )

    story.append(
        Paragraph(
            "This application provides automated statistical "
            "and similarity analysis. AI-generated-text "
            "detection is inherently uncertain and can produce "
            "false positives and false negatives. The similarity "
            "analysis compares the submitted text only against "
            "the reference material supplied to the application. "
            "Common phrases, legitimate quotations, technical "
            "terminology, and properly cited material may produce "
            "similarity. Results should therefore be reviewed by "
            "a qualified human before being used for high-impact "
            "academic or organizational decisions.",
            body
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()
