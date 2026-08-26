from app.file_io import export_result, extract_requirement
from openpyxl import load_workbook
from io import BytesIO


class UploadedFile:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


def test_extract_requirement_from_text_file():
    uploaded_file = UploadedFile("requirement.txt", b"  Customer can submit.  ")
    assert extract_requirement(uploaded_file) == "Customer can submit."


def test_export_result_as_text():
    content, filename, mime = export_result({"summary": "Ready"}, "TXT")
    assert content == b'SUMMARY\n"Ready"'
    assert filename == "qa_analysis.txt"
    assert mime == "text/plain"


def test_export_result_as_excel():
    content, filename, mime = export_result({"summary": "Ready"}, "XLSX")
    assert content.startswith(b"PK")
    assert filename == "qa_analysis.xlsx"
    assert mime.startswith("application/vnd.openxmlformats")


def test_export_result_as_excel_is_structured():
    content, _, _ = export_result(
        {
            "requirement_analysis": {
                "summary": "Add item",
                "acceptance_criteria": ["Item is added"],
            },
            "scenarios": [
                {
                    "scenario_id": "SC-001",
                    "title": "Add item",
                    "scenario_type": "Positive",
                    "priority": "High",
                    "description": "Add a product",
                }
            ],
            "test_cases": [
                {
                    "test_case_id": "TC-001",
                    "title": "Add item",
                    "preconditions": ["Product page is available"],
                    "steps": ["Click Add to Cart"],
                    "expected_results": ["Item is added"],
                    "priority": "High",
                }
            ],
            "api_test_ideas": [],
            "regression_areas": [],
        },
        "XLSX",
    )

    workbook = load_workbook(BytesIO(content))
    assert "Scenarios" in workbook.sheetnames
    assert "Test Steps" in workbook.sheetnames
    assert workbook["Scenarios"]["A2"].value == "SC-001"
    assert workbook["Test Steps"]["C2"].value == "Click Add to Cart"