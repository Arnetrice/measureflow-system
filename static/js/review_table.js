/**
 * Review Table JavaScript
 * Handles review table rendering and updates
 */

function updateReviewTable() {
    const container = document.getElementById('reviewTableContainer');

    if (!window.lineItems || window.lineItems.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No line items added yet.</p>
                <p>Add line items above to see them here.</p>
            </div>
        `;
        return;
    }

    // Create comprehensive table with ALL fields
    let tableHTML = `
        <table class="review-table">
            <thead>
                <tr>
                    <th>Line #</th>
                    <th>Unit Type</th>
                    <th>Room</th>
                    <th>Floor</th>
                    <th>Qty</th>
                    <th>Size Code</th>
                    <th>Width</th>
                    <th>Height</th>
                    <th>Rough Width</th>
                    <th>Rough Height</th>
                    <th>Leg Height</th>
                    <th>Cutdown Required</th>
                    <th>Cutdown Height</th>
                    <th>Unit Type</th>
                    <th>Material Type</th>
                    <th>Frame Color</th>
                    <th>Glass Make-Up</th>
                    <th>Glass Rating</th>
                    <th>Glass Color</th>
                    <th>Privacy Glass</th>
                    <th>Grid Type</th>
                    <th>Grid Vert Qty</th>
                    <th>Grid Horiz Qty</th>
                    <th>Hardware Finish</th>
                    <th>Door Finish</th>
                    <th>Bore Prep</th>
                    <th>WOCD</th>
                    <th>Mulled</th>
                    <th>Fin/Flange</th>
                    <th>Int. Trim</th>
                    <th>Ext. Trim</th>
                    <th>Ext. Casing Pattern</th>
                    <th>Drywall</th>
                    <th>Stucco</th>
                    <th>Lift/Scaffold</th>
                    <th>Pool Screen</th>
                    <th>Roof Access</th>
                    <th>Manufacturer</th>
                    <th>Notes</th>
                </tr>
            </thead>
            <tbody>
    `;

    // Debug: Log all line items being rendered
    console.log('[updateReviewTable] Rendering table with', window.lineItems.length, 'line items');
    console.log('[updateReviewTable] Line items:', window.lineItems.map(item => ({
        id: item.id,
        line_item_number: item.line_item_number,
        product_type: window.accordionPanels.find(p => p.lineItemId === item.id)?.product_type,
        room: item.room,
        floor: item.floor,
        unit_type: item.unit_type
    })));
    
    window.lineItems.forEach(item => {
        const panel = window.accordionPanels.find(p => p.lineItemId === item.id);
        if (!panel) {
            console.warn('[updateReviewTable] No panel found for line item', item.id);
        }
        
        const isDefault = (fieldName) => {
            if (!panel) return false;
            const defaults = window.getDefaultValues ? window.getDefaultValues(panel.product_type) : {};
            return defaults[fieldName] === item[fieldName];
        };

        // Helper function to format boolean values
        const formatBoolean = (value) => {
            if (value === '1' || value === 1 || value === true) return 'Yes';
            if (value === '0' || value === 0 || value === false) return 'No';
            return value || '-';
        };

        // Helper function to format values with default highlighting
        const formatValue = (value, fieldName) => {
            if (!value) return '-';
            const isDefaultValue = isDefault(fieldName);
            return isDefaultValue ? `<em>${value}</em>` : value;
        };

        tableHTML += `
            <tr onclick="selectReviewTableRow(this, ${item.id})" data-line-id="${item.id}">
                <td><strong>${item.line_item_number || item.id}</strong></td>
                <td><strong>${item.unit_type || '-'}</strong></td>
                <td>${item.room || '-'}</td>
                <td>${item.floor || '-'}</td>
                <td>${item.quantity || '-'}</td>
                <td>${item.size_code || '-'}</td>
                <td>${item.width_initial || '-'}</td>
                <td>${item.height_initial || '-'}</td>
                <td>${item.rough_width || '-'}</td>
                <td>${item.rough_height || '-'}</td>
                <td>${item.leg_height_initial || '-'}</td>
                <td>${formatBoolean(item.cutdown_required)}</td>
                <td>${item.cutdown_height || '-'}</td>
                <td>${item.unit_type || '-'}</td>
                <td>${formatValue(item.material_type, 'material_type')}</td>
                <td>${formatValue(item.frame_color, 'frame_color')}</td>
                <td>${item.glass_make_up || '-'}</td>
                <td>${formatValue(item.glass_rating, 'glass_rating')}</td>
                <td>${item.glass_color || '-'}</td>
                <td>${item.privacy_glass || '-'}</td>
                <td>${item.grid_type || '-'}</td>
                <td>${item.grid_vertical_qty || '-'}</td>
                <td>${item.grid_horizontal_qty || '-'}</td>
                <td>${formatValue(item.hardware_finish, 'hardware_finish')}</td>
                <td>${item.door_finish || '-'}</td>
                <td>${item.bore_prep || '-'}</td>
                <td>${formatBoolean(item.wocd)}</td>
                <td>${formatBoolean(item.mulled)}</td>
                <td>${formatValue(item.fin_flange, 'fin_flange')}</td>
                <td>${item.int_trim || '-'}</td>
                <td>${item.ext_trim || '-'}</td>
                <td>${item.ext_casing_pattern || '-'}</td>
                <td>${item.drywall || '-'}</td>
                <td>${item.stucco || '-'}</td>
                <td>${formatBoolean(item.lift_scaffold)}</td>
                <td>${formatBoolean(item.pool_screen)}</td>
                <td>${formatBoolean(item.roof_access)}</td>
                <td>${item.manufacturer || '-'}</td>
                <td>${item.notes || '-'}</td>
            </tr>
        `;
    });

    tableHTML += `
            </tbody>
        </table>
    `;

    container.innerHTML = tableHTML;
}

// Function to handle row selection
function selectReviewTableRow(rowElement, lineId) {
    // Remove selection from all rows
    const allRows = document.querySelectorAll('.review-table tbody tr');
    allRows.forEach(row => {
        row.classList.remove('selected');
    });
    
    // Add selection to clicked row
    rowElement.classList.add('selected');
    
    // Store selected line ID for potential use
    window.selectedReviewLineId = lineId;
    
    console.log(`Selected line item: ${lineId}`);
}

// Export functions to global scope
window.updateReviewTable = updateReviewTable;
window.selectReviewTableRow = selectReviewTableRow; 