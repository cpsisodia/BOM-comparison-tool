import os
import pandas as pd
from docx import Document
import pdfplumber
from collections import defaultdict
import logging

# Configure logging to a file
log_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app.log')
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename=log_file_path,
    filemode='a' # Append to the log file if it exists
)

def standardize_and_clean_df(df):
    """
    Standardizes the DataFrame by renaming the identity column, removing empty rows,
    and de-duplicating column names.
    """
    if df is None:
        return None

    logging.info("Columns before de-duplication: %s", df.columns.tolist())

    # De-duplicate column names
    new_cols = []
    seen_counts = defaultdict(int)
    for col in df.columns:
        original_col = col
        while col in new_cols:
            seen_counts[original_col] += 1
            col = f"{original_col}.{seen_counts[original_col]}"
        new_cols.append(col)
    df.columns = new_cols

    logging.info("Columns after de-duplication: %s", df.columns.tolist())

    # Rename 'Identified MPN' to 'MPN' if it exists
    # CASE 1: Both columns exist → keep old, replace with identified
    if 'MPN' in df.columns and 'Identified MPN' in df.columns:
        df.rename(columns={'MPN': 'MPN_old'}, inplace=True)
        df.rename(columns={'Identified MPN': 'MPN'}, inplace=True)
        logging.info("Both columns found → Renamed MPN → MPN_old & Identified MPN → MPN")
# CASE 2: Only Identified MPN exists → rename it to MPN
    elif 'Identified MPN' in df.columns:
        df.rename(columns={'Identified MPN': 'MPN'}, inplace=True)
        logging.info("Only Identified MPN found → Renamed to MPN")

    # Standardize 'Reference Designator' column
    ref_des_variations = ['Reference designator', 'Reference Designators', 'Ref Des', 'ReferenceDesignator']
    found_ref_des_col = None
    for col in df.columns:
        if col.lower() in [v.lower() for v in ref_des_variations]:
            if found_ref_des_col is None:
                found_ref_des_col = col
            else:
                # If multiple variations are found, consolidate them into the first one found
                df.rename(columns={col: found_ref_des_col}, inplace=True)
                logging.info(f"Consolidated '{col}' into '{found_ref_des_col}' for Reference Designator.")
    
    if found_ref_des_col and found_ref_des_col != 'Reference Designator':
        df.rename(columns={found_ref_des_col: 'Reference Designator'}, inplace=True)
        logging.info(f"Renamed '{found_ref_des_col}' to 'Reference Designator'.")
    elif not found_ref_des_col and 'Reference Designator' not in df.columns:
        logging.info("No 'Reference Designator' column or its variations found.")

    # Drop rows where all cells are null or empty strings
    df.dropna(how='all', inplace=True)
    df = df.loc[~(df.astype(str).eq('')).all(axis=1)]

    return df

def parse_bom(file_path):
    _, extension = os.path.splitext(file_path)
    extension = extension.lower()

    df = None
    if extension == '.xlsx':
        df = parse_xlsx(file_path)
    elif extension == '.csv':
        df = parse_csv(file_path)
    elif extension == '.docx':
        df = parse_docx(file_path)
    elif extension == '.pdf':
        df = parse_pdf(file_path)
    elif extension == '.txt':
        df = parse_txt(file_path)
    
    return standardize_and_clean_df(df)

def parse_xlsx(file_path):
    try:
        logging.info(f"Parsing XLSX file: {file_path}")
        df = pd.read_excel(file_path)
        logging.info(f"Successfully parsed XLSX file: {file_path} into DataFrame with {len(df)} rows.")
        return df
    except Exception as e:
        logging.error(f"Error parsing XLSX file {file_path}: {e}", exc_info=True)
        return None

def parse_csv(file_path):
    try:
        logging.info(f"Parsing CSV file: {file_path}")
        df = pd.read_csv(file_path)
        logging.info(f"Successfully parsed CSV file: {file_path} into DataFrame with {len(df)} rows.")
        return df
    except Exception as e:
        logging.error(f"Error parsing CSV file {file_path}: {e}", exc_info=True)
        return None

def parse_docx(file_path):
    logging.info(f"Attempting to parse DOCX file: {file_path}")
    _, extension = os.path.splitext(file_path)
    if extension.lower() != '.docx':
        logging.error(f"Invalid file extension for DOCX parser: {file_path}. Expected .docx")
        return None

    try:
        document = Document(file_path)
        logging.info(f"Successfully opened DOCX document: {file_path}")

        if not document.tables:
            logging.warning(f"No tables found in DOCX file: {file_path}")
            return None

        table = document.tables[0]
        logging.info(f"Found {len(document.tables)} tables. Processing the first table.")

        data = []
        # Extract keys (headers) from the first row
        raw_keys = [cell.text.strip() for cell in table.rows[0].cells]
        logging.info(f"Extracted raw headers: {raw_keys}")

        # Handle potential empty or duplicate keys from the DOCX table itself
        keys = []
        seen_keys = defaultdict(int)
        for key in raw_keys:
            if not key: # Handle empty header cells
                key = f"Unnamed_Column_{len(keys)}"
            original_key = key
            while key in keys:
                seen_keys[original_key] += 1
                key = f"{original_key}_{seen_keys[original_key]}"
            keys.append(key)
        
        if not keys or all(not k for k in keys):
            logging.warning(f"No valid headers found in the first row of table in {file_path}")
            return None
        logging.info(f"Deduplicated and cleaned headers: {keys}")


        for i, row in enumerate(table.rows):
            if i == 0: # Skip header row
                continue
            
            row_data = {}
            # Ensure we don't go out of bounds if a row has fewer cells than headers
            for j, cell in enumerate(row.cells):
                if j < len(keys):
                    row_data[keys[j]] = cell.text.strip()
                else:
                    logging.warning(f"Row {i} has more cells than headers in {file_path}. Ignoring extra cells.")
            data.append(row_data)
        
        if not data:
            logging.warning(f"No data rows found in table in {file_path} after skipping header.")
            return None

        df = pd.DataFrame(data)
        logging.info(f"Successfully parsed DOCX table into DataFrame with {len(df)} rows.")
        return df
    except Exception as e:
        logging.error(f"Error parsing DOCX file {file_path}: {e}", exc_info=True)
        return None

def parse_pdf(file_path):
    try:
        logging.info(f"Parsing PDF file: {file_path}")
        with pdfplumber.open(file_path) as pdf:
            page = pdf.pages[0]
            table = page.extract_table()
            if not table:
                logging.warning(f"No table found on the first page of PDF file: {file_path}")
                return None
            df = pd.DataFrame(table[1:], columns=table[0])
            logging.info(f"Successfully parsed PDF file: {file_path} into DataFrame with {len(df)} rows.")
            return df
    except Exception as e:
        logging.error(f"Error parsing PDF file {file_path}: {e}", exc_info=True)
        return None

def parse_txt(file_path):
    try:
        logging.info(f"Parsing TXT file: {file_path}")
        with open(file_path, 'r') as f:
            lines = f.readlines()
            # Assuming tab-separated values, modify as needed
            data = [line.strip().split('\t') for line in lines]
            if not data:
                logging.warning(f"No data found in TXT file: {file_path}")
                return None
            columns = data[0]
            df = pd.DataFrame(data[1:], columns=columns)
            logging.info(f"Successfully parsed TXT file: {file_path} into DataFrame with {len(df)} rows.")
            return df
    except Exception as e:
        logging.error(f"Error parsing TXT file {file_path}: {e}", exc_info=True)



