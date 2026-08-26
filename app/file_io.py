from __future__ import annotations

import io
import json
from copy import copy
from xml.sax.saxutils import escape
from pathlib import Path
from typing import Any


def _append_rows(worksheet, headers: list[str], rows: list[list[Any]]) -> None:
    worksheet.append(headers)
    for row in rows:
        worksheet.append(row)


def _format_worksheet(worksheet) -> None:
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.row_dimensions[1].height = 24
    for cell in worksheet[1]:
        header_font = copy(cell.font)
        header_font.bold = True
        cell.font = header_font
    for column_cells in worksheet.columns:
        width = min(
            60,
            max(
                len(str(cell.value or ""))
                for cell in column_cells
            ) + 2,
        )
        worksheet.column_dimensions[column_cells[0].column_letter].width = width


def _export_structured_workbook(result: dict[str, Any]) -> bytes:
    from openpyxl import Workbook

    workbook = Workbook()
    default_sheet = workbook.active
    workbook.remove(default_sheet)

    analysis = result.get("requirement_analysis", {})
    worksheet = workbook.create_sheet("Requirement Analysis")
    _append_rows(
        worksheet,
        ["Field", "Content"],
        [["Summary", analysis.get("summary", "")]],
    )
    for field in ["assumptions", "gaps", "risks"]:
        for item in analysis.get(field, []):
            worksheet.append([field.replace("_", " ").title(), item])
    _format_worksheet(worksheet)

    worksheet = workbook.create_sheet("Acceptance Criteria")
    _append_rows(
        worksheet,
        ["Criterion ID", "Acceptance Criterion"],
        [
            [f"AC-{index:03d}", item]
            for index, item in enumerate(
                analysis.get("acceptance_criteria", []),
                start=1,
            )
        ],
    )
    _format_worksheet(worksheet)

    worksheet = workbook.create_sheet("Scenarios")
    _append_rows(
        worksheet,
        ["Scenario ID", "Title", "Type", "Priority", "Description"],
        [
            [
                item.get("scenario_id", ""),
                item.get("title", ""),
                item.get("scenario_type", ""),
                item.get("priority", ""),
                item.get("description", ""),
            ]
            for item in result.get("scenarios", [])
        ],
    )
    _format_worksheet(worksheet)

    worksheet = workbook.create_sheet("Test Cases")
    _append_rows(
        worksheet,
        [
            "Test Case ID",
            "Title",
            "Preconditions",
            "Priority",
        ],
        [
            [
                item.get("test_case_id", ""),
                item.get("title", ""),
                "\n".join(item.get("preconditions", [])),
                item.get("priority", ""),
            ]
            for item in result.get("test_cases", [])
        ],
    )
    _format_worksheet(worksheet)

    worksheet = workbook.create_sheet("Test Steps")
    _append_rows(
        worksheet,
        ["Test Case ID", "Step Number", "Step"],
        [
            [item.get("test_case_id", ""), step_number, step]
            for item in result.get("test_cases", [])
            for step_number, step in enumerate(item.get("steps", []), start=1)
        ],
    )
    _format_worksheet(worksheet)

    worksheet = workbook.create_sheet("Expected Results")
    _append_rows(
        worksheet,
        ["Test Case ID", "Result Number", "Expected Result"],
        [
            [item.get("test_case_id", ""), result_number, expected]
            for item in result.get("test_cases", [])
            for result_number, expected in enumerate(
                item.get("expected_results", []),
                start=1,
            )
        ],
    )
    _format_worksheet(worksheet)

    for sheet_name, header, values in [
        ("API Test Ideas", "API Test Idea", result.get("api_test_ideas", [])),
        ("Regression Areas", "Regression Area", result.get("regression_areas", [])),
    ]:
        worksheet = workbook.create_sheet(sheet_name)
        _append_rows(
            worksheet,
            ["Item ID", header],
            [[f"{sheet_name[:3].upper()}-{index:03d}", value] for index, value in enumerate(values, start=1)],
        )
        _format_worksheet(worksheet)

    validation = result.get("_validation", {})
    worksheet = workbook.create_sheet("Validation")
    _append_rows(
        worksheet,
        ["Metric", "Value"],
        [[key.replace("_", " ").title(), value] for key, value in validation.items() if key != "issues"],
    )
    for issue in validation.get("issues", []):
        worksheet.append(["Issue", json.dumps(issue, ensure_ascii=True)])
    _format_worksheet(worksheet)

    quality = result.get("_requirement_quality", {})
    worksheet = workbook.create_sheet("Requirement Quality")
    _append_rows(
        worksheet,
        ["Metric", "Value"],
        [["Score", quality.get("score", "")]]
        + [["Missing Information", item] for item in quality.get("missing_information", [])],
    )
    _format_worksheet(worksheet)

    output = io.BytesIO()
    workbook.save(output)
    return output.getvalue()


def extract_requirement(uploaded_file) -> str:
    """Extract requirement text from a Streamlit uploaded file."""
    suffix = Path(uploaded_file.name).suffix.lower()
    content = uploaded_file.getvalue()

    if suffix in {".txt", ".md"}:
        return content.decode("utf-8-sig").strip()

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF support requires the pypdf package.") from exc

        reader = PdfReader(io.BytesIO(content))
        return "\n\n".join(
            page.extract_text() or ""
            for page in reader.pages
        ).strip()

    if suffix in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError(
                "Excel support requires the openpyxl package."
            ) from exc

        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        values = []
        for worksheet in workbook.worksheets:
            for row in worksheet.iter_rows(values_only=True):
                cells = [str(cell).strip() for cell in row if cell is not None]
                if cells:
                    values.append(" | ".join(cells))
        return "\n".join(values).strip()

    raise ValueError(
        "Unsupported requirement file. Use PDF, TXT, MD, XLSX, or XLSM."
    )


def export_result(result: dict[str, Any], output_format: str) -> tuple[bytes, str, str]:
    """Return downloadable content, filename, and MIME type."""
    normalized_format = output_format.lower()

    if normalized_format == "txt":
        sections = []
        for key, value in result.items():
            sections.append(f"{key.upper()}\n{json.dumps(value, indent=2)}")
        return "\n\n".join(sections).encode("utf-8"), "qa_analysis.txt", "text/plain"

    if normalized_format == "json":
        return (
            json.dumps(result, indent=2).encode("utf-8"),
            "qa_analysis.json",
            "application/json",
        )

    if normalized_format == "xlsx":
        try:
            from openpyxl import Workbook
        except ImportError as exc:
            raise RuntimeError("Excel export requires the openpyxl package.") from exc

        return _export_structured_workbook(result), "qa_analysis.xlsx", (
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    if normalized_format == "pdf":
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch
            from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
        except ImportError as exc:
            raise RuntimeError("PDF export requires the reportlab package.") from exc

        output = io.BytesIO()
        document = SimpleDocTemplate(
            output,
            pagesize=letter,
            rightMargin=0.6 * inch,
            leftMargin=0.6 * inch,
            topMargin=0.6 * inch,
            bottomMargin=0.6 * inch,
        )
        styles = getSampleStyleSheet()
        story = []
        for key, value in result.items():
            story.append(Paragraph(key.replace("_", " ").title(), styles["Heading2"]))
            pdf_text = escape(json.dumps(value, indent=2)).replace("\n", "<br/>")
            story.append(Paragraph(pdf_text, styles["BodyText"]))
            story.append(Spacer(1, 0.15 * inch))
        document.build(story)
        return output.getvalue(), "qa_analysis.pdf", "application/pdf"

    raise ValueError("Unsupported output format. Use TXT, XLSX, PDF, or JSON.")