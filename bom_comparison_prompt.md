## 1. Purpose
The BOM Comparison Tool will compare a Master Bill of Materials (BOM) with one or more revised BOM files and visually show the differences.

## 2. Input Requirements
- The user must upload a **Master BOM** in **XLSX** format (source file).
- The user can select **1 to 5 target files** to compare against the Master BOM.
- Target files may be in any of the following formats:
  - CSV  
  - XLSX  
  - DOCX  
  - PDF  
  - TXT  
- The tool must be able to parse and process all supported formats.

## 3. Comparison Process
When the user clicks the **Compare** button:
- The software reads the source and target files.
- It compares fields including (but not limited to):
  - MPN  
  - Quantity  
  - Reference Designator (Ref Des)  
  - Description  
- The tool detects and lists all differences between the Master BOM and each target file.

## 4. User Interface Requirements
- Display a **side-by-side table view** of the Master BOM and each selected target BOM.
- Highlight differences using **color coding** for easy visual identification.
- Each comparison should be clearly separated, structured, and readable.

## 5. Output Requirements
- The user must be able to **save the comparison result**.
- Saved output is **downloadable in JSON format**.
- The JSON file will contain all comparison details and must be readable later by the user.



## 6. Technology Stack Requirements
- **Programming Language:** Python (for backend logic and file parsing)
- **Front-end Framework / Styling:** Bootstrap CSS
- **Database:** SQLite

## 7. Python Processing Requirements
- Python must handle parsing of all BOM formats (CSV, XLSX, DOCX, PDF, TXT).
- Implement comparison logic using Python data structures.
- Use libraries such as:
  - `pandas` for CSV/XLSX processing
  - `python-docx` for DOCX
  - `PyPDF2` or `pdfplumber` for PDF
  - Standard file read for TXT
- Perform field-level comparison for: MPN, Quantity, Ref Des, Description.

## 8. SQLite Database Requirements
- Store uploaded file metadata and comparison history in SQLite.
- Basic schema example:
  ```sql
  CREATE TABLE comparisons (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      master_file TEXT,
      target_file TEXT,
      comparison_json TEXT,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  );
  ```

## 9. Bootstrap CSS Requirements
- Use Bootstrap tables for side-by-side comparison view.
- Use Bootstrap alerts or contextual classes for difference highlighting (e.g., `table-warning`, `text-danger`).
- Ensure UI is fully responsive.


-- in run time ---

 @bom_comparison_prompt.md contains my actual requirement. When I upload a BOM and click on             │
│   Compare, I get the error: Unexpected token 'N'… "MPN": NaN… is not valid JSON. This should not         │
│   happen — it must be handled automatically


@bom_comparison_prompt.md contains my actual requirement.
All uploaded BOM files should be displayed side-by-side, but currently only one BOM is showing. All BOMs must be displayed.

@bom_comparison_prompt.md contains my actual requirement.
contains my actual requirement. The compare function works, but the display order is wrong. First it shows only the master file with 1 file , then it shows the master with file 2. 
Instead, it should show the master, file 1, and file 2 together — all data in a single table

@bom_comparison_prompt.md contains my actual requirement:
Store the error logs in a text file.


@bom_comparison_prompt.md contains my actual requirement: make sticky columns from status column



@bom_comparison_prompt.md contains my actual requirement: Parsing DOC files containing table-formatted data is not working. Add logging for debugging and then fix the issue.

 @read all text from pdf and then parse text if table not found.


@add pdg data in log file for debugge

@pdf_parse_bom_table.md use file for pdf parse logic

@Make the Status column sticky.  

@check log and fix error 

@check log and fix error 
