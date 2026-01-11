/**
 * Final Measure Sheet JavaScript
 * Handles functionality for the final measure interface
 */

// Global variables
let currentMeasureSheet = null;
let currentFinalLines = [];
let lastSearchId = '';

// Helper function to normalize measure IDs (supports P-, M-, or numeric formats)
function normalizeMeasureId(measureId) {
    if (!measureId) return measureId;
    const normalized = measureId.trim().toUpperCase();
    // Backend already handles M- to P- conversion
    return normalized;
}

// Helper functions to determine unit types
function isSlidingGlassDoorUnit(unitType) {
    const slidingGlassDoorTypes = ['Slider', 'Sliding Glass Door', 'SGD', 'Sliding'];
    return slidingGlassDoorTypes.includes(unitType);
}

function isDoorUnit(unitType) {
    const doorTypes = ['Swing Door', 'Specialty Door', 'Hinged Door', 'French Door', 'Pivot', 'Snl L-Sidelite'];
    return doorTypes.includes(unitType);
}

function updateButtonStates(finalMeasureStatus) {
    const submitBtn = document.getElementById('submitFinalBtn');
    const saveDraftBtn = document.getElementById('saveDraftBtn');

    if (finalMeasureStatus === 'Completed') {
        // Disable Submit button when Completed
        submitBtn.disabled = true;
        submitBtn.style.opacity = '0.5';
        submitBtn.style.cursor = 'not-allowed';
        submitBtn.title = 'This measure sheet has already been completed';

        // Also disable Save Draft when Completed
        saveDraftBtn.disabled = true;
        saveDraftBtn.style.opacity = '0.5';
        saveDraftBtn.style.cursor = 'not-allowed';
        saveDraftBtn.title = 'This measure sheet has already been completed';

        console.log('Buttons disabled - measure sheet is Completed');
    } else {
        // Enable both buttons for other statuses
        submitBtn.disabled = false;
        submitBtn.style.opacity = '1';
        submitBtn.style.cursor = 'pointer';
        submitBtn.title = 'Submit final measurements';

        saveDraftBtn.disabled = false;
        saveDraftBtn.style.opacity = '1';
        saveDraftBtn.style.cursor = 'pointer';
        saveDraftBtn.title = 'Save progress as draft';
    }
}

function clearMeasureSheetData() {
    // Clear customer and property information
    document.getElementById('customerName').textContent = '-';
    document.getElementById('customerEmail').textContent = '-';
    document.getElementById('customerPhone').textContent = '-';
    document.getElementById('propertyAddress').textContent = '-';
    document.getElementById('propertyCity').textContent = '-';
    document.getElementById('propertyState').textContent = '-';
    document.getElementById('propertyZip').textContent = '-';
    document.getElementById('branch').textContent = '-';
    document.getElementById('projectNumber').textContent = '-';
    document.getElementById('measureSheetId').textContent = '-';
    document.getElementById('version').textContent = '-';
    document.getElementById('finalMeasureStatus').textContent = '-';
    document.getElementById('generalNotes').textContent = '-';

    // Clear final measurements table
    const tableBody = document.getElementById('finalMeasureTableBody');
    if (tableBody) {
        tableBody.innerHTML = '';
    }
    
    // Clear final notes
    const finalNotesField = document.getElementById('finalNotes');
    if (finalNotesField) {
        finalNotesField.value = '';
    }
    
    // Reset global variables
    currentMeasureSheet = null;
    currentFinalLines = [];
    
    console.log('Cleared measure sheet data');
}

// Search functionality
function handleSearchKeyPress(event) {
    if (event.key === 'Enter') {
        searchMeasureSheet();
    }
}

async function searchMeasureSheet() {
    const searchInput = normalizeMeasureId(document.getElementById('measure-search').value);
    const searchMessage = document.getElementById('searchMessage');
    
    if (!searchInput) {
        searchMessage.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-triangle"></i>
                Please enter a Measure Sheet ID or Project Number to search
            </div>
        `;
        return;
    }
    
    // Show loading message
    searchMessage.innerHTML = `
        <div class="loading-message">
            <i class="fas fa-spinner fa-spin"></i>
            Loading measure sheet: <strong>${searchInput}</strong>
        </div>
    `;
    
    try {
        // Use the final-measure-population endpoint for Final Measure Sheet data
        const response = await fetch(`/api/search/measure-sheet/final-measure-population?measure_id=${encodeURIComponent(searchInput)}`);
        const data = await response.json();
        
        if (data.success && data.multiple_versions) {
            showVersionSelection(data.versions, searchInput);
        } else if (data.success && data.measure_sheet) {
            populateFinalMeasureSheetData(data);
        } else {
            console.log('API returned error:', data);
            // Clear existing data when search fails
            clearMeasureSheetData();
            
            // Clear the loading message
            searchMessage.innerHTML = '';
            
            // Show error in modal instead of inline message
            const errorMessage = data.message || data.error || 'Measure sheet not found';
            const errorTitle = data.error || 'Error';
            console.log('Showing error modal:', errorMessage, errorTitle);
            showValidationModal(errorMessage, errorTitle, 'error');
        }
    } catch (error) {
        console.error('Search error:', error);
        
        // Clear existing data when search fails due to error
        clearMeasureSheetData();
        
        // Clear the loading message
        searchMessage.innerHTML = '';
        
        // Show error in modal instead of inline message
        showValidationModal(`Error loading measure sheet: ${error.message}`, 'Error', 'error');
    }
}

function showVersionSelection(versions, searchInput) {
    const searchMessage = document.getElementById('searchMessage');
    const modal = document.getElementById('versionSelectionModal');
    const modalBody = document.getElementById('versionSelectionBody');
    
    // Create version selection HTML
    let versionHtml = `
        <p>Found ${versions.length} versions for: <strong>${searchInput}</strong></p>
        <p>Please select a specific version:</p>
        <div class="version-options">
    `;
    
    versions.forEach(version => {
        const customerName = `${version.customer_first_name} ${version.customer_last_name}`;
        const statusText = version.measure_status === 'Draft' ? ' (Draft)' : ' (Finalized)';
        const statusColor = version.measure_status === 'Draft' ? '#e3f2fd' : '#d4edda';
        const textColor = version.measure_status === 'Draft' ? '#2c3e50' : '#155724';
        const versionDisplayId = version.project_number ? version.project_number.replace('P-', 'M-') : 'N/A';

        versionHtml += `
            <button onclick="selectVersion('${version.measure_sheet_id}')"
                    class="version-option-btn"
                    style="background: ${statusColor}; color: ${textColor};">
                <strong>Version ${version.version || 'N/A'}</strong> - ${versionDisplayId}<br>
                <small>Customer: ${customerName}${statusText} | Created: ${new Date(version.created_at).toLocaleDateString()}</small>
            </button>
        `;
    });
    
    versionHtml += `
        </div>
    `;
    
    modalBody.innerHTML = versionHtml;
    modal.style.display = 'block';
}

async function selectVersion(measureSheetId) {
    try {
        // Use final-measure-population endpoint to get BOTH Initial and Final lines
        const response = await fetch(`/api/search/measure-sheet/final-measure-population?measure_id=${measureSheetId}`);
        const data = await response.json();

        if (data.success && data.measure_sheet) {
            closeVersionModal();
            populateFinalMeasureSheetData(data);
        } else {
            showMessage('Error loading selected version', 'error');
        }
    } catch (error) {
        console.error('Version selection error:', error);
        showMessage('Error loading selected version', 'error');
    }
}

function closeVersionModal() {
    document.getElementById('versionSelectionModal').style.display = 'none';
}

function populateFinalMeasureSheetData(data) {
    // Set current measure sheet
    currentMeasureSheet = data.measure_sheet;
    // Store line items in the current measure sheet for access by other functions
    currentMeasureSheet.line_items = data.line_items;
    lastSearchId = document.getElementById('measure-search').value.trim();

    // Populate customer and property information
    populateCustomerInfo(data.customer_data, data.property_data, data.sheet_data);

    // Populate final measure lines
    populateFinalMeasureLines(data.line_items);

    // Populate final notes
    populateFinalNotes(data.measure_sheet);

    // Check if initial measure sheet is finalized
    const customerName = `${data.customer_data.first_name} ${data.customer_data.last_name}`;
    const searchMessage = document.getElementById('searchMessage');

    const displayId = data.measure_sheet.project_number ? data.measure_sheet.project_number.replace('P-', 'M-') : 'N/A';

    if (data.sheet_data.measure_status !== 'Finalized') {
        const initialStatus = data.sheet_data.measure_status || 'Draft';

        // Show warning message inline
        const warningStyle = 'background: #fff3cd; color: #856404; padding: 12px 20px; border-radius: 6px; border-left: 4px solid #ffc107;';
        searchMessage.innerHTML = `<div style="${warningStyle}">⚠️ Initial Measure Sheet ${displayId} is in ${initialStatus} status. It must be Finalized before starting final measurements.</div>`;

        // Hide the form - don't show any details when not finalized
        document.getElementById('finalMeasureForm').style.display = 'none';

        // Return early - don't proceed with populating form data
        return;
    } else {
        // Show success message
        const statusText = ' (Finalized - Ready for Final Measurements)';
        const messageStyle = 'background: #d4edda; color: #155724; padding: 12px 20px; border-radius: 6px; border-left: 4px solid #28a745;';
        searchMessage.innerHTML = `<div style="${messageStyle}"><i class="fas fa-check-circle"></i> Loaded measure sheet: ${displayId} - Customer: ${customerName}${statusText}</div>`;
    }

    // Update button states based on final_measure_status
    updateButtonStates(currentMeasureSheet.final_measure_status);

    // Show the form
    document.getElementById('finalMeasureForm').style.display = 'block';

    // Scroll to form
    document.getElementById('finalMeasureForm').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function populateCustomerInfo(customerData, propertyData, sheetData) {
    // Populate customer information
    document.getElementById('customerName').textContent = `${customerData.first_name} ${customerData.last_name}`;
    document.getElementById('customerEmail').textContent = customerData.email || 'N/A';
    document.getElementById('customerPhone').textContent = customerData.phone || 'N/A';
    
    // Populate property information
    document.getElementById('propertyAddress').textContent = propertyData.address || 'N/A';
    document.getElementById('propertyCity').textContent = propertyData.city || 'N/A';
    document.getElementById('propertyState').textContent = propertyData.state || 'N/A';
    document.getElementById('propertyZip').textContent = propertyData.zip || 'N/A';
    
    // Populate sheet metadata
    document.getElementById('branch').textContent = sheetData.branch || 'N/A';
    document.getElementById('projectNumber').textContent = sheetData.project_number || 'N/A';
    const sheetDisplayId = sheetData.project_number ? sheetData.project_number.replace('P-', 'M-') : 'N/A';
    document.getElementById('measureSheetId').textContent = sheetDisplayId;
    document.getElementById('version').textContent = sheetData.version || 'N/A';

    // Populate final measure status with color coding
    const finalMeasureStatusElement = document.getElementById('finalMeasureStatus');
    const finalMeasureStatus = currentMeasureSheet?.final_measure_status || 'N/A';
    finalMeasureStatusElement.textContent = finalMeasureStatus;
    
    // Apply color coding based on status
    finalMeasureStatusElement.style.display = 'inline-block';
    finalMeasureStatusElement.style.padding = '4px 12px';
    finalMeasureStatusElement.style.borderRadius = '4px';
    finalMeasureStatusElement.style.fontWeight = '600';
    finalMeasureStatusElement.style.fontSize = '13px';
    
    switch(finalMeasureStatus) {
        case 'Not Started':
            finalMeasureStatusElement.style.backgroundColor = '#e3f2fd';
            finalMeasureStatusElement.style.color = '#1976d2';
            break;
        case 'In Progress':
            finalMeasureStatusElement.style.backgroundColor = '#fff3e0';
            finalMeasureStatusElement.style.color = '#f57c00';
            break;
        case 'Completed':
            finalMeasureStatusElement.style.backgroundColor = '#e8f5e9';
            finalMeasureStatusElement.style.color = '#2e7d32';
            break;
        case 'Rejected':
            finalMeasureStatusElement.style.backgroundColor = '#ffebee';
            finalMeasureStatusElement.style.color = '#c62828';
            break;
        default:
            finalMeasureStatusElement.style.backgroundColor = '#f5f5f5';
            finalMeasureStatusElement.style.color = '#616161';
    }

    // Populate initial notes from initial measure
    document.getElementById('generalNotes').textContent = sheetData.general_notes || 'No notes provided';
}

function populateFinalMeasureLines(lineItems) {
    console.log('🔍 DEBUG: populateFinalMeasureLines called with:', lineItems);
    const tableBody = document.getElementById('finalMeasureTableBody');

    if (!tableBody) {
        return;
    }

    currentFinalLines = [];

    // Get Initial measure lines for reference
    const initialLines = lineItems.filter(line => line.measure_type === 'Initial');

    // Get Final measure lines
    const finalLines = lineItems.filter(line => line.measure_type === 'Final');

    if (finalLines.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="9" class="no-data">
                    <i class="fas fa-info-circle"></i>
                    No final measure lines found for this measure sheet.
                </td>
            </tr>
        `;
        return;
    }

    tableBody.innerHTML = '';

    finalLines.forEach((line, index) => {
        console.log(`🔍 DEBUG Line ${index}:`, {
            line_id: line.line_id,
            line_item_number: line.line_item_number,
            fin_flange: line.fin_flange,
            fin_flange_type: typeof line.fin_flange,
            fin_flange_length: line.fin_flange ? line.fin_flange.length : 0
        });
        const row = document.createElement('tr');
        row.className = 'measure-row';
        row.dataset.lineId = line.line_id;
        row.dataset.lineNumber = line.line_item_number;
        
        // Get corresponding initial line for comparison
        const initialLine = initialLines.find(initLine =>
            initLine.line_item_number === line.line_item_number
        );
        if (initialLine) {
            console.log(`🔍 DEBUG Initial Line ${index}:`, {
                fin_flange: initialLine.fin_flange,
                fin_flange_type: typeof initialLine.fin_flange
            });
        }

        row.innerHTML = `
            <td class="line-number">${line.line_item_number}</td>
            <td class="room">${line.room || 'N/A'}</td>
            <td class="unit-type">${line.unit_type || 'N/A'}</td>
            <td class="width-cell">
                <div class="initial-value">${initialLine && initialLine.width_initial !== null && initialLine.width_initial !== undefined ? initialLine.width_initial.toString() : 'N/A'}</div>
                <input type="number" step="0.1" min="0" 
                       value="${line.final_width || ''}" 
                       class="measure-input final-width-input"
                       onchange="updateVisualIndicators(${line.line_id}, 'width')"
                       placeholder="Enter width">
            </td>
            <td class="height-cell">
                <div class="initial-value">${initialLine && initialLine.height_initial !== null && initialLine.height_initial !== undefined ? initialLine.height_initial.toString() : 'N/A'}</div>
                <input type="number" step="0.1" min="0" 
                       value="${line.final_height || ''}" 
                       class="measure-input final-height-input"
                       onchange="updateVisualIndicators(${line.line_id}, 'height')"
                       placeholder="Enter height">
            </td>
            <td class="leg-height-cell">
                <div class="initial-value">${initialLine && initialLine.leg_height_initial !== null && initialLine.leg_height_initial !== undefined ? initialLine.leg_height_initial.toString() : 'N/A'}</div>
                <input type="number" step="0.1" min="0" 
                       value="${line.final_leg_height || ''}" 
                       class="measure-input final-leg-height-input"
                       onchange="updateVisualIndicators(${line.line_id}, 'leg_height')"
                       placeholder="Enter leg height"
                       ${(line.unit_type === 'Shape' || line.unit_type === 'SH-Radius' || line.unit_type === 'Combination') ? '' : 'disabled'}>
            </td>
            <td class="quantity">${line.quantity || 'N/A'}</td>
            <td class="track-depth-cell">
                <div class="initial-value">${initialLine ? (initialLine.track_depth || 'N/A') : 'N/A'}</div>
                <input type="number" 
                       step="0.1" 
                       min="0" 
                       class="measure-input track-depth-input" 
                       value="${line.track_depth || ''}"
                       onchange="updateVisualIndicators(${line.line_id}, 'track_depth')"
                       placeholder="Enter track depth"
                       ${!isSlidingGlassDoorUnit(line.product_type) ? 'disabled' : ''}>
            </td>
            <td class="frame-depth-cell">
                <div class="initial-value">${initialLine ? (initialLine.frame_depth || 'N/A') : 'N/A'}</div>
                <input type="number" 
                       step="0.1" 
                       min="0" 
                       class="measure-input frame-depth-input" 
                       value="${line.frame_depth || ''}"
                       onchange="updateVisualIndicators(${line.line_id}, 'frame_depth')"
                       placeholder="Enter frame depth"
                       ${!isDoorUnit(line.product_type) ? 'disabled' : ''}>
            </td>
            <td class="stucco-cell">
                <div class="initial-value">${initialLine ? (initialLine.stucco || 'N/A') : 'N/A'}</div>
                <select class="installation-select" onchange="updateVisualIndicators(${line.line_id}, 'stucco')" required>
                    <option value="">Select</option>
                    <option value="Yes" ${line.stucco === 'Yes' ? 'selected' : ''}>Yes</option>
                    <option value="No" ${line.stucco === 'No' ? 'selected' : ''}>No</option>
                </select>
            </td>
            <td class="buck-cell">
                <div class="initial-value">N/A</div>
                <select class="installation-select" onchange="updateVisualIndicators(${line.line_id}, 'buck')" required>
                    <option value="">Select</option>
                    <option value="Yes" ${line.buck === 'Yes' ? 'selected' : ''}>Yes</option>
                    <option value="No" ${line.buck === 'No' ? 'selected' : ''}>No</option>
                </select>
            </td>
            <td class="fin-flange-cell">
                ${(() => {
                    // Map numeric codes to text values if needed
                    const mapFinFlange = (value) => {
                        if (!value || value === 'N/A' || value === '') return null;
                        // If it's already text, return as-is
                        if (typeof value === 'string' && ['Fin', 'Flange', 'Fin/Flange', 'Box', 'None'].includes(value)) {
                            return value;
                        }
                        // Map numeric codes to text (if database stores codes)
                        const numValue = parseInt(value);
                        const mapping = {1: 'Fin', 2: 'Flange', 3: 'Fin/Flange', 4: 'Box', 5: 'None'};
                        return mapping[numValue] || null;
                    };
                    // Get initial value for display (always show this)
                    const initialFinFlange = initialLine ? mapFinFlange(initialLine.fin_flange) : null;
                    const initialDisplay = initialFinFlange || 'N/A';
                    
                    // Get final value - only pre-select if:
                    // 1. The value exists and is not empty
                    // 2. AND the final line has been actively edited (has final_width/final_height)
                    // This prevents pre-filling from initial values when final line is new
                    const finalFinFlangeRaw = line.fin_flange;
                    const hasFinalMeasurements = (line.final_width || line.final_height);
                    const finalMatchesInitial = initialLine && initialFinFlange && 
                                               finalFinFlangeRaw === initialLine.fin_flange;
                    
                    let finalFinFlange = null;
                    if (finalFinFlangeRaw && 
                        finalFinFlangeRaw !== '' && 
                        finalFinFlangeRaw !== null && 
                        finalFinFlangeRaw !== undefined && 
                        finalFinFlangeRaw !== 'N/A' &&
                        (hasFinalMeasurements || !finalMatchesInitial)) {
                        // Only use if final measurements exist OR it's different from initial
                        finalFinFlange = mapFinFlange(finalFinFlangeRaw);
                    }
                    console.log(`🔍 fin_flange for line ${line.line_id}:`, {
                        raw: finalFinFlangeRaw,
                        mapped: finalFinFlange,
                        hasFinalMeasurements: hasFinalMeasurements,
                        finalMatchesInitial: finalMatchesInitial,
                        willPreSelect: finalFinFlange !== null
                    });
                    
                    return `
                        <div class="initial-value">${initialDisplay}</div>
                        <select class="installation-select" onchange="updateVisualIndicators(${line.line_id}, 'fin_flange')">
                            <option value="">Select</option>
                            <option value="Fin" ${finalFinFlange === 'Fin' ? 'selected' : ''}>Fin</option>
                            <option value="Flange" ${finalFinFlange === 'Flange' ? 'selected' : ''}>Flange</option>
                            <option value="Fin/Flange" ${finalFinFlange === 'Fin/Flange' ? 'selected' : ''}>Fin/Flange</option>
                            <option value="Box" ${finalFinFlange === 'Box' ? 'selected' : ''}>Box</option>
                            <option value="None" ${finalFinFlange === 'None' ? 'selected' : ''}>None</option>
                        </select>
                    `;
                })()}
            </td>
            <td class="notes-cell">
                <div class="initial-value" style="min-height: 24px; max-height: 60px; overflow-y: auto; white-space: normal; word-wrap: break-word; line-height: 1.4;">${initialLine && initialLine.notes !== null && initialLine.notes !== undefined ? initialLine.notes.toString() : 'N/A'}</div>
                <input type="text"
                       value="${line.final_notes || ''}"
                       class="notes-input"
                       placeholder="Enter notes">
            </td>
        `;

        tableBody.appendChild(row);
        currentFinalLines.push(line);

        // Apply visual indicators on load to show differences for saved measurements
        updateVisualIndicators(line.line_id, 'all');
    });
}

function updateVisualIndicators(lineId, fieldType) {
    
    const row = document.querySelector(`tr[data-line-id="${lineId}"]`);
    if (!row) {
        return;
    }

    const line = currentFinalLines.find(l => l.line_id === lineId);
    if (!line) {
        return;
    }

    // Get corresponding initial line from the original line items
    const initialLine = currentMeasureSheet.line_items?.find(initLine =>
        initLine.measure_type === 'Initial' &&
        initLine.line_item_number === line.line_item_number
    );
    
    if (fieldType === 'width' || fieldType === 'all') {
        const widthInput = row.querySelector('.final-width-input');
        const initialWidth = initialLine?.width_initial ? parseFloat(initialLine.width_initial.toString()) : 0;
        const finalWidth = parseFloat(widthInput.value) || 0;

        if (Math.abs(finalWidth - initialWidth) > 0.5) {
            widthInput.classList.add('highlight-difference');
        } else {
            widthInput.classList.remove('highlight-difference');
        }
    }

    if (fieldType === 'height' || fieldType === 'all') {
        const heightInput = row.querySelector('.final-height-input');
        const initialHeight = initialLine?.height_initial ? parseFloat(initialLine.height_initial.toString()) : 0;
        const finalHeight = parseFloat(heightInput.value) || 0;

        if (Math.abs(finalHeight - initialHeight) > 0.5) {
            heightInput.classList.add('highlight-difference');
        } else {
            heightInput.classList.remove('highlight-difference');
        }
    }
    
         // Track Depth indicators
     if (fieldType === 'track_depth' || fieldType === 'all') {
         const trackDepthInput = row.querySelector('.track-depth-input');
         const initialTrackDepth = initialLine?.track_depth;
         const finalTrackDepth = trackDepthInput.value;

         if (initialTrackDepth && finalTrackDepth && parseFloat(initialTrackDepth) !== parseFloat(finalTrackDepth)) {
             trackDepthInput.classList.add('highlight-difference');
         } else {
             trackDepthInput.classList.remove('highlight-difference');
         }
     }

     // Frame Depth indicators
     if (fieldType === 'frame_depth' || fieldType === 'all') {
         const frameDepthInput = row.querySelector('.frame-depth-input');
         const initialFrameDepth = initialLine?.frame_depth;
         const finalFrameDepth = frameDepthInput.value;

         if (initialFrameDepth && finalFrameDepth && parseFloat(initialFrameDepth) !== parseFloat(finalFrameDepth)) {
             frameDepthInput.classList.add('highlight-difference');
         } else {
             frameDepthInput.classList.remove('highlight-difference');
         }
     }
     
     if (fieldType === 'stucco' || fieldType === 'all') {
         const stuccoSelect = row.querySelector('.stucco-cell select');
         const initialStucco = initialLine?.stucco;
         const finalStucco = stuccoSelect.value;

         if (initialStucco && finalStucco && initialStucco !== finalStucco) {
             stuccoSelect.classList.add('highlight-difference');
         } else {
             stuccoSelect.classList.remove('highlight-difference');
         }
     }

     if (fieldType === 'fin_flange' || fieldType === 'all') {
         const finSelect = row.querySelector('.fin-flange-cell select');
         const initialFin = initialLine?.fin_flange;
         const finalFin = finSelect.value;

         if (initialFin && finalFin && initialFin !== finalFin) {
             finSelect.classList.add('highlight-difference');
         } else {
             finSelect.classList.remove('highlight-difference');
         }
     }
}

function collectFinalMeasureData() {
    const finalMeasurements = [];
    
         document.querySelectorAll('.measure-row').forEach(row => {
         const lineId = row.dataset.lineId;
         const lineNumber = row.dataset.lineNumber;
        const finalWidth = row.querySelector('.final-width-input').value;
        const finalHeight = row.querySelector('.final-height-input').value;
        const finalLegHeight = row.querySelector('.final-leg-height-input').value;
        const trackDepth = row.querySelector('.track-depth-input').value;
        const frameDepth = row.querySelector('.frame-depth-input').value;
        const stucco = row.querySelector('.stucco-cell select').value;
        const buck = row.querySelector('.buck-cell select').value;
        const finFlange = row.querySelector('.fin-flange-cell select').value;
        const notes = row.querySelector('.notes-cell .notes-input').value;
        
        finalMeasurements.push({
            line_id: parseInt(lineId),
            line_item_number: parseInt(lineNumber),
            final_width: finalWidth ? parseFloat(finalWidth) : null,
            final_height: finalHeight ? parseFloat(finalHeight) : null,
            final_leg_height: finalLegHeight ? parseFloat(finalLegHeight) : null,
            track_depth: trackDepth ? parseFloat(trackDepth) : null,
            frame_depth: frameDepth ? parseFloat(frameDepth) : null,
            stucco: stucco || null,
            buck: buck || null,
            fin_flange: finFlange || null,
            final_notes: notes || null
        });
    });
    
    return finalMeasurements;
}

function collectFinalNotesData() {
    // Collect the global final notes from the form
    const finalNotes = document.getElementById('finalNotes')?.value || '';
    return finalNotes;
}

function populateFinalNotes(measureSheetData) {
    // Populate the final notes field if it exists
    const finalNotesField = document.getElementById('finalNotes');
    if (finalNotesField && measureSheetData.final_notes) {
        finalNotesField.value = measureSheetData.final_notes;
    }
}

async function saveDraft() {
    console.log('Save draft called. Current measure sheet:', currentMeasureSheet);
    
    if (!currentMeasureSheet) {
        showMessage('No measure sheet loaded', 'error');
        return;
    }
    
    const finalMeasurements = collectFinalMeasureData();
    const finalNotes = collectFinalNotesData();
    console.log('Collected final measurements:', finalMeasurements);
    console.log('Collected final notes:', finalNotes);
    
    try {
        // Prefer project_number over measure_sheet_id for API calls
        console.log('🔍 DEBUG: currentMeasureSheet object:', JSON.stringify(currentMeasureSheet, null, 2));
        console.log('🔍 DEBUG: currentMeasureSheet.project_number:', currentMeasureSheet.project_number);
        console.log('🔍 DEBUG: currentMeasureSheet.measure_sheet_id:', currentMeasureSheet.measure_sheet_id);
        
        const measureId = (currentMeasureSheet.project_number && currentMeasureSheet.project_number.trim()) 
            ? currentMeasureSheet.project_number.trim() 
            : (currentMeasureSheet.measure_sheet_id ? String(currentMeasureSheet.measure_sheet_id) : null);
        
        console.log('🔍 DEBUG: Selected measureId:', measureId);
        
        if (!measureId) {
            console.error('❌ ERROR: No valid measure ID found!');
            showMessage('Invalid measure sheet ID', 'error');
            return;
        }
        
        const url = `/api/measure-sheet/${measureId}/final-measurements`;
        const payload = {
            final_measurements: finalMeasurements,
            final_notes: finalNotes,
            is_draft: true
        };
        
        console.log('📤 Sending request to:', url);
        console.log('📤 Using measure_id:', measureId);
        console.log('📤 Payload:', payload);
        
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        console.log('📥 Response status:', response.status);
        const result = await response.json();
        console.log('📥 Response result:', JSON.stringify(result, null, 2));
        
        if (result.success) {
            showMessage('Draft saved successfully', 'success');
        } else {
            console.error('❌ Error response:', result.error);
            console.error('❌ Error message:', result.message);
            showMessage(`Error saving draft: ${result.error}`, 'error');
        }
    } catch (error) {
        console.error('Save draft error:', error);
        showMessage(`Error saving draft: ${error.message}`, 'error');
    }
}

// Global flag to prevent duplicate submissions
let isSubmitting = false;

async function submitFinalMeasure() {
    console.log('Submit final measure called. Current measure sheet:', currentMeasureSheet);
    
    if (!currentMeasureSheet) {
        showMessage('No measure sheet loaded', 'error');
        return;
    }
    
    // Check if already submitting
    if (isSubmitting) {
        showMessage('Submission already in progress. Please wait...', 'warning');
        return;
    }
    
    // Check if measure sheet is already completed
    if (currentMeasureSheet.final_measure_status === 'Completed') {
        showMessage('This measure sheet has already been completed and cannot be submitted again.', 'error');
        return;
    }
    
    const finalMeasurements = collectFinalMeasureData();
    const finalNotes = collectFinalNotesData();
    console.log('Collected final measurements for submission:', finalMeasurements);
    console.log('Collected final notes for submission:', finalNotes);
    
    // Comprehensive validation - all fields except notes are required
    const validationErrors = [];
    
    finalMeasurements.forEach((measurement, index) => {
        const lineNumber = index + 1;
        
        if (!measurement.final_width || measurement.final_width.toString().trim() === '') {
            validationErrors.push(`Line ${lineNumber}: Final Width is required`);
        }
        
        if (!measurement.final_height || measurement.final_height.toString().trim() === '') {
            validationErrors.push(`Line ${lineNumber}: Final Height is required`);
        }
        
        // Only require leg height for Shape, SH-Radius, or Combination unit types
        const line = currentFinalLines.find(l => l.line_id === measurement.line_id);
        if (line && (line.unit_type === 'Shape' || line.unit_type === 'SH-Radius' || line.unit_type === 'Combination')) {
            if (!measurement.final_leg_height || measurement.final_leg_height.toString().trim() === '') {
                validationErrors.push(`Line ${lineNumber}: Final Leg Height is required for ${line.unit_type}`);
            }
        }
        
        
        if (!measurement.stucco || measurement.stucco === '') {
            validationErrors.push(`Line ${lineNumber}: Stucco is required`);
        }
        
        if (!measurement.buck || measurement.buck === '') {
            validationErrors.push(`Line ${lineNumber}: Buck is required`);
        }
        
        if (!measurement.fin_flange || measurement.fin_flange === '') {
            validationErrors.push(`Line ${lineNumber}: Fin/Flange is required`);
        }
        
        // Validate depth fields based on unit type
        if (line) {
            if (isSlidingGlassDoorUnit(line.product_type)) {
                // Track Depth required for Sliding Glass Doors
                if (!measurement.track_depth || measurement.track_depth.toString().trim() === '') {
                    validationErrors.push(`Line ${lineNumber}: Track Depth is required for ${line.product_type}`);
                }
            } else if (isDoorUnit(line.product_type)) {
                // Frame Depth required for Swing/Specialty Doors
                if (!measurement.frame_depth || measurement.frame_depth.toString().trim() === '') {
                    validationErrors.push(`Line ${lineNumber}: Frame Depth is required for ${line.product_type}`);
                }
            }
        }
    });
    
    if (validationErrors.length > 0) {
        const errorMessage = 'Please complete all required fields:\n\n' + validationErrors.join('\n');
        showMessage(errorMessage, 'error');
        return;
    }

    // Confirm submission using custom modal
    const confirmed = await showConfirmationModal(
        'Are you sure you want to submit the final measurements?\n\nThis will finalize the final measure sheet and cannot be undone.',
        'Confirm Submission',
        '⚠️'
    );

    if (!confirmed) {
        return;
    }

    // Set submitting flag to prevent duplicate submissions
    isSubmitting = true;
    
    // Disable submit button to prevent double-clicks
    const submitButton = document.querySelector('button[onclick="submitFinalMeasure()"]');
    if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = 'Submitting...';
    }

    try {
        // Prefer project_number over measure_sheet_id for API calls
        const measureId = (currentMeasureSheet.project_number && currentMeasureSheet.project_number.trim()) 
            ? currentMeasureSheet.project_number.trim() 
            : (currentMeasureSheet.measure_sheet_id ? String(currentMeasureSheet.measure_sheet_id) : null);
        
        if (!measureId) {
            showMessage('Invalid measure sheet ID', 'error');
            isSubmitting = false;
            return;
        }
        
        console.log('Submitting final measurements with measure_id:', measureId);
        
        const response = await fetch(`/api/measure-sheet/${measureId}/final-measurements`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                final_measurements: finalMeasurements,
                final_notes: finalNotes,
                is_draft: false
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            const emailText = result.email_sent ? ' Email notification sent.' : '';
            showMessage(`Final measurements submitted successfully!${emailText}`, 'success');
            // Update the measure sheet status to prevent further submissions
            if (currentMeasureSheet) {
                currentMeasureSheet.final_measure_status = 'Completed';
            }
            // Optionally reload the data to show updated status
            setTimeout(() => {
                searchMeasureSheet();
            }, 2000);
        } else {
            showMessage(`Error submitting final measurements: ${result.error}`, 'error');
        }
    } catch (error) {
        console.error('Submit error:', error);
        showMessage('Error submitting final measurements', 'error');
    } finally {
        // Reset submitting flag and re-enable button
        isSubmitting = false;
        if (submitButton) {
            submitButton.disabled = false;
            submitButton.textContent = 'Submit Final Measure';
        }
    }
}

function clearSearch() {
    document.getElementById('measure-search').value = '';
    document.getElementById('searchMessage').innerHTML = '';
    document.getElementById('finalMeasureForm').style.display = 'none';
    currentMeasureSheet = null;
    currentFinalLines = [];
    lastSearchId = '';
}

function showMessage(message, type) {
    const actionMessage = document.getElementById('actionMessage');
    const messageClass = type === 'success' ? 'success-message' : 'error-message';
    const icon = type === 'success' ? 'fas fa-check-circle' : 'fas fa-exclamation-triangle';
    
    actionMessage.innerHTML = `
        <div class="${messageClass}">
            <i class="${icon}"></i>
            ${message}
        </div>
    `;
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        actionMessage.innerHTML = '';
    }, 5000);
}

// Close modal when clicking outside
window.onclick = function(event) {
    const modal = document.getElementById('versionSelectionModal');
    if (event.target === modal) {
        closeVersionModal();
    }

    const validationModal = document.getElementById('validationModal');
    if (event.target === validationModal) {
        closeValidationModal();
    }

    const confirmationModal = document.getElementById('confirmationModal');
    if (event.target === confirmationModal) {
        cancelConfirmation();
    }
}

// Validation Modal Functions
function showValidationModal(message, title = 'Alert', type = 'info') {
    console.log('showValidationModal called with:', message, title, type);
    
    // Check if modal elements exist
    const modal = document.getElementById('validationModal');
    const titleElement = document.getElementById('validationModalTitle');
    const messageElement = document.getElementById('validationModalMessage');
    const iconElement = document.getElementById('validationModalIcon');
    
    if (!modal) {
        console.error('validationModal element not found');
        return;
    }
    if (!titleElement) {
        console.error('validationModalTitle element not found');
        return;
    }
    if (!messageElement) {
        console.error('validationModalMessage element not found');
        return;
    }
    if (!iconElement) {
        console.error('validationModalIcon element not found');
        return;
    }
    
    // Set the title
    titleElement.textContent = title;
    
    // Set the message
    messageElement.textContent = message;
    
    // Set the icon based on type
    switch(type) {
        case 'error':
            iconElement.textContent = '❌';
            iconElement.style.color = '#dc3545';
            break;
        case 'warning':
            iconElement.textContent = '⚠️';
            iconElement.style.color = '#ffc107';
            break;
        case 'success':
            iconElement.textContent = '✅';
            iconElement.style.color = '#28a745';
            break;
        default:
            iconElement.textContent = 'ℹ️';
            iconElement.style.color = '#17a2b8';
    }
    
    // Show the modal
    console.log('Showing modal');
    modal.style.display = 'flex';
}

function closeValidationModal() {
    document.getElementById('validationModal').style.display = 'none';
}


// Confirmation Modal Functions
let confirmationResolve = null;

function showConfirmationModal(message, title = 'Confirm Action', icon = '⚠️') {
    console.log('showConfirmationModal called with:', message, title, icon);

    return new Promise((resolve) => {
        confirmationResolve = resolve;

        const modal = document.getElementById('confirmationModal');
        const titleElement = document.getElementById('confirmationModalTitle');
        const messageElement = document.getElementById('confirmationModalMessage');
        const iconElement = document.getElementById('confirmationModalIcon');

        if (!modal || !titleElement || !messageElement || !iconElement) {
            console.error('Confirmation modal elements not found');
            resolve(false);
            return;
        }

        // Set the title, message, and icon
        titleElement.textContent = title;
        messageElement.textContent = message;
        iconElement.textContent = icon;

        // Show the modal
        modal.style.display = 'flex';
    });
}

function acceptConfirmation() {
    document.getElementById('confirmationModal').style.display = 'none';
    if (confirmationResolve) {
        confirmationResolve(true);
        confirmationResolve = null;
    }
}

function cancelConfirmation() {
    document.getElementById('confirmationModal').style.display = 'none';
    if (confirmationResolve) {
        confirmationResolve(false);
        confirmationResolve = null;
    }
}
