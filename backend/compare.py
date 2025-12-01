import pandas as pd

def compare_boms(master_df, target_files_data):
    """
    Compares a master BOM with multiple target BOMs and returns a consolidated comparison.
    
    Args:
        master_df (pd.DataFrame): The master BOM DataFrame.
        target_files_data (list): A list of tuples, where each tuple contains the filename 
                                  and the DataFrame of a target BOM.
    
    Returns:
        dict: A dictionary containing the list of headers and the consolidated data rows.
    """
    # Add a check for master_df at the beginning
    if master_df is None:
        logging.error("compare_boms received a None master_df.")
        return {'error': 'Master BOM data is missing or could not be parsed.'}

    # Also check target_files_data for None DataFrames
    cleaned_target_files_data = []
    for filename, df in target_files_data:
        if df is None:
            logging.warning(f"Skipping target file '{filename}' as its data is None.")
            continue # Skip this target if it's None
        cleaned_target_files_data.append((filename, df))
    
    if not cleaned_target_files_data:
        logging.warning("No valid target BOMs to compare after parsing.")
        return {'error': 'No valid target BOMs could be parsed for comparison.'}

    target_files_data = cleaned_target_files_data # Use the cleaned list

    comparison_columns = ['MPN', 'Quantity', 'Reference Designator', 'Description']
    
    # Standardize master_df
    for col in comparison_columns:
        if col not in master_df.columns:
            master_df[col] = ""
    master_df = master_df[comparison_columns].astype(str)
    master_df = master_df.add_suffix('_master')
    
    merged_df = master_df
    
    # Store original filenames for headers, but use indexed suffixes for columns
    original_headers = ['master']
    target_suffixes = []

    # Standardize and merge target_dfs
    for i, (filename, df) in enumerate(target_files_data):
        suffix = f'_target_{i}'
        original_headers.append(filename)
        target_suffixes.append(suffix)
        
        for col in comparison_columns:
            if col not in df.columns:
                df[col] = ""
        df = df[comparison_columns].astype(str)
        
        print(f"DEBUG: Before suffixing for {filename}, columns: {df.columns.tolist()}")
        df = df.add_suffix(suffix)
        print(f"DEBUG: After suffixing for {filename}, columns: {df.columns.tolist()}")
        
        merged_df = pd.merge(merged_df, df, 
                             left_on='MPN_master', right_on=f'MPN{suffix}', 
                             how='outer')

    merged_df.fillna('', inplace=True)

    # Consolidate MPN columns
    mpn_cols = ['MPN_master'] + [f'MPN{s}' for s in target_suffixes]
    mpn_cols = [col for col in mpn_cols if col in merged_df.columns]
    merged_df['MPN'] = merged_df[mpn_cols].apply(lambda x: next((item for item in x if item), ''), axis=1)
    if mpn_cols:
        merged_df.drop(columns=mpn_cols, inplace=True)

    # Determine status and highlights
    def get_row_analysis(row):
        is_in_master = row.get('Quantity_master', '') != '' or row.get('Reference Designator_master', '') != '' or row.get('Description_master', '') != ''
        
        target_presences = {s: (row.get(f'Quantity{s}', '') != '' or row.get(f'Reference Designator{s}', '') != '' or row.get(f'Description{s}', '') != '') for s in target_suffixes}

        if not is_in_master:
            return 'Added', {}
        
        if not any(target_presences.values()):
            return 'Removed', {}

        highlights = {}
        is_modified = False
        for col in comparison_columns:
            if col == 'MPN':
                continue
            
            master_val = row.get(f'{col}_master', '')
            for s in target_suffixes:
                if target_presences.get(s):
                    target_val = row.get(f'{col}{s}', '')

                    if col == 'Quantity':
                        try:
                            master_num = int(float(master_val)) if master_val else 0
                            target_num = int(float(target_val)) if target_val else 0
                            if master_num != target_num:
                                is_modified = True
                                highlights[f'{col}{s}'] = True
                        except ValueError:
                            # If conversion fails, treat as different if strings are different
                            if master_val != target_val:
                                is_modified = True
                                highlights[f'{col}{s}'] = True
                    else:
                        if master_val != target_val:
                            is_modified = True
                            highlights[f'{col}{s}'] = True

        if is_modified:
            return 'Modified', highlights
        
        return 'Unchanged', {}

    analysis = merged_df.apply(get_row_analysis, axis=1)
    merged_df['status'] = [item[0] for item in analysis]
    merged_df['highlights'] = [item[1] for item in analysis]
    
    # Reorder columns for output
    output_columns = ['MPN', 'status', 'highlights']
    for col in comparison_columns:
        if col != 'MPN':
            output_columns.append(f'{col}_master')
    for s in target_suffixes:
        for col in comparison_columns:
            if col != 'MPN':
                output_columns.append(f'{col}{s}')
    
    # Ensure all output columns exist
    for col in output_columns:
        if col not in merged_df.columns:
            merged_df[col] = ''

    merged_df = merged_df[output_columns]

    # Prepare for JSON output
    output_data = merged_df.to_dict(orient='records')

    return {'headers': original_headers, 'data': output_data}
