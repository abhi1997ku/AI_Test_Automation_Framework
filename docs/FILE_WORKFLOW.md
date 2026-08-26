# File Workflow

The Requirement to QA Pack tab accepts either pasted text or one uploaded requirement file. When both are present, the uploaded file takes precedence.

## Supported input files

| Extension | Behavior |
| --- | --- |
| `.txt` | Reads UTF-8 text, including files with a UTF-8 BOM |
| `.md` | Reads Markdown as plain requirement text |
| `.pdf` | Extracts text from each PDF page in order |
| `.xlsx`, `.xlsm` | Reads non-empty cells from every worksheet, row by row |

Scanned or image-only PDFs need OCR before upload because the application extracts embedded text rather than performing optical character recognition. Excel content is joined with ` | ` between cells and a newline between rows.

## Supported output files

Choose the output format before selecting **Generate QA Pack**:

- **TXT**: Human-readable sections with JSON-formatted values.
- **XLSX**: Structured worksheets for requirement analysis, acceptance criteria, scenarios, test cases, steps, expected results, API ideas, regression areas, validation, and requirement quality.
- **PDF**: A formatted report with one heading per result section.
- **JSON**: The complete structured result, including validation metadata.

## Operational notes

- Empty or unsupported files are rejected before the LLM request.
- File parsing and report generation happen in memory; uploaded files are not persisted by this application.
- Review generated artifacts before using them as test evidence. The validator flags unsupported claims but does not silently rewrite model output.
- Use synthetic data when demonstrating the application.