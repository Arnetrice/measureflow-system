/**
 * Validation JavaScript
 * Handles conditional validation and styling for form fields
 */

// Validation styling constants
const VALIDATION_STYLES = {
    error: {
        backgroundColor: '#fff3cd',
        borderColor: '#ffc107',
        boxShadow: '0 0 0 2px rgba(255, 193, 7, 0.2)'
    },
    default: {
        backgroundColor: '',
        borderColor: '',
        boxShadow: ''
    }
};

// Track validation state globally
let validationState = {
    hasAttemptedSubmit: false,
    invalidFields: new Set()
};

// Function to check if a field is required based on contextual logic
function isFieldRequired(fieldName, lineItem, product_type) {
    // Always required fields for any product type
    const alwaysRequired = [
        'room', 'floor', 'quantity', 'width_initial', 'height_initial'
    ];
    
    if (alwaysRequired.includes(fieldName)) {
        return true;
    }
    
    // Product-specific required fields
    switch (product_type) {
        case 'Windows':
            return isWindowFieldRequired(fieldName, lineItem);
        case 'Sliding Glass Door':
            return isSlidingDoorFieldRequired(fieldName, lineItem);
        case 'Swing Door':
            return isSwingDoorFieldRequired(fieldName, lineItem);
        case 'Specialty Door':
            return isSpecialtyDoorFieldRequired(fieldName, lineItem);
        default:
            return false;
    }
}

// Window-specific field requirements
function isWindowFieldRequired(fieldName, lineItem) {
    // UPDATED: Removed fields that were moved to defaults or are optional
    // Material Type, Frame Color, Glass Rating, Glass Color, Privacy Glass = moved to defaults
    // Int Trim, Ext Trim, Drywall, Manufacturer = optional (no asterisk)
    const windowRequired = [
        'fin_flange'
    ];
    
    if (windowRequired.includes(fieldName)) {
        return true;
    }
    
    // Conditional requirements for windows
    switch (fieldName) {
        case 'unit_type':
            return true; // Always required for windows
        case 'leg_height_initial':
            // Only required if unit_type is 'Shape' (Architectural Window), 'SH-Radius' (Radius Top Single Hung), or 'Combination'
            return lineItem.unit_type === 'Shape' || lineItem.unit_type === 'SH-Radius' || lineItem.unit_type === 'Combination';
        case 'grid_type':
            return false; // Optional checkbox - not required
        case 'grid_vertical_qty':
        case 'grid_horizontal_qty':
            // Handled by special either/or validation in validateLineItem
            return false;
        case 'mulled':
            // Only required if quantity > 1
            return parseInt(lineItem.quantity) > 1;
        case 'rough_width':
        case 'rough_height':
            return false; // Never required for windows
        case 'cutdown_required':
        case 'cutdown_height':
            return false; // Not applicable for windows
        case 'hardware_finish':
        case 'door_finish':
        case 'bore_prep':
        case 'door_config':
            return false; // Not applicable for windows
        default:
            return false;
    }
}

// Sliding Glass Door-specific field requirements
function isSlidingDoorFieldRequired(fieldName, lineItem) {
    // UPDATED: Removed fields that were moved to defaults or are optional
    // Int Trim is optional for SGD (checkbox-based)
    const sgdRequired = [
        'unit_type', 'fin_flange', 'track_depth'
    ];
    
    if (sgdRequired.includes(fieldName)) {
        return true;
    }
    
    // Conditional requirements for sliding doors
    switch (fieldName) {
        case 'cutdown_required':
        case 'cutdown_height':
            return false; // Not applicable for sliding glass doors
        case 'grid_type':
            return false; // Optional checkbox - not required
        case 'grid_vertical_qty':
        case 'grid_horizontal_qty':
            // Handled by special either/or validation in validateLineItem
            return false;
        case 'rough_width':
        case 'rough_height':
            return false; // Never required for sliding doors
        case 'leg_height_initial':
            return false; // Not applicable for sliding doors
        case 'unit_type':
            return false; // Not applicable for sliding doors
        case 'mulled':
            return false; // Not applicable for sliding doors
        case 'pool_screen':
        case 'roof_access':
            return false; // Not applicable for sliding doors
        case 'bore_prep':
            return false; // Not applicable for sliding doors
        default:
            return false;
    }
}

// Swing Door-specific field requirements
function isSwingDoorFieldRequired(fieldName, lineItem) {
    // UPDATED: Removed fields that were moved to defaults or are optional
    // Int Trim has asterisk for Swing Door (line 1262)
    // fin_flange is HIDDEN for Swing Door (line 18)
    // wocd is HIDDEN for Swing Door (line 18)
    const swingDoorRequired = [
        'unit_type', 'int_trim', 'frame_depth', 'swing_handing'
    ];
    
    if (swingDoorRequired.includes(fieldName)) {
        return true;
    }
    
    // Conditional requirements for swing doors
    switch (fieldName) {
        case 'cutdown_required':
            return false; // Not applicable for swing doors (hidden from UI)
        case 'cutdown_height':
            return false; // Not applicable for swing doors (hidden from UI)
        case 'grid_type':
            return false; // Optional checkbox - not required
        case 'grid_vertical_qty':
        case 'grid_horizontal_qty':
            // Handled by special either/or validation in validateLineItem
            return false;
        case 'rough_width':
        case 'rough_height':
            return false; // Never required for swing doors
        case 'leg_height_initial':
            return false; // Not applicable for swing doors
        case 'swing_handing':
            return true; // Always required for swing doors
        case 'unit_type':
            return false; // Not applicable for swing doors
        case 'size_code':
            return false; // Not applicable for swing doors
        case 'mulled':
            return false; // Not applicable for swing doors
        case 'pool_screen':
        case 'roof_access':
            return false; // Not applicable for swing doors
        default:
            return false;
    }
}

// Specialty Door-specific field requirements
// UPDATED: 2025-10-10 - Removed hidden fields from validation
function isSpecialtyDoorFieldRequired(fieldName, lineItem) {
    // NOTE: material_type, frame_color, glass_make_up, glass_rating, and glass_color
    // are HIDDEN from the UI for Specialty Door, so they should NOT be required
    // fin_flange is HIDDEN for Specialty Door (line 22)
    // wocd is HIDDEN for Specialty Door (line 22)
    // Int Trim has asterisk for Specialty Door (line 1262)
    const specialtyDoorRequired = [
        'unit_type', 'int_trim', 'frame_depth'
    ];
    
    console.log(`[SPECIALTY DOOR VALIDATION] Checking field: ${fieldName}, Required: ${specialtyDoorRequired.includes(fieldName)}`);
    
    if (specialtyDoorRequired.includes(fieldName)) {
        return true;
    }
    
    // Conditional requirements for specialty doors
    switch (fieldName) {
        case 'cutdown_required':
            return false; // Not required for specialty doors
        case 'cutdown_height':
            // Only required if cutdown_required is 'Yes'
            return lineItem.cutdown_required === 'Yes';
        case 'grid_type':
            return false; // Optional checkbox - not required
        case 'grid_vertical_qty':
        case 'grid_horizontal_qty':
            // Handled by special either/or validation in validateLineItem
            return false;
        case 'rough_width':
        case 'rough_height':
            return false; // Never required for specialty doors
        case 'leg_height_initial':
            return false; // Not applicable for specialty doors
        case 'unit_type':
            return false; // Not applicable for specialty doors
        case 'size_code':
            return false; // Not applicable for specialty doors
        case 'mulled':
            return false; // Not applicable for specialty doors
        case 'pool_screen':
        case 'roof_access':
            return false; // Not applicable for specialty doors
        default:
            return false;
    }
}

// Function to validate a single line item
function validateLineItem(lineItem, index) {
    console.log(`Validating line item ${index + 1}:`, lineItem);
    const errors = [];
    const product_type = lineItem.product_type;
    
    // Get all possible fields for this product type
    const allFields = [
        'room', 'floor', 'quantity', 'size_code', 'width_initial', 'height_initial', 'rough_width', 'rough_height',
        'leg_height_initial', 'cutdown_required', 'cutdown_height', 'unit_type', 'material_type', 'frame_color',
        'glass_make_up', 'glass_rating', 'glass_color', 'privacy_glass', 'grid_type', 'grid_vertical_qty',
        'grid_horizontal_qty', 'hardware_finish', 'door_finish', 'bore_prep', 'track_depth', 'frame_depth',
        'swing_handing', 'wocd', 'mulled', 'fin_flange', 'int_trim', 'ext_trim', 'ext_casing_pattern', 'drywall',
        'stucco', 'lift_scaffold', 'pool_screen', 'roof_access', 'manufacturer', 'notes'
    ];
    
    allFields.forEach(fieldName => {
        if (isFieldRequired(fieldName, lineItem, product_type)) {
            const value = lineItem[fieldName];
            
            // Handle boolean fields (wocd, mulled, etc.) - 0, 1, '0', '1' are valid values
            const booleanFields = ['wocd', 'mulled', 'lift_scaffold', 'pool_screen', 'cutdown_required'];
            if (booleanFields.includes(fieldName)) {
                console.log(`Checking boolean field ${fieldName}: value = "${value}" (type: ${typeof value})`);

                // Special case: mulled must be checked (value = 1 or '1') when required
                if (fieldName === 'mulled') {
                    if (value !== 1 && value !== '1') {
                        console.log(`Validation error: ${fieldName} must be checked for ${product_type} line item ${index + 1} (quantity > 1)`);
                        errors.push(`${fieldName} must be checked for ${product_type} line item ${index + 1} when quantity is greater than 1`);
                        validationState.invalidFields.add(`line-item-${lineItem.id}-${fieldName}`);
                    }
                } else {
                    // For other boolean fields, check if value is null, undefined, empty string, or not a valid boolean value
                    if (value === null || value === undefined || value === '' ||
                        (value !== 0 && value !== 1 && value !== '0' && value !== '1')) {
                        console.log(`Validation error: ${fieldName} is empty for ${product_type} line item ${index + 1}`);
                        errors.push(`${fieldName} is required for ${product_type} line item ${index + 1}`);
                        validationState.invalidFields.add(`line-item-${lineItem.id}-${fieldName}`);
                    }
                }
            } else if (fieldName === 'swing_handing') {
                // Special validation for swing_handing - must be a valid option, not N/A, NULL, or empty
                const validOptions = ['LHIS', 'RHOS', 'LHOS', 'RHIS'];
                if (!value || value.toString().trim() === '' || value === 'N/A' || value === 'NULL' || !validOptions.includes(value)) {
                    console.log(`Validation error: ${fieldName} is invalid for ${product_type} line item ${index + 1}`);
                    errors.push(`${fieldName} is required for ${product_type} line item ${index + 1}`);
                    const fieldId = `line-item-${lineItem.id}-${fieldName}`;
                    validationState.invalidFields.add(fieldId);
                    console.log(`Added field to invalid fields: ${fieldId}`);
                }
            } else if (fieldName === 'leg_height_initial') {
                // Special handling for leg_height_initial: allow 0 when unit_type is 'Combination'
                // For other unit types (Shape, SH-Radius), 0 is not allowed
                if (lineItem.unit_type === 'Combination') {
                    // When Combination, 0 is a valid value, so only check for null/undefined/empty string
                    if (value === null || value === undefined || value.toString().trim() === '') {
                        console.log(`Validation error: ${fieldName} is empty for ${product_type} line item ${index + 1}`);
                        errors.push(`${fieldName} is required for ${product_type} line item ${index + 1}`);
                        const fieldId = `line-item-${lineItem.id}-${fieldName}`;
                        validationState.invalidFields.add(fieldId);
                        console.log(`Added field to invalid fields: ${fieldId}`);
                    }
                } else {
                    // For Shape and SH-Radius, 0 is not allowed (must be > 0)
                    if (!value || value.toString().trim() === '' || parseFloat(value) === 0) {
                        console.log(`Validation error: ${fieldName} must be greater than 0 for ${product_type} line item ${index + 1}`);
                        errors.push(`${fieldName} must be greater than 0 for ${product_type} line item ${index + 1}`);
                        const fieldId = `line-item-${lineItem.id}-${fieldName}`;
                        validationState.invalidFields.add(fieldId);
                        console.log(`Added field to invalid fields: ${fieldId}`);
                    }
                }
            } else {
                // Handle regular fields
                if (!value || value.toString().trim() === '') {
                    console.log(`Validation error: ${fieldName} is empty for ${product_type} line item ${index + 1}`);
                    errors.push(`${fieldName} is required for ${product_type} line item ${index + 1}`);
                    const fieldId = `line-item-${lineItem.id}-${fieldName}`;
                    validationState.invalidFields.add(fieldId);
                    console.log(`Added field to invalid fields: ${fieldId}`);
                }
            }
        }
    });
    
    // Special validation for grid quantities - either/or rule
    if (lineItem.grid_type && lineItem.grid_type !== 'None') {
        const hasVertical = lineItem.grid_vertical_qty && lineItem.grid_vertical_qty.toString().trim() !== '';
        const hasHorizontal = lineItem.grid_horizontal_qty && lineItem.grid_horizontal_qty.toString().trim() !== '';

        if (!hasVertical && !hasHorizontal) {
            errors.push(`At least one grid quantity (Vertical or Horizontal) is required when Grid Type is not 'None' for ${product_type} line item ${index + 1}`);
            validationState.invalidFields.add(`line-item-${lineItem.id}-grid_vertical_qty`);
            validationState.invalidFields.add(`line-item-${lineItem.id}-grid_horizontal_qty`);
        }
    }

    // Special validation for Notes when Mulled is checked (Windows only)
    const isMulled = (lineItem.mulled === '1' || lineItem.mulled === 1 || lineItem.mulled === true);
    if (isMulled && product_type === 'Windows') {
        const hasNotes = lineItem.notes && lineItem.notes.toString().trim() !== '';
        if (!hasNotes) {
            errors.push(`Line ${index + 1}: Notes are required when Mulled is checked`);
            validationState.invalidFields.add(`line-item-${lineItem.id}-notes`);
        }
    }

    return errors;
}

// Function to validate default questions
function validateDefaultQuestions(formData) {
    const errors = [];

    // Check that all 4 main product group questions are answered
    const productGroups = [
        { key: 'includes_windows', label: 'Contains Windows' },
        { key: 'includes_sgd', label: 'Contains Sliding Glass Doors' },
        { key: 'includes_swing_door', label: 'Contains Swing Doors' },
        { key: 'includes_spec_door', label: 'Contains Specialty Doors' }
    ];

    productGroups.forEach(group => {
        const value = formData[group.key]; // Defaults are at top level of formData
        if (value === null || value === undefined || value === '') {
            errors.push(`Please answer: "${group.label}"`);
        }

        // If answered "Yes", validate supporting questions for that product group
        if (value === 'yes' || value === true || value === 1 || value === '1') {
            const supportingErrors = validateSupportingQuestions(group.key, formData);
            errors.push(...supportingErrors);
        }
    });

    return errors;
}

// Function to validate supporting questions for a product group
function validateSupportingQuestions(productGroupKey, formData) {
    const errors = [];

    // Define supporting questions for each product group (all default questions)
    const supportingQuestions = {
        'includes_windows': [
            { key: 'window_same_material', label: 'Will all windows have the same material?' },
            { key: 'window_same_glass_rating', label: 'Will all windows use the same glass rating?' },
            { key: 'window_same_frame_color', label: 'Will all windows have the same frame color?' },
            { key: 'window_same_install_method', label: 'Will all windows use the same frame type?' },
            { key: 'window_same_glass_makeup', label: 'Will all windows have the same glass makeup?' },
            { key: 'window_same_glass_color', label: 'Will all windows have the same glass color?' },
            { key: 'window_same_privacy_glass', label: 'Will all windows have the same privacy glass?' },
            { key: 'window_same_tempered_glass', label: 'Will all windows have the same tempered glass?' }
        ],
        'includes_sgd': [
            { key: 'sgd_same_material', label: 'Will all sliding doors have the same material?' },
            { key: 'sgd_same_glass_rating', label: 'Will all sliding doors use the same glass rating?' },
            { key: 'sgd_same_frame_color', label: 'Will all sliding door frames have the same color?' },
            { key: 'sgd_same_hardware_finish', label: 'Will all sliding doors have the same hardware finish?' },
            { key: 'sgd_same_glass_makeup', label: 'Will all sliding doors have the same glass makeup?' },
            { key: 'sgd_same_glass_color', label: 'Will all sliding doors have the same glass color?' },
            { key: 'sgd_same_tempered_glass', label: 'Will all sliding doors have the same tempered glass?' }
        ],
        'includes_swing_door': [
            { key: 'swing_door_same_material', label: 'Will all swing doors have the same material?' },
            { key: 'swing_door_same_frame_color', label: 'Will all swing doors have the same frame color?' },
            { key: 'swing_door_same_glass_rating', label: 'Will all swing doors use the same glass rating?' },
            { key: 'swing_door_same_glass_makeup', label: 'Will all swing doors have the same glass makeup?' },
            { key: 'swing_door_same_glass_color', label: 'Will all swing doors have the same glass color?' },
            { key: 'swing_door_same_privacy_glass', label: 'Will all swing doors have the same privacy glass?' },
            { key: 'swing_door_same_hardware_finish', label: 'Will all swing doors have the same hardware finish?' },
            { key: 'swing_door_same_bore_prep', label: 'Will all swing doors have the same bore prep?' },
            { key: 'swing_door_same_prefinish', label: 'Will all swing doors have the same prefinish?' },
            { key: 'swing_door_same_tempered_glass', label: 'Will all swing doors have the same tempered glass?' }
        ],
        'includes_spec_door': [
            { key: 'spec_door_same_material', label: 'Will all specialty doors have the same material?' },
            { key: 'spec_door_same_frame_color', label: 'Will all specialty doors have the same frame color?' },
            { key: 'spec_door_same_glass_rating', label: 'Will all specialty doors use the same glass rating?' },
            { key: 'spec_door_same_glass_makeup', label: 'Will all specialty doors have the same glass makeup?' },
            { key: 'spec_door_same_glass_color', label: 'Will all specialty doors have the same glass color?' },
            { key: 'spec_door_same_privacy_glass', label: 'Will all specialty doors have the same privacy glass?' },
            { key: 'spec_door_same_hardware_finish', label: 'Will all specialty doors have the same hardware finish?' },
            { key: 'spec_door_same_tempered_glass', label: 'Will all specialty doors have the same tempered glass?' }
        ]
    };

    const questions = supportingQuestions[productGroupKey] || [];

    questions.forEach(question => {
        const value = formData[question.key]; // Defaults are at top level
        if (value === null || value === undefined || value === '') {
            errors.push(`Please answer: "${question.label}"`);
        }
        
        // If answered "Yes", require the corresponding default value field
        if (value === 'yes' || value === true || value === 1 || value === '1') {
            // Map toggle keys to their corresponding default value keys
            const defaultValueMap = {
                'window_same_material': 'default_window_same_material',
                'window_same_glass_rating': 'default_window_same_glass_rating',
                'window_same_frame_color': 'default_window_same_frame_color',
                'window_same_install_method': 'default_window_same_install_method',
                'window_same_glass_makeup': 'default_window_same_glass_makeup',
                'window_same_glass_color': 'default_window_same_glass_color',
                'window_same_privacy_glass': 'default_window_same_privacy_glass',
                'window_same_tempered_glass': 'default_window_same_tempered_glass',
                'sgd_same_material': 'default_sgd_same_material',
                'sgd_same_glass_rating': 'default_sgd_same_glass_rating',
                'sgd_same_frame_color': 'default_sgd_same_frame_color',
                'sgd_same_hardware_finish': 'default_sgd_same_hardware_finish',
                'sgd_same_glass_makeup': 'default_sgd_same_glass_makeup',
                'sgd_same_glass_color': 'default_sgd_same_glass_color',
                'sgd_same_tempered_glass': 'default_sgd_same_tempered_glass',
                'swing_door_same_material': 'default_swing_door_same_material',
                'swing_door_same_frame_color': 'default_swing_door_same_frame_color',
                'swing_door_same_glass_rating': 'default_swing_door_same_glass_rating',
                'swing_door_same_glass_makeup': 'default_swing_door_same_glass_makeup',
                'swing_door_same_glass_color': 'default_swing_door_same_glass_color',
                'swing_door_same_privacy_glass': 'default_swing_door_same_privacy_glass',
                'swing_door_same_hardware_finish': 'default_swing_door_same_hardware_finish',
                'swing_door_same_bore_prep': 'default_swing_door_same_bore_prep',
                'swing_door_same_prefinish': 'default_swing_door_same_prefinish',
                'swing_door_same_tempered_glass': 'default_swing_door_same_tempered_glass',
                'spec_door_same_material': 'default_spec_door_same_material',
                'spec_door_same_frame_color': 'default_spec_door_same_frame_color',
                'spec_door_same_glass_rating': 'default_spec_door_same_glass_rating',
                'spec_door_same_glass_makeup': 'default_spec_door_same_glass_makeup',
                'spec_door_same_glass_color': 'default_spec_door_same_glass_color',
                'spec_door_same_privacy_glass': 'default_spec_door_same_privacy_glass',
                'spec_door_same_hardware_finish': 'default_spec_door_same_hardware_finish',
                'spec_door_same_tempered_glass': 'default_spec_door_same_tempered_glass'
            };
            
            const defaultValueKey = defaultValueMap[question.key];
            if (defaultValueKey) {
                const defaultValue = formData[defaultValueKey];
                if (!defaultValue || defaultValue === '' || defaultValue === null || defaultValue === undefined) {
                    // Extract the field name from the label for a better error message
                    const fieldName = question.label.replace('Will all ', '').replace('?', '').toLowerCase();
                    errors.push(`Default value is required when "${question.label}" is answered "Yes". Please set a default ${fieldName}.`);
                }
            }
        }
    });

    return errors;
}

// Function to validate all form data
function validateFormData(formData) {
    console.log('🔍🔍🔍 VALIDATION DEBUG - START 🔍🔍🔍');
    console.log('Full formData object:', formData);
    console.log('Total line items:', formData.line_items?.length);

    // Show line 6 specifically for debugging
    if (formData.line_items && formData.line_items.length > 0) {
        const line6 = formData.line_items.find(item => item.line_item_number === 6);
        if (line6) {
            console.log('🔍 LINE 6 DATA:', {
                line_item_number: line6.line_item_number,
                product_type: line6.product_type,
                room: line6.room,
                fin_flange: line6.fin_flange,
                mulled: line6.mulled,
                notes: line6.notes,
                quantity: line6.quantity,
                grid_type: line6.grid_type,
                privacy_glass: line6.privacy_glass
            });
        }
    }

    const errors = [];

    // Validate default questions (product groups and supporting questions)
    const defaultErrors = validateDefaultQuestions(formData);
    errors.push(...defaultErrors);

    // Validate at least one line item exists overall
    if (formData.line_items.length === 0) {
        errors.push('At least one line item is required.');
    }

    // Validate that each "Yes" product group has at least one line item
    const productGroupMapping = {
        'includes_windows': 'Windows',
        'includes_sgd': 'Sliding Glass Door',
        'includes_swing_door': 'Swing Door',
        'includes_spec_door': 'Specialty Door'
    };

    Object.entries(productGroupMapping).forEach(([defaultKey, productType]) => {
        const value = formData[defaultKey]; // Defaults are at top level
        // Check if user answered "Yes" to this product group
        if (value === 'yes' || value === true || value === 1 || value === '1') {
            // Count line items of this product type
            const matchingItems = formData.line_items.filter(item => item.product_type === productType);
            if (matchingItems.length === 0) {
                errors.push(`At least one ${productType} line item is required (you answered "Yes" to this product group)`);
            }
        }
    });

    // Validate line items with contextual validation
    for (let i = 0; i < formData.line_items.length; i++) {
        const item = formData.line_items[i];
        const lineItemErrors = validateLineItem(item, i);
        errors.push(...lineItemErrors);
    }

    return errors;
}

// Styling functions
function applyValidationStyling() {
    console.log('Applying validation styling to fields:', Array.from(validationState.invalidFields));
    validationState.invalidFields.forEach(fieldId => {
        const field = document.querySelector(`[data-field-id="${fieldId}"]`);
        console.log(`Looking for field with data-field-id="${fieldId}":`, field);
        if (field) {
            Object.assign(field.style, VALIDATION_STYLES.error);
            console.log(`Applied error styling to field: ${fieldId}`);
        } else {
            console.log(`Field not found: ${fieldId}`);
        }
    });
}

function clearValidationStyling() {
    // Clear all validation styling
    document.querySelectorAll('[data-field-id]').forEach(field => {
        Object.assign(field.style, VALIDATION_STYLES.default);
    });
    validationState.invalidFields.clear();
}

// Function to clear validation styling for a specific field when it's updated
function clearFieldValidation(fieldId) {
    validationState.invalidFields.delete(fieldId);
    const field = document.querySelector(`[data-field-id="${fieldId}"]`);
    if (field) {
        Object.assign(field.style, VALIDATION_STYLES.default);
    }
}

// Function to set validation state when submit is attempted
function setValidationAttempted() {
    validationState.hasAttemptedSubmit = true;
    validationState.invalidFields.clear();
}

// Export functions for use in other modules
window.clearFieldValidation = clearFieldValidation;
window.validationState = validationState;
window.validateFormData = validateFormData;
window.applyValidationStyling = applyValidationStyling;
window.clearValidationStyling = clearValidationStyling;
window.setValidationAttempted = setValidationAttempted; 