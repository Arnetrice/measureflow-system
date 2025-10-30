/**
 * Final Measure JavaScript
 * Handles functionality for the final measure interface
 */

let currentMeasureSheet = null;

function handleSearchKeyPress(event) {
    if (event.key === 'Enter') {
        searchMeasure();
    }
}

async function searchMeasure() {
    const measureId = document.getElementById('measure-id').value.trim();
    const searchMessage = document.getElementById('searchMessage');
    
    if (!measureId) {
        searchMessage.innerHTML = `
            <div class="error-message">
                ⚠️ Please enter a Measure ID to search
            </div>
        `;
        return;
    }
    
    // Show loading message
    searchMessage.innerHTML = `
        <div class="loading-message">
            🔄 Loading job details for Measure ID: <strong>${measureId}</strong>
        </div>
    `;
    
    try {
        // Fetch measure sheet data from API
        const response = await fetch(`/api/measure-sheet/${measureId}`);
        const result = await response.json();
        
        if (result.success) {
            currentMeasureSheet = result.data;
            displayMeasureSheet(currentMeasureSheet);
            
            searchMessage.innerHTML = `
                <div class="success-message">
                    ✅ Job loaded successfully for Measure ID: <strong>${measureId}</strong><br>
                    <small>Customer: ${currentMeasureSheet.customer_name}</small>
                </div>
            `;
            
            // Scroll to customer info section
            document.querySelector('.customer-info-section').scrollIntoView({ 
                behavior: 'smooth', 
                block: 'start' 
            });
        } else {
            searchMessage.innerHTML = `
                <div class="error-message">
                    ❌ ${result.error || 'Measure sheet not found'}
                </div>
            `;
        }
    } catch (error) {
        searchMessage.innerHTML = `
            <div class="error-message">
                ❌ Error loading measure sheet: ${error.message}
            </div>
        `;
    }
}

function displayMeasureSheet(measureSheet) {
    // Update customer information
    const customerFields = document.querySelectorAll('.customer-info-section .readonly-field');
    if (customerFields.length >= 6) {
        customerFields[0].textContent = measureSheet.customer_name || 'N/A';
        customerFields[1].textContent = measureSheet.address || 'N/A';
        customerFields[2].textContent = measureSheet.phone || 'N/A';
        customerFields[3].textContent = measureSheet.email || 'N/A';
        customerFields[4].textContent = measureSheet.measure_sheet_id || 'N/A';
        customerFields[5].textContent = measureSheet.measure_date ? new Date(measureSheet.measure_date).toLocaleDateString() : 'N/A';
    }

    // Update final measurements table (show unique items grouped by room and type)
    const finalTable = document.querySelector('.editable-table tbody');
    if (finalTable) {
        finalTable.innerHTML = '';
        
        if (measureSheet.lines && measureSheet.lines.length > 0) {
            // Group lines by room and type to eliminate duplicates
            const groupedLines = {};
            
            console.log("🔍 Processing lines:", measureSheet.lines);
            
            measureSheet.lines.forEach(line => {
                const key = `${line.room}-${line.window_type}-${line.line_item_number}`;
                console.log(`📝 Processing line ${line.line_id} (item #${line.line_item_number}):`, line);
                
                if (!groupedLines[key]) {
                    groupedLines[key] = {
                        room: line.room,
                        window_type: line.window_type,
                        line_item_number: line.line_item_number,
                        initial_width: line.initial_width,
                        initial_height: line.initial_height,
                        final_width: line.final_width,
                        final_height: line.final_height,
                        notes: line.notes || '',
                        line_id: line.line_id
                    };
                }
            });
            
            console.log("📊 Grouped lines:", groupedLines);
            
            // Render grouped lines
            Object.values(groupedLines).forEach((line, index) => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${line.line_item_number}</td>
                    <td>${line.room || 'N/A'}</td>
                    <td>${line.window_type || 'N/A'}</td>
                    <td>${line.initial_width || 'N/A'}</td>
                    <td>${line.initial_height || 'N/A'}</td>
                    <td>
                        <input type="number" step="0.01" value="${line.final_width || ''}" 
                               onchange="updateFinalMeasurement(${line.line_id}, 'final_width', this.value)" 
                               placeholder="Final width">
                    </td>
                    <td>
                        <input type="number" step="0.01" value="${line.final_height || ''}" 
                               onchange="updateFinalMeasurement(${line.line_id}, 'final_height', this.value)" 
                               placeholder="Final height">
                    </td>
                    <td>
                        <textarea rows="2" onchange="updateFinalMeasurement(${line.line_id}, 'notes', this.value)" 
                                  placeholder="Final notes...">${line.notes}</textarea>
                    </td>
                `;
                finalTable.appendChild(row);
            });
        } else {
            finalTable.innerHTML = `
                <tr>
                    <td colspan="8" class="no-data">
                        No line items found for this measure sheet.
                    </td>
                </tr>
            `;
        }
    }
}

async function updateFinalMeasurement(lineId, field, value) {
    if (!currentMeasureSheet) {
        console.error('No measure sheet loaded');
        return;
    }
    
    try {
        const response = await fetch(`/api/measure-sheet/${currentMeasureSheet.measure_sheet_id}/update-line/${lineId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                [field]: value
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            console.log(`✅ Updated ${field} for line ${lineId}:`, value);
            // Optionally show a success message
            showUpdateMessage('✅ Measurement updated successfully', 'success');
        } else {
            console.error('❌ Failed to update measurement:', result.error);
            showUpdateMessage('❌ Failed to update measurement', 'error');
        }
    } catch (error) {
        console.error('❌ Error updating measurement:', error);
        showUpdateMessage('❌ Network error occurred', 'error');
    }
}

function showUpdateMessage(message, type) {
    // Create or update message element
    let messageElement = document.getElementById('updateMessage');
    if (!messageElement) {
        messageElement = document.createElement('div');
        messageElement.id = 'updateMessage';
        messageElement.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 20px;
            border-radius: 5px;
            color: white;
            font-weight: bold;
            z-index: 1000;
            transition: opacity 0.3s ease;
        `;
        document.body.appendChild(messageElement);
    }
    
    messageElement.textContent = message;
    messageElement.style.backgroundColor = type === 'success' ? '#4CAF50' : '#f44336';
    messageElement.style.opacity = '1';
    
    // Auto-hide after 3 seconds
    setTimeout(() => {
        messageElement.style.opacity = '0';
    }, 3000);
}

async function submitFinalMeasurements() {
    if (!currentMeasureSheet) {
        customAlert('Please load a measure sheet first.', 'No Measure Sheet Loaded', 'warning');
        return;
    }
    
    // Collect all final measurements
    const finalMeasurements = [];
    const rows = document.querySelectorAll('.editable-table tbody tr');
    
    rows.forEach(row => {
        const cells = row.querySelectorAll('td');
        if (cells.length >= 8) {
            const lineId = row.getAttribute('data-line-id');
            const finalWidth = cells[5].querySelector('input')?.value;
            const finalHeight = cells[6].querySelector('input')?.value;
            const notes = cells[7].querySelector('textarea')?.value;
            
            if (lineId && (finalWidth || finalHeight || notes)) {
                finalMeasurements.push({
                    line_id: parseInt(lineId),
                    final_width: finalWidth ? parseFloat(finalWidth) : null,
                    final_height: finalHeight ? parseFloat(finalHeight) : null,
                    notes: notes || ''
                });
            }
        }
    });
    
    if (finalMeasurements.length === 0) {
        customAlert('No final measurements to submit.', 'No Measurements', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`/api/measure-sheet/${currentMeasureSheet.measure_sheet_id}/submit-final`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                final_measurements: finalMeasurements
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            customAlert('✅ Final measurements submitted successfully!', 'Success', 'success');
            // Optionally reload the measure sheet to show updated data
            searchMeasure();
        } else {
            customAlert(`❌ Error submitting final measurements: ${result.error}`, 'Submission Error', 'error');
        }
    } catch (error) {
        console.error('❌ Error submitting final measurements:', error);
        customAlert('❌ Network error occurred while submitting final measurements.', 'Network Error', 'error');
    }
} 