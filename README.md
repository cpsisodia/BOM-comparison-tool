# BOM Comparison Tool

## 1. Purpose
The BOM Comparison Tool is a web-based application designed to compare a Master Bill of Materials (BOM) with one or more revised BOM files. It visually highlights the differences between the Master BOM and each target file, making it easy to identify changes.

## 2. Features
-   **Flexible Input:**
    -   Upload a **Master BOM** in **XLSX** format.
    -   Compare against **1 to 5 target BOM files** in various formats: **CSV, XLSX, DOCX, PDF, TXT**.
-   **Comprehensive Comparison:**
    -   Compares key fields including **MPN (Manufacturer Part Number), Quantity, Reference Designator (Ref Des), and Description**.
    -   Intelligently handles variations in column names (e.g., "Reference designator", "Reference Designators", "Ref Des" are all treated as "Reference Designator").
    -   Ignores decimal differences when comparing 'Quantity' (e.g., 10.0 and 10 are considered the same).
-   **Visual Difference Highlighting:**
    -   Displays a **side-by-side table view** of the Master BOM and each selected target BOM.
    -   Uses **color coding** to visually identify added, removed, and modified items/fields.
    -   Sticky columns for MPN and Status for improved readability during horizontal scrolling.
-   **Downloadable Results:**
    -   Comparison results can be **downloaded in JSON format**, containing all comparison details for later review.
-   **Comparison History:**
    -   Stores uploaded file metadata and comparison results in an **SQLite database**.

## 3. Technology Stack
-   **Backend:** Python (Flask, Pandas, python-docx, pdfplumber, Flask-SQLAlchemy)
-   **Frontend:** HTML, CSS (Bootstrap 5), JavaScript
-   **Database:** SQLite

## 4. Setup Instructions

Follow these steps to get the BOM Comparison Tool up and running on your local machine.

### 4.1. Clone the Repository
First, clone the project repository to your local machine:
```bash
git clone https://github.com/your-username/BOM-comparison-tool.git
cd BOM-comparison-tool
```
*(Note: Replace `https://github.com/your-username/BOM-comparison-tool.git` with the actual repository URL if different.)*

### 4.2. Create and Activate a Virtual Environment
It's recommended to use a virtual environment to manage project dependencies:
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 4.3. Install Dependencies
With your virtual environment activated, install the required Python packages:
```bash
pip install -r requirements.txt
```

### 4.4. Database Initialization
The application uses an SQLite database. The database file (`bom_comparison.db`) will be created automatically in the `database/` directory, and tables will be initialized on the first run of the Flask application.

## 5. Usage

### 5.1. Start the Flask Application
From the project's root directory (with your virtual environment activated), start the Flask development server:
```bash
python backend/app.py
```
You should see output indicating that the Flask server is running, typically on `http://127.0.0.1:5000/`.

### 5.2. Access the Web Interface
Open your web browser and navigate to the address provided by the Flask server (e.g., `http://127.0.0.1:5000/`).

### 5.3. Perform a Comparison
1.  **Upload Master BOM:** Click "Choose File" under "Master BOM (XLSX only)" and select your master BOM file (must be `.xlsx`).
2.  **Upload Target BOMs:** Click "Choose File" under "Target BOMs (1-5 files, any supported format)" and select one to five target BOM files (can be `.csv`, `.xlsx`, `.docx`, `.pdf`, or `.txt`).
3.  **Compare:** Click the "Compare BOMs" button.
4.  **View Results:** The comparison results will be displayed in a side-by-side table, with differences highlighted.
5.  **Download JSON:** Click the "Download Comparison JSON" button to save the detailed comparison report.

## 6. Logging
The application logs its activities and potential errors to `app.log` file located in the project's root directory. This file is useful for debugging and monitoring.

## 7. Project Structure
-   `backend/`: Contains the Flask application logic, including API endpoints, parsing functions, comparison logic, and database models.
-   `database/`: Stores the SQLite database file (`bom_comparison.db`).
-   `frontend/`: (Currently empty, but could be used for more complex frontend frameworks)
-   `static/`: Contains static assets like CSS (`styles.css`) and JavaScript (`scripts.js`).
-   `templates/`: Contains HTML templates (`index.html`).
-   `uploads/`: Temporary directory for uploaded BOM files.
-   `requirements.txt`: Lists all Python dependencies.
-   `app.log`: Application log file.
-   `README.md`: This file.

## 8. Future Enhancements
-   Support for more advanced PDF table extraction (e.g., multiple tables per page, tables spanning multiple pages).
-   User authentication and management.
-   More sophisticated difference visualization options.
-   Ability to configure comparison fields via the UI.
-   Improved error handling and user feedback on the frontend.
-   

![BOM Comparison Tool Demo](https://github.com/cpsisodia/BOM-comparison-tool/blob/main/brave_2025-12-01_19-08-15.gif)

