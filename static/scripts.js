document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const comparisonResults = document.getElementById('comparisonResults');
    const resultsContainer = document.getElementById('resultsContainer');
    const downloadJsonBtn = document.getElementById('downloadJsonBtn');
    const errorAlert = document.getElementById('errorAlert');

    let currentComparisonId = null;

    uploadForm.addEventListener('submit', async function(event) {
        event.preventDefault();
        
        errorAlert.style.display = 'none';
        loadingSpinner.style.display = 'block';
        comparisonResults.style.display = 'none';
        resultsContainer.innerHTML = '';
        downloadJsonBtn.style.display = 'none';

        const formData = new FormData();
        const masterFile = document.getElementById('masterFile').files[0];
        const targetFiles = document.getElementById('targetFiles').files;

        if (!masterFile) {
            showError('Please select a Master BOM file.');
            return;
        }
        if (targetFiles.length === 0) {
            showError('Please select at least one Target BOM file.');
            return;
        }
        if (targetFiles.length > 5) {
            showError('You can select a maximum of 5 Target BOM files.');
            return;
        }

        formData.append('master_file', masterFile);
        for (let i = 0; i < targetFiles.length; i++) {
            formData.append('target_files', targetFiles[i]);
        }

        try {
            // Step 1: Upload files
            const uploadResponse = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (!uploadResponse.ok) {
                const errorData = await uploadResponse.json();
                throw new Error(errorData.error || 'File upload failed.');
            }

            const uploadData = await uploadResponse.json();
            const masterFilePath = uploadData.master_file_path;
            const targetFilesInfo = uploadData.target_files_info;

            // Step 2: Trigger comparison
            const compareResponse = await fetch('/compare', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    master_file_path: masterFilePath,
                    target_files_info: targetFilesInfo
                })
            });

            if (!compareResponse.ok) {
                const errorData = await compareResponse.json();
                throw new Error(errorData.error || 'BOM comparison failed.');
            }

            const compareData = await compareResponse.json();
            currentComparisonId = compareData.comparison_id;
            renderComparisonResults(compareData.result);
            downloadJsonBtn.style.display = 'block';
            comparisonResults.style.display = 'block';

        } catch (error) {
            console.error('Error:', error);
            showError(error.message || 'An unexpected error occurred during comparison.');
        } finally {
            loadingSpinner.style.display = 'none';
        }
    });

    downloadJsonBtn.addEventListener('click', function() {
        if (currentComparisonId) {
            window.location.href = `/download/${currentComparisonId}`;
        }
    });

    function renderComparisonResults(comparisonData) {
        resultsContainer.innerHTML = ''; // Clear previous results
        const headers = comparisonData.headers;
        const data = comparisonData.data;

        // Create a table for each comparison
        // The backend now returns a single consolidated result, so we render one table
        // with columns for master and each target.

        const tableContainer = document.createElement('div');
        tableContainer.classList.add('comparison-table-container', 'mb-4');

        const table = document.createElement('table');
        table.classList.add('table', 'table-bordered', 'comparison-table');

        const thead = document.createElement('thead');
        const headerRow = document.createElement('tr');

        // Add MPN header
        const mpnTh = document.createElement('th');
        mpnTh.textContent = 'MPN';
        headerRow.appendChild(mpnTh);

        // Add Status header
        const statusTh = document.createElement('th');
        statusTh.textContent = 'Status';
        headerRow.appendChild(statusTh);

        // Add headers for master and each target
        headers.forEach(headerText => {
            const th = document.createElement('th');
            th.setAttribute('colspan', '3'); // For Quantity, Ref Des, Description
            th.textContent = headerText === 'master' ? 'Master BOM' : `Target: ${headerText}`;
            headerRow.appendChild(th);
        });
        thead.appendChild(headerRow);
        table.appendChild(thead);

        // Create sub-headers for Quantity, Ref Des, Description
        const subHeaderRow = document.createElement('tr');
        subHeaderRow.appendChild(document.createElement('th')); // Empty for MPN
        subHeaderRow.appendChild(document.createElement('th')); // Empty for Status

        headers.forEach(() => {
            ['Quantity', 'Ref Des', 'Description'].forEach(subHeader => {
                const th = document.createElement('th');
                th.textContent = subHeader;
                subHeaderRow.appendChild(th);
            });
        });
        thead.appendChild(subHeaderRow);


        const tbody = document.createElement('tbody');
        data.forEach(rowData => {
            const row = document.createElement('tr');
            
            // MPN Cell
            const mpnCell = document.createElement('td');
            mpnCell.textContent = rowData.MPN;
            row.appendChild(mpnCell);

            // Status Cell
            const statusCell = document.createElement('td');
            const statusBadge = document.createElement('span');
            statusBadge.classList.add('badge', `badge-${rowData.status.toLowerCase()}`);
            statusBadge.textContent = rowData.status;
            statusCell.appendChild(statusBadge);
            row.appendChild(statusCell);

            // Data cells for master and targets
            headers.forEach((header, index) => {
                const suffix = header === 'master' ? '_master' : `_target_${index - 1}`; // Adjust suffix for targets
                
                ['Quantity', 'Reference Designator', 'Description'].forEach(colName => {
                    const cell = document.createElement('td');
                    const key = `${colName}${suffix}`;
                    cell.textContent = rowData[key] || '';

                    // Apply highlight if this cell was modified
                    if (rowData.highlights && rowData.highlights[key]) {
                        if (cell.textContent.trim() === '') {
                            cell.classList.add('highlight-blank-modified'); // New class for blank modified cells
                        } else {
                            cell.classList.add('highlight-blank-modified'); // Existing class for non-blank modified cells
                        }
                    }
                    row.appendChild(cell);
                });
            });
            tbody.appendChild(row);
        });
        table.appendChild(tbody);
        tableContainer.appendChild(table);
        resultsContainer.appendChild(tableContainer);
    }

    function showError(message) {
        errorAlert.textContent = message;
        errorAlert.style.display = 'block';
        loadingSpinner.style.display = 'none';
    }
});