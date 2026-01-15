/**
 * Line Items JavaScript
 * Handles line item rendering, updates, and table management
 */

// Configuration for field visibility by product type
const FIELD_VISIBILITY = {
    'Windows': {
                visible: ['room', 'floor', 'quantity', 'width_initial', 'height_initial',  'leg_height_initial', 'unit_type', 'material_type', 'frame_color', 'glass_make_up', 'glass_rating', 'glass_color', 'privacy_glass', 'tempered_glass', 'grid_type', 'grid_vertical_qty', 'grid_horizontal_qty', 'wocd', 'mulled', 'fin_flange', 'ext_trim',  'stucco',  'notes'],
        hidden: ['rough_width', 'rough_height', 'manufacturer', 'int_trim', 'drywall', 'lift_scaffold', 'pool_screen', 'roof_access']
    },
    'Sliding Glass Door': {
        visible: ['room', 'floor', 'quantity', 'size_code', 'width_initial', 'height_initial', 'material_type', 'frame_color', 'track_depth', 'glass_make_up', 'glass_rating', 'glass_color', 'privacy_glass', 'tempered_glass', 'grid_type', 'grid_vertical_qty', 'grid_horizontal_qty',  'unit_type', 'fin_flange', 'int_trim', 'ext_trim', 'stucco', 'notes'],
        hidden: ['mulled', 'rough_width', 'rough_height', 'manufacturer', 'lift_scaffold', 'pool_screen', 'roof_access', 'hardware_finish', 'door_finish', 'drywall', 'frame_depth', 'wocd', 'cutdown_required', 'cutdown_height']
    },
    'Swing Door': {
        visible: ['room', 'floor', 'quantity', 'width_initial', 'height_initial', 'material_type', 'frame_color', 'frame_depth', 'glass_make_up', 'glass_rating', 'glass_color', 'decorative_glass', 'privacy_glass', 'tempered_glass', 'grid_type', 'grid_vertical_qty', 'grid_horizontal_qty', 'hardware_finish', 'door_finish', 'bore_prep', 'swing_handing', 'unit_type', 'int_trim', 'int_casing_pattern', 'ext_trim', 'stucco', 'notes'],
        hidden: ['mulled', 'pool_screen', 'roof_access', 'wocd', 'manufacturer', 'fin_flange', 'lift_scaffold', 'ext_casing_pattern', 'rough_width', 'rough_height', 'cutdown_required', 'cutdown_height', 'drywall', 'track_depth']
    },
    'Specialty Door': {
        visible: ['room', 'floor', 'quantity', 'width_initial', 'height_initial', 'material_type', 'frame_color', 'frame_depth', 'glass_make_up', 'glass_rating', 'glass_color', 'privacy_glass', 'tempered_glass', 'grid_type', 'grid_vertical_qty', 'grid_horizontal_qty', 'hardware_finish', 'door_finish', 'unit_type', 'int_trim', 'int_casing_pattern', 'ext_trim', 'stucco',  'notes'],
        hidden: ['mulled', 'pool_screen', 'roof_access', 'lift_scaffold', 'manufacturer', 'bore_prep', 'wocd', 'cutdown_required', 'cutdown_height', 'rough_width', 'rough_height', 'fin_flange', 'ext_casing_pattern', 'drywall', 'track_depth']
    }
};

// Function to check if a field should be visible for a product type
function isFieldVisible(fieldName, product_type) {
    const config = FIELD_VISIBILITY[product_type];
    if (!config) return true; // Default to visible if no config found
    
    return config.visible.includes(fieldName) && !config.hidden.includes(fieldName);
}

// Initialize global variables
let lineItems = [];
let accordionPanels = [];
let lineItemCounter = 0;

// Export lineItems globally for form validation
window.lineItems = lineItems;
window.accordionPanels = accordionPanels;
window.lineItemCounter = lineItemCounter;
window.isFieldVisible = isFieldVisible;

// Helper function to add data-field-id attributes to form elements
function addFieldIdAttributes(html, lineItemId) {
    // Add data-field-id to all input, select, and textarea elements
    return html.replace(
        /(onchange="updateLineItem\([^)]+\))/g,
        `$1" data-field-id="line-item-${lineItemId}-$2`
    ).replace(
        /<input([^>]*?)onchange="updateLineItem\([^,]+,\s*'([^']+)'/g,
        '<input$1onchange="updateLineItem(${lineItemId}, \'$2\'" data-field-id="line-item-${lineItemId}-$2"'
    ).replace(
        /<select([^>]*?)onchange="updateLineItem\([^,]+,\s*'([^']+)'/g,
        '<select$1onchange="updateLineItem(${lineItemId}, \'$2\'" data-field-id="line-item-${lineItemId}-$2"'
    ).replace(
        /<textarea([^>]*?)onchange="updateLineItem\([^,]+,\s*'([^']+)'/g,
        '<textarea$1onchange="updateLineItem(${lineItemId}, \'$2\'" data-field-id="line-item-${lineItemId}-$2"'
    );
}

// Function to get default values for a product type
function getDefaultValues(product_type) {
    const defaults = {};
    
    // Get default values from the form based on product type
    if (product_type === 'Windows') {
        // Check if window defaults are enabled
        const windowsToggle = document.querySelector('[data-target="containsWindows"].active');
        if (windowsToggle && windowsToggle.getAttribute('data-value') === 'yes') {
            // Window material
            const windowMaterialToggle = document.querySelector('[data-target="windowType"].active');
            if (windowMaterialToggle && windowMaterialToggle.getAttribute('data-value') === 'yes') {
                const materialDropdown = document.getElementById('defaultWindowType');
                if (materialDropdown && materialDropdown.value) {
                    defaults.material_type = materialDropdown.value;
                }
            }
            
            // Window glass rating
            const windowGlassToggle = document.querySelector('[data-target="windowGlass"].active');
            if (windowGlassToggle && windowGlassToggle.getAttribute('data-value') === 'yes') {
                const glassDropdown = document.getElementById('defaultWindowGlass');
                if (glassDropdown && glassDropdown.value) {
                    defaults.glass_rating = glassDropdown.value;
                }
            }
            
            // Window frame color
            const windowColorToggle = document.querySelector('[data-target="windowColor"].active');
            if (windowColorToggle && windowColorToggle.getAttribute('data-value') === 'yes') {
                const colorDropdown = document.getElementById('defaultWindowColor');
                if (colorDropdown && colorDropdown.value) {
                    defaults.frame_color = colorDropdown.value;
                }
            }
            
            // Window installation method
            const windowInstallToggle = document.querySelector('[data-target="windowInstallation"].active');
            if (windowInstallToggle && windowInstallToggle.getAttribute('data-value') === 'yes') {
                const installDropdown = document.getElementById('defaultWindowInstallation');
                if (installDropdown && installDropdown.value) {
                    defaults.fin_flange = installDropdown.value;
                }
            }
            
            // Window glass make-up
            const windowGlassMakeUpToggle = document.querySelector('[data-target="windowGlassMakeUp"].active');
            if (windowGlassMakeUpToggle && windowGlassMakeUpToggle.getAttribute('data-value') === 'yes') {
                const glassMakeUpDropdown = document.getElementById('defaultWindowGlassMakeUp');
                if (glassMakeUpDropdown && glassMakeUpDropdown.value) {
                    defaults.glass_make_up = glassMakeUpDropdown.value;
                }
            }
            
            // Window glass color
            const windowGlassColorToggle = document.querySelector('[data-target="windowGlassColor"].active');
            if (windowGlassColorToggle && windowGlassColorToggle.getAttribute('data-value') === 'yes') {
                const glassColorDropdown = document.getElementById('defaultWindowGlassColor');
                if (glassColorDropdown && glassColorDropdown.value) {
                    defaults.glass_color = glassColorDropdown.value;
                }
            }
            
            // Window privacy glass
            const windowPrivacyGlassToggle = document.querySelector('[data-target="windowPrivacyGlass"].active');
            if (windowPrivacyGlassToggle && windowPrivacyGlassToggle.getAttribute('data-value') === 'yes') {
                const privacyGlassDropdown = document.getElementById('defaultWindowPrivacyGlass');
                if (privacyGlassDropdown && privacyGlassDropdown.value) {
                    defaults.privacy_glass = privacyGlassDropdown.value;
                }
            }
            
            // Window tempered glass
            const windowTemperedGlassToggle = document.querySelector('[data-target="windowTemperedGlass"].active');
            if (windowTemperedGlassToggle && windowTemperedGlassToggle.getAttribute('data-value') === 'yes') {
                const temperedGlassDropdown = document.getElementById('defaultWindowTemperedGlass');
                if (temperedGlassDropdown && temperedGlassDropdown.value) {
                    defaults.tempered_glass = temperedGlassDropdown.value;
                }
            }
        }
    } else if (product_type === 'Sliding Glass Door') {
        // Check if sliding door defaults are enabled
        const slidingDoorToggle = document.querySelector('[data-target="containsSlidingDoors"].active');
        if (slidingDoorToggle && slidingDoorToggle.getAttribute('data-value') === 'yes') {
            // Door material
            const doorMaterialToggle = document.querySelector('[data-target="doorType"].active');
            if (doorMaterialToggle && doorMaterialToggle.getAttribute('data-value') === 'yes') {
                const materialDropdown = document.getElementById('defaultDoorType');
                if (materialDropdown && materialDropdown.value) {
                    defaults.material_type = materialDropdown.value;
                }
            }
            
            // Door glass rating
            const doorGlassToggle = document.querySelector('[data-target="doorGlass"].active');
            if (doorGlassToggle && doorGlassToggle.getAttribute('data-value') === 'yes') {
                const glassDropdown = document.getElementById('defaultDoorGlass');
                if (glassDropdown && glassDropdown.value) {
                    defaults.glass_rating = glassDropdown.value;
                }
            }
            
            // Door hardware finish
            const doorHardwareToggle = document.querySelector('[data-target="doorHardware"].active');
            if (doorHardwareToggle && doorHardwareToggle.getAttribute('data-value') === 'yes') {
                const hardwareDropdown = document.getElementById('defaultDoorHardware');
                if (hardwareDropdown && hardwareDropdown.value) {
                    defaults.hardware_finish = hardwareDropdown.value;
                }
            }
            
            // Door frame color
            const doorColorToggle = document.querySelector('[data-target="doorFrameColor"].active');
            if (doorColorToggle && doorColorToggle.getAttribute('data-value') === 'yes') {
                const colorDropdown = document.getElementById('defaultDoorFrameColor');
                if (colorDropdown && colorDropdown.value) {
                    defaults.frame_color = colorDropdown.value;
                }
            }
            
            // Sliding Glass Door glass make-up
            const doorGlassMakeUpToggle = document.querySelector('[data-target="doorGlassMakeUp"].active');
            if (doorGlassMakeUpToggle && doorGlassMakeUpToggle.getAttribute('data-value') === 'yes') {
                const glassMakeUpDropdown = document.getElementById('defaultDoorGlassMakeUp');
                if (glassMakeUpDropdown && glassMakeUpDropdown.value) {
                    defaults.glass_make_up = glassMakeUpDropdown.value;
                }
            }
            
            // Sliding Glass Door glass color
            const doorGlassColorToggle = document.querySelector('[data-target="doorGlassColor"].active');
            if (doorGlassColorToggle && doorGlassColorToggle.getAttribute('data-value') === 'yes') {
                const glassColorDropdown = document.getElementById('defaultDoorGlassColor');
                if (glassColorDropdown && glassColorDropdown.value) {
                    defaults.glass_color = glassColorDropdown.value;
                }
            }
            
            // Sliding Glass Door tempered glass
            const doorTemperedGlassToggle = document.querySelector('[data-target="doorTemperedGlass"].active');
            if (doorTemperedGlassToggle && doorTemperedGlassToggle.getAttribute('data-value') === 'yes') {
                const temperedGlassDropdown = document.getElementById('defaultDoorTemperedGlass');
                if (temperedGlassDropdown && temperedGlassDropdown.value) {
                    defaults.tempered_glass = temperedGlassDropdown.value;
                }
            }
        }
    } else if (product_type === 'Swing Door') {
        // Check if swing door defaults are enabled
        const swingDoorToggle = document.querySelector('[data-target="containsSwingDoors"].active');
        if (swingDoorToggle && swingDoorToggle.getAttribute('data-value') === 'yes') {
            // Swing door prefinish
            const swingDoorPrefinishedToggle = document.querySelector('[data-target="swingDoorPrefinished"].active');
            if (swingDoorPrefinishedToggle && swingDoorPrefinishedToggle.getAttribute('data-value') === 'yes') {
                const prefinishedDropdown = document.getElementById('defaultSwingDoorPrefinished');
                if (prefinishedDropdown && prefinishedDropdown.value) {
                    defaults.door_finish = prefinishedDropdown.value;
                }
            }

            // Swing door hardware finish
            const swingDoorHardwareToggle = document.querySelector('[data-target="swingDoorHardware"].active');
            if (swingDoorHardwareToggle && swingDoorHardwareToggle.getAttribute('data-value') === 'yes') {
                const hardwareDropdown = document.getElementById('defaultSwingDoorHardware');
                if (hardwareDropdown && hardwareDropdown.value) {
                    defaults.hardware_finish = hardwareDropdown.value;
                }
            }

            // Swing door material
            const swingDoorMaterialToggle = document.querySelector('[data-target="swingDoorMaterial"].active');
            if (swingDoorMaterialToggle && swingDoorMaterialToggle.getAttribute('data-value') === 'yes') {
                const materialDropdown = document.getElementById('defaultSwingDoorMaterial');
                if (materialDropdown && materialDropdown.value) {
                    defaults.material_type = materialDropdown.value;
                }
            }
            
            // Swing door frame color
            const swingDoorFrameColorToggle = document.querySelector('[data-target="swingDoorFrameColor"].active');
            if (swingDoorFrameColorToggle && swingDoorFrameColorToggle.getAttribute('data-value') === 'yes') {
                const frameColorDropdown = document.getElementById('defaultSwingDoorFrameColor');
                if (frameColorDropdown && frameColorDropdown.value) {
                    defaults.frame_color = frameColorDropdown.value;
                }
            }
            
            // Swing door glass rating
            const swingDoorGlassRatingToggle = document.querySelector('[data-target="swingDoorGlassRating"].active');
            if (swingDoorGlassRatingToggle && swingDoorGlassRatingToggle.getAttribute('data-value') === 'yes') {
                const glassRatingDropdown = document.getElementById('defaultSwingDoorGlassRating');
                if (glassRatingDropdown && glassRatingDropdown.value) {
                    defaults.glass_rating = glassRatingDropdown.value;
                }
            }
            
            // Swing door glass make-up
            const swingDoorGlassMakeUpToggle = document.querySelector('[data-target="swingDoorGlassMakeUp"].active');
            if (swingDoorGlassMakeUpToggle && swingDoorGlassMakeUpToggle.getAttribute('data-value') === 'yes') {
                const glassMakeUpDropdown = document.getElementById('defaultSwingDoorGlassMakeUp');
                if (glassMakeUpDropdown && glassMakeUpDropdown.value) {
                    defaults.glass_make_up = glassMakeUpDropdown.value;
                }
            }
            
            // Swing door glass color
            const swingDoorGlassColorToggle = document.querySelector('[data-target="swingDoorGlassColor"].active');
            if (swingDoorGlassColorToggle && swingDoorGlassColorToggle.getAttribute('data-value') === 'yes') {
                const glassColorDropdown = document.getElementById('defaultSwingDoorGlassColor');
                if (glassColorDropdown && glassColorDropdown.value) {
                    defaults.glass_color = glassColorDropdown.value;
                }
            }
            
            // Swing door privacy glass
            const swingDoorPrivacyGlassToggle = document.querySelector('[data-target="swingDoorPrivacyGlass"].active');
            if (swingDoorPrivacyGlassToggle && swingDoorPrivacyGlassToggle.getAttribute('data-value') === 'yes') {
                const privacyGlassDropdown = document.getElementById('defaultSwingDoorPrivacyGlass');
                if (privacyGlassDropdown && privacyGlassDropdown.value) {
                    defaults.privacy_glass = privacyGlassDropdown.value;
                }
            }
            
            // Swing door tempered glass
            const swingDoorTemperedGlassToggle = document.querySelector('[data-target="swingDoorTemperedGlass"].active');
            if (swingDoorTemperedGlassToggle && swingDoorTemperedGlassToggle.getAttribute('data-value') === 'yes') {
                const temperedGlassDropdown = document.getElementById('defaultSwingDoorTemperedGlass');
                if (temperedGlassDropdown && temperedGlassDropdown.value) {
                    defaults.tempered_glass = temperedGlassDropdown.value;
                }
            }
            
            // Swing door bore prep
            const swingDoorBorePrepToggle = document.querySelector('[data-target="swingDoorBorePrep"].active');
            if (swingDoorBorePrepToggle && swingDoorBorePrepToggle.getAttribute('data-value') === 'yes') {
                const borePrepDropdown = document.getElementById('defaultSwingDoorBorePrep');
                if (borePrepDropdown && borePrepDropdown.value) {
                    defaults.bore_prep = borePrepDropdown.value;
                }
            }
        }
    } else if (product_type === 'Specialty Door') {
        // Check if specialty door defaults are enabled
        const specialtyDoorToggle = document.querySelector('[data-target="containsSpecialtyDoors"].active');
        if (specialtyDoorToggle && specialtyDoorToggle.getAttribute('data-value') === 'yes') {
            // Specialty door prefinish
            const specialtyDoorPrefinishedToggle = document.querySelector('[data-target="specialtyDoorPrefinished"].active');
            if (specialtyDoorPrefinishedToggle && specialtyDoorPrefinishedToggle.getAttribute('data-value') === 'yes') {
                const prefinishedDropdown = document.getElementById('defaultSpecialtyDoorPrefinished');
                if (prefinishedDropdown && prefinishedDropdown.value) {
                    defaults.door_finish = prefinishedDropdown.value;
                }
            }
            
            // Specialty door hardware finish
            const specialtyDoorHardwareToggle = document.querySelector('[data-target="specialtyDoorHardware"].active');
            if (specialtyDoorHardwareToggle && specialtyDoorHardwareToggle.getAttribute('data-value') === 'yes') {
                const hardwareDropdown = document.getElementById('defaultSpecialtyDoorHardware');
                if (hardwareDropdown && hardwareDropdown.value) {
                    defaults.hardware_finish = hardwareDropdown.value;
                }
            }
            
            // Specialty door material
            const specialtyDoorMaterialToggle = document.querySelector('[data-target="specialtyDoorMaterial"].active');
            if (specialtyDoorMaterialToggle && specialtyDoorMaterialToggle.getAttribute('data-value') === 'yes') {
                const materialDropdown = document.getElementById('defaultSpecialtyDoorMaterial');
                if (materialDropdown && materialDropdown.value) {
                    defaults.material_type = materialDropdown.value;
                }
            }
            
            // Specialty door frame color
            const specialtyDoorFrameColorToggle = document.querySelector('[data-target="specialtyDoorFrameColor"].active');
            if (specialtyDoorFrameColorToggle && specialtyDoorFrameColorToggle.getAttribute('data-value') === 'yes') {
                const frameColorDropdown = document.getElementById('defaultSpecialtyDoorFrameColor');
                if (frameColorDropdown && frameColorDropdown.value) {
                    defaults.frame_color = frameColorDropdown.value;
                }
            }
            
            // Specialty door glass rating
            const specialtyDoorGlassRatingToggle = document.querySelector('[data-target="specialtyDoorGlassRating"].active');
            if (specialtyDoorGlassRatingToggle && specialtyDoorGlassRatingToggle.getAttribute('data-value') === 'yes') {
                const glassRatingDropdown = document.getElementById('defaultSpecialtyDoorGlassRating');
                if (glassRatingDropdown && glassRatingDropdown.value) {
                    defaults.glass_rating = glassRatingDropdown.value;
                }
            }
            
            // Specialty door glass make-up
            const specialtyDoorGlassMakeUpToggle = document.querySelector('[data-target="specialtyDoorGlassMakeUp"].active');
            if (specialtyDoorGlassMakeUpToggle && specialtyDoorGlassMakeUpToggle.getAttribute('data-value') === 'yes') {
                const glassMakeUpDropdown = document.getElementById('defaultSpecialtyDoorGlassMakeUp');
                if (glassMakeUpDropdown && glassMakeUpDropdown.value) {
                    defaults.glass_make_up = glassMakeUpDropdown.value;
                }
            }
            
            // Specialty door glass color
            const specialtyDoorGlassColorToggle = document.querySelector('[data-target="specialtyDoorGlassColor"].active');
            if (specialtyDoorGlassColorToggle && specialtyDoorGlassColorToggle.getAttribute('data-value') === 'yes') {
                const glassColorDropdown = document.getElementById('defaultSpecialtyDoorGlassColor');
                if (glassColorDropdown && glassColorDropdown.value) {
                    defaults.glass_color = glassColorDropdown.value;
                }
            }
            
            // Specialty door privacy glass
            const specialtyDoorPrivacyGlassToggle = document.querySelector('[data-target="specialtyDoorPrivacyGlass"].active');
            if (specialtyDoorPrivacyGlassToggle && specialtyDoorPrivacyGlassToggle.getAttribute('data-value') === 'yes') {
                const privacyGlassDropdown = document.getElementById('defaultSpecialtyDoorPrivacyGlass');
                if (privacyGlassDropdown && privacyGlassDropdown.value) {
                    defaults.privacy_glass = privacyGlassDropdown.value;
                }
            }
            
            // Specialty door tempered glass
            const specialtyDoorTemperedGlassToggle = document.querySelector('[data-target="specialtyDoorTemperedGlass"].active');
            if (specialtyDoorTemperedGlassToggle && specialtyDoorTemperedGlassToggle.getAttribute('data-value') === 'yes') {
                const temperedGlassDropdown = document.getElementById('defaultSpecialtyDoorTemperedGlass');
                if (temperedGlassDropdown && temperedGlassDropdown.value) {
                    defaults.tempered_glass = temperedGlassDropdown.value;
                }
            }
            
            // Specialty door bore prep
            const specialtyDoorBorePrepToggle = document.querySelector('[data-target="specialtyDoorBorePrep"].active');
            if (specialtyDoorBorePrepToggle && specialtyDoorBorePrepToggle.getAttribute('data-value') === 'yes') {
                const borePrepDropdown = document.getElementById('defaultSpecialtyDoorBorePrep');
                if (borePrepDropdown && borePrepDropdown.value) {
                    defaults.bore_prep = borePrepDropdown.value;
                }
            }
        }
    }

    return defaults;
}

// Function to check if a value came from defaults
function isDefaultValue(fieldName, value, product_type) {
    const defaults = getDefaultValues(product_type);
    return defaults[fieldName] === value;
}

// Size code mapping for sliding glass doors
const SIZE_CODE_MAP = {
    // 2'0" width options
    '2068': { width: 24, height: 80 },
    '2070': { width: 24, height: 84 },
    '2080': { width: 24, height: 96 },
    // 2'4" width options
    '2468': { width: 28, height: 80 },
    '2470': { width: 28, height: 84 },
    '2480': { width: 28, height: 96 },
    // 2'6" width options
    '2668': { width: 30, height: 80 },
    '2670': { width: 30, height: 84 },
    '2680': { width: 30, height: 96 },
    // 2'8" width options
    '2868': { width: 32, height: 80 },
    '2870': { width: 32, height: 84 },
    '2880': { width: 32, height: 96 },
    // 2'10" width options
    '2A68': { width: 34, height: 80 },
    '2A70': { width: 34, height: 84 },
    '2A80': { width: 34, height: 96 },
    // 3'0" width options
    '3068': { width: 36, height: 80 },
    '3070': { width: 36, height: 84 },
    '3080': { width: 36, height: 96 },
    // 3'6" width options
    '3668': { width: 42, height: 80 },
    '3670': { width: 42, height: 84 },
    '3680': { width: 42, height: 96 },
    // 4'0" width options
    '4068': { width: 48, height: 80 },
    '4070': { width: 48, height: 84 },
    '4080': { width: 48, height: 96 }
};

// Function to get size code options
function getSizeCodeOptions(selectedCode = '') {
    let optionsHTML = '<option value="">Select Size Code</option>';
    Object.keys(SIZE_CODE_MAP).forEach(code => {
        const size = SIZE_CODE_MAP[code];
        const isSelected = selectedCode === code ? 'selected' : '';
        optionsHTML += `<option value="${code}" ${isSelected}>${code} (${size.width}" × ${size.height}")</option>`;
    });
    return optionsHTML;
}

// Function to handle default value override confirmation
async function confirmDefaultOverride(fieldName, newValue, lineItemId, product_type) {
    const lineItem = lineItems.find(item => item.id === lineItemId);
    if (!lineItem) return;

    // Skip default value check for fields that don't have defaults
    const fieldsWithoutDefaults = ['size_code', 'room', 'floor', 'quantity', 'width_initial', 'height_initial', 'swing_handing', 'unit_type', 'oriel_sash'];
    if (fieldsWithoutDefaults.includes(fieldName)) {
        return true;
    }

    const defaults = getDefaultValues(product_type);
    const oldValue = lineItem[fieldName];

    // If the old value was from defaults and we're changing it
    if (defaults[fieldName] === oldValue && oldValue !== newValue) {
        const confirmed = await showDefaultChangeModal(`This value was set from your project defaults. Change it anyway?`);
        if (!confirmed) {
            // Revert the change
            const element = document.querySelector(`[onchange*="updateLineItem(${lineItemId}, '${fieldName}'"]`);
            if (element) {
                element.value = oldValue;
            }
            return false;
        }
    }

    return true;
}

// Function to get frame color options based on material type
function getFrameColorOptions(materialType, selectedColor = '') {
    let options = [];
    
    if (materialType === 'Vinyl') {
        options = ['White', 'Tan', 'Bronze', 'Black', 'Black/White', 'Bronze/White'];
    } else if (materialType === 'Aluminum') {
        options = ['White', 'Tan', 'Bronze', 'Black', 'Anodized'];
    } else if (materialType === 'Composite') {
        options = ['White', 'Tan', 'Bronze', 'Black'];
    } else {
        // Default options if material type is not set - show all options
        options = ['White', 'Tan', 'Bronze', 'Black', 'Black/White', 'Bronze/White', 'Anodized'];
    }
    
    let optionsHTML = '';
    options.forEach(color => {
        const isSelected = selectedColor === color;
        optionsHTML += `<option value="${color}" ${isSelected ? 'selected' : ''}>${color}</option>`;
    });
    
    return optionsHTML;
}

// Function to get material options based on product type and user selections
function getMaterialOptions(lineItem, product_type) {
    // Always show all available materials for the product type
    let materials = [];
    
    if (product_type === 'Windows') {
        materials = ['Vinyl', 'Aluminum'];
    } else {
        materials = ['Vinyl', 'Aluminum'];
    }
    
    console.log('getMaterialOptions called with:', { lineItem, product_type, materials });
    console.log('Current material_type:', lineItem.material_type);
    
    // Generate HTML options
    let optionsHTML = '';
    materials.forEach(material => {
        const isSelected = lineItem.material_type === material;
        console.log(`Material ${material}: isSelected = ${isSelected}`);
        optionsHTML += `<option value="${material}" ${isSelected ? 'selected' : ''}>${material}</option>`;
    });
    
    console.log('Generated options HTML:', optionsHTML);
    return optionsHTML;
}

// Function to get glass make-up options based on glass rating
function getGlassMakeUpOptions(glassRating, selectedMakeUp) {
    let options = [];

    if (glassRating === 'Impact') {
        // Impact-rated glass options - MUST be laminated
        options = [
            'Insulated Lami',
            'Lami'
        ];
    } else if (glassRating === 'Non-Impact') {
        // Non-impact glass options
        options = [
            'Insulated Pane',
            'Pane Only'
        ];
    } else {
        // Default options when no rating is selected
        options = [
            'Insulated Pane',
            'Pane Only',
            'Insulated Lami',
            'Lami'
        ];
    }
    
    // Generate HTML options
    let optionsHTML = '';
    options.forEach(option => {
        const isSelected = selectedMakeUp === option;
        optionsHTML += `<option value="${option}" ${isSelected ? 'selected' : ''}>${option}</option>`;
    });
    
    return optionsHTML;
}

// Function to update glass rating and refresh glass make-up dropdown
function updateGlassRatingAndMakeUp(lineItemId, newRating) {
    // First update the line item
    updateLineItem(lineItemId, 'glass_rating', newRating);
    
    // Then update the glass make-up dropdown
    const lineItem = lineItems.find(item => item.id === lineItemId);
    if (!lineItem) return;
    
    // Find the glass make-up dropdown
    const makeUpSelect = document.querySelector(`select[data-field-id="line-item-${lineItemId}-glass_make_up"]`);
    if (!makeUpSelect) return;
    
    // Get current selection
    const currentSelection = makeUpSelect.value;
    
    // Update options based on new rating
    const newOptions = getGlassMakeUpOptions(newRating, currentSelection);
    makeUpSelect.innerHTML = `<option value="">Select Glass Make-Up</option>${newOptions}`;
    
    // If current selection is no longer valid, clear it
    const validOptions = getGlassMakeUpOptions(newRating, '').match(/value="([^"]+)"/g).map(match => match.match(/value="([^"]+)"/)[1]);
    if (currentSelection && !validOptions.includes(currentSelection)) {
        makeUpSelect.value = '';
        updateLineItem(lineItemId, 'glass_make_up', '');
    } else if (currentSelection) {
        makeUpSelect.value = currentSelection;
    }
    
    // Update the review table
    updateReviewTable();
}

// Function to update material dropdowns in existing line items
function updateMaterialDropdowns() {
    console.log('Updating material dropdowns and frame color options in existing line items');
    
    accordionPanels.forEach(panel => {
        const lineItem = lineItems.find(item => item.id === panel.lineItemId);
        if (!lineItem) return;
        
        // Find the material dropdown in this accordion panel
        const accordionDiv = document.getElementById(panel.id);
        if (!accordionDiv) return;
        
        const materialSelect = accordionDiv.querySelector('select[onchange*="material_type"]');
        if (!materialSelect) return;
        
        // Get current selection
        const currentSelection = materialSelect.value;
        
        // Update material options (all options are always available now)
        const newOptions = getMaterialOptions(lineItem, panel.product_type);
        materialSelect.innerHTML = `<option value="">Select Material Type</option>${newOptions}`;
        
        // Preserve the current selection
        if (currentSelection) {
            materialSelect.value = currentSelection;
        }
        
        // Also update frame color options based on current material type
        const frameColorSelect = accordionDiv.querySelector('select[onchange*="frame_color"]');
        if (frameColorSelect) {
            const currentFrameColor = lineItem.frame_color;
            
            // Clear current options
            frameColorSelect.innerHTML = '<option value="">Select Frame Color</option>';
            
            // Add new options based on current material type
            const newFrameColorOptions = getFrameColorOptions(currentSelection, currentFrameColor);
            frameColorSelect.innerHTML += newFrameColorOptions;
            
            // If the current frame color is not valid for the current material type, clear it
            if (currentSelection) {
                const validColors = getFrameColorOptions(currentSelection).match(/value="([^"]+)"/g);
                if (validColors) {
                    const validColorValues = validColors.map(match => match.match(/value="([^"]+)"/)[1]);
                    if (currentFrameColor && !validColorValues.includes(currentFrameColor)) {
                        console.log('Current frame color', currentFrameColor, 'is not valid for material type', currentSelection, '- clearing it');
                        updateLineItem(lineItem.id, 'frame_color', '');
                        frameColorSelect.value = '';
                    }
                }
            }
        }
    });
    
    // Update the review table
    updateReviewTable();
}

async function updateLineItem(id, field, value) {
    const item = window.lineItems.find(item => item.id === id);
    if (item) {
        // Find the product type for this line item
        const panel = window.accordionPanels.find(p => p.lineItemId === id);
        const product_type = panel ? panel.product_type : null;

        // Check for default value override
        if (product_type && !await confirmDefaultOverride(field, value, id, product_type)) {
            return; // Don't update if user cancelled
        }
        
        // Clear validation styling for this field when it's updated
        if (window.clearFieldValidation) {
            window.clearFieldValidation(`line-item-${id}-${field}`);
        }
        
        // Handle numeric fields - convert to numbers or null
        if (['width_initial', 'height_initial', 'rough_width', 'rough_height', 'leg_height_initial', 'quantity', 'floor', 'grid_vertical_qty', 'grid_horizontal_qty', 'frame_depth', 'track_depth'].includes(field)) {
            if (value === '' || value === null || value === undefined) {
                item[field] = null;
            } else {
                // Convert to number using parseFloat
                const parsed = parseFloat(String(value).replace(/,/g, ''));
                item[field] = isNaN(parsed) ? null : parsed;
            }
        } else {
        item[field] = value;
        }
        
        // Handle size code changes for sliding glass doors
        if (field === 'size_code' && product_type === 'Sliding Glass Door') {
            if (value && SIZE_CODE_MAP[value]) {
                const size = SIZE_CODE_MAP[value];
                item.width_initial = size.width;
                item.height_initial = size.height;
                
                // Update the width and height input fields in the UI
                const accordionDiv = document.getElementById(panel.id);
                if (accordionDiv) {
                    const widthInput = accordionDiv.querySelector('input[onchange*="width_initial"]');
                    const heightInput = accordionDiv.querySelector('input[onchange*="height_initial"]');
                    if (widthInput) widthInput.value = size.width;
                    if (heightInput) heightInput.value = size.height;
                }
            } else if (!value) {
                // Clear width and height when size code is empty
                item.width_initial = null;
                item.height_initial = null;
                
                // Update the width and height input fields in the UI
                const accordionDiv = document.getElementById(panel.id);
                if (accordionDiv) {
                    const widthInput = accordionDiv.querySelector('input[onchange*="width_initial"]');
                    const heightInput = accordionDiv.querySelector('input[onchange*="height_initial"]');
                    if (widthInput) widthInput.value = '';
                    if (heightInput) heightInput.value = '';
                }
            }
        }
        
        // Handle unit type changes for windows to enable/disable leg height field
        if (field === 'unit_type' && product_type === 'Windows') {
            const accordionDiv = document.getElementById(panel.id);
            if (accordionDiv) {
                const legHeightInput = accordionDiv.querySelector('input[onchange*="leg_height_initial"]');
                if (legHeightInput) {
                    if (value === 'Shape' || value === 'SH-Radius' || value === 'Combination') {
                        legHeightInput.disabled = false;
                    } else {
                        legHeightInput.disabled = true;
                        legHeightInput.value = ''; // Clear the value when disabled
                        item.leg_height_initial = null; // Also clear the data
                    }
                }
                
                // Show/hide Oriel Sash row based on unit type
                const orielSashRow = accordionDiv.querySelector(`#oriel-sash-row-${id}`);
                if (orielSashRow) {
                    if (value === 'SH' || value === 'Combination') {
                        orielSashRow.style.display = 'flex';
                    } else {
                        orielSashRow.style.display = 'none';
                        // Clear the value when hidden
                        const orielSashCheckbox = accordionDiv.querySelector(`#oriel-sash-checkbox-${id}`);
                        if (orielSashCheckbox) {
                            orielSashCheckbox.checked = false;
                            updateLineItem(id, 'oriel_sash', 0);
                        }
                    }
                }
            }
        }
        
        // Handle grid type changes to enable/disable grid quantity fields
        if (field === 'grid_type') {
            const accordionDiv = document.getElementById(panel.id);
            if (accordionDiv) {
                const gridVerticalInput = accordionDiv.querySelector('input[onchange*="grid_vertical_qty"]');
                const gridHorizontalInput = accordionDiv.querySelector('input[onchange*="grid_horizontal_qty"]');
                if (gridVerticalInput && gridHorizontalInput) {
                    if (value && value !== 'None') {
                        gridVerticalInput.disabled = false;
                        gridHorizontalInput.disabled = false;
                    } else {
                        gridVerticalInput.disabled = true;
                        gridHorizontalInput.disabled = true;
                        gridVerticalInput.value = '';
                        gridHorizontalInput.value = '';
                        item.grid_vertical_qty = null;
                        item.grid_horizontal_qty = null;
                    }
                }
            }
        }
        
        // Handle quantity changes - mulled checkbox is now always enabled
        // (Users want to be able to mark "Mulled" even with quantity 1 to note it goes with another line item)
        if (field === 'quantity') {
            const accordionDiv = document.getElementById(panel.id);
            if (accordionDiv) {
                // Mulled checkbox is always enabled regardless of quantity
                const mulledCheckbox = accordionDiv.querySelector(`#mulled-${id}`);
                if (mulledCheckbox) {
                    mulledCheckbox.disabled = false;
                    mulledCheckbox.style.opacity = '1';
                    mulledCheckbox.style.cursor = 'pointer';
                }
            }
        }

        // Handle mulled checkbox changes to highlight/require Notes field
        if (field === 'mulled') {
            const isMulled = (value === '1' || value === 1 || value === true);
            updateNotesFieldForMulled(id, isMulled);
        }

        // Handle notes field changes to remove highlight when text is entered
        if (field === 'notes') {
            const accordionDiv = document.getElementById(panel.id);
            if (accordionDiv) {
                const notesField = accordionDiv.querySelector(`textarea[onchange*="notes"]`);
                if (notesField && value && value.trim() !== '') {
                    // User has entered text, remove highlight
                    notesField.style.backgroundColor = '';
                    notesField.style.borderColor = '';
                }
            }
        }

        // Handle cutdown_required changes to enable/disable cutdown_height field
        if (field === 'cutdown_required') {
            const accordionDiv = document.getElementById(panel.id);
            if (accordionDiv) {
                const cutdownHeightGroup = accordionDiv.querySelector(`#cutdown-height-group-${id}`);
                const cutdownHeightSelect = accordionDiv.querySelector('select[onchange*="cutdown_height"]');

                if (value === '1') {
                    // Show and enable cutdown height field
                    if (cutdownHeightGroup) {
                        cutdownHeightGroup.style.display = 'block';
                    }
                    if (cutdownHeightSelect) {
                        cutdownHeightSelect.disabled = false;
                    }
                } else {
                    // Hide and disable cutdown height field, and CLEAR the value
                    if (cutdownHeightGroup) {
                        cutdownHeightGroup.style.display = 'none';
                    }
                    if (cutdownHeightSelect) {
                        cutdownHeightSelect.disabled = true;
                        cutdownHeightSelect.value = '';
                    }
                    // Clear cutdown_height in the data model (this is the important part!)
                    item.cutdown_height = '';
                }
            }
        }
        
        updateReviewTable();
    }
}

// Helper function to update Notes field styling and placeholder when Mulled checkbox changes
function updateNotesFieldForMulled(lineItemId, isMulled) {
    // Find the panel for this line item
    const panel = window.accordionPanels.find(p => p.lineItemId === lineItemId);
    if (!panel) return;

    const accordionDiv = document.getElementById(panel.id);
    if (!accordionDiv) return;

    // Find the line item to get product type
    const lineItem = window.lineItems.find(item => item.id === lineItemId);
    if (!lineItem) return;

    // Only apply mulled logic for Windows - mulled is not applicable to doors
    if (lineItem.product_type !== 'Windows') {
        return;
    }

    // Find the Notes textarea
    const notesField = accordionDiv.querySelector(`textarea[onchange*="notes"]`);
    if (!notesField) return;

    if (isMulled) {
        // Mulled is checked - highlight Notes field and change placeholder
        notesField.placeholder = '⚠️ Required: Describe mulled configuration (e.g., \'2x2\', \'3 units horizontal\', etc.)';

        // Only apply highlight if field is empty
        if (!notesField.value || notesField.value.trim() === '') {
            notesField.style.backgroundColor = '#fff3cd';
            notesField.style.borderColor = '#ffc107';
        }
    } else {
        // Mulled is unchecked - remove highlight and restore normal placeholder
        notesField.placeholder = 'Additional notes for this line item';
        notesField.style.backgroundColor = '';
        notesField.style.borderColor = '';
    }
}

function renderAccordionPanels() {
    const container = document.getElementById('accordionContainer');
    if (!container) {
        return;
    }
    container.innerHTML = '';

    window.accordionPanels.forEach((panel, index) => {
        const lineItem = window.lineItems.find(item => item.id === panel.lineItemId);
        if (!lineItem) {
            return;
        }

        const accordionDiv = document.createElement('div');
        accordionDiv.className = 'accordion-panel';
        accordionDiv.id = panel.id;
        
        // Get default values for this product type
        const defaults = getDefaultValues(panel.product_type);

        const renderedFields = renderLineItemFields(lineItem, panel.product_type, defaults);

        accordionDiv.innerHTML = `
            <div class="accordion-header">
                <div class="accordion-header-left">
                    <span>${panel.product_type} – Line ${lineItem.line_item_number || panel.lineItemId}</span>
                </div>
                <div class="accordion-actions">
                    <button type="button" class="accordion-btn" onclick="resetToDefaults(${lineItem.id}, '${panel.product_type}')" style="background: transparent; color: white; border: none; padding: 8px; border-radius: 4px; font-size: 14px; cursor: pointer; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;" title="Reset to project defaults">
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                        </svg>
                    </button>
                    <button type="button" class="accordion-btn accordion-duplicate" onclick="duplicateAccordionPanel('${panel.id}')" style="background: transparent; color: white; border: none; padding: 8px; border-radius: 4px; font-size: 14px; cursor: pointer; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;" title="Duplicate this item">
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                        </svg>
                    </button>
                    <button type="button" class="accordion-btn" onclick="removeAccordionPanel('${panel.id}')" style="background: transparent; color: white; border: none; padding: 8px; border-radius: 4px; font-size: 14px; cursor: pointer; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;" title="Remove this item">
                        <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
                        </svg>
                    </button>
                    <button type="button" class="accordion-toggle" onclick="toggleAccordion('${panel.id}', event)" title="Collapse/Expand">
                        ▶
                    </button>
                </div>
            </div>
            <div class="accordion-content">
                ${renderedFields}
            </div>
        `;
        container.appendChild(accordionDiv);

        // Mulled checkbox is now always enabled regardless of quantity
        // (Users can mark "Mulled" with quantity 1 to note it goes with another line item)
        const mulledCheckbox = accordionDiv.querySelector(`#mulled-${lineItem.id}`);
        if (mulledCheckbox) {
            mulledCheckbox.disabled = false;
            mulledCheckbox.style.opacity = '1';
            mulledCheckbox.style.cursor = 'pointer';
        }

        // Initialize Notes field styling if Mulled is checked
        const isMulled = (lineItem.mulled === '1' || lineItem.mulled === 1);
        if (isMulled) {
            updateNotesFieldForMulled(lineItem.id, true);
        }
        
        // Show/hide Oriel Sash row if unit_type is already set to SH or Combination
        if (panel.product_type === 'Windows') {
            const orielSashRow = accordionDiv.querySelector(`#oriel-sash-row-${lineItem.id}`);
            if (orielSashRow) {
                const unitType = lineItem.unit_type;
                if (unitType === 'SH' || unitType === 'Combination') {
                    orielSashRow.style.display = 'flex';
                } else {
                    orielSashRow.style.display = 'none';
                }
            }
        }

        // DEBUG: Check structure after adding
        setTimeout(() => {
            const addedPanel = document.getElementById(panel.id);
            if (addedPanel) {
                const content = addedPanel.querySelector('.accordion-content');
                const sections = content ? content.querySelectorAll('.line-item-section') : [];
            }
        }, 100);

        // Test if the toggle button is properly set up
        const toggleBtn = accordionDiv.querySelector('.accordion-toggle');
        const content = accordionDiv.querySelector('.accordion-content');
    });
}

// Function to render line item fields with dynamic visibility
function renderLineItemFields(lineItem, product_type, defaults) {
    let html = '';
    
    // 🟥 Section: General Info
    if (isFieldVisible('room', product_type) || isFieldVisible('floor', product_type) || isFieldVisible('quantity', product_type)) {
        html += `
            <div class="line-item-section">
                <h3 class="section-heading">General Info</h3>
                <hr class="section-divider">
                <div class="form-row">
                    ${isFieldVisible('room', product_type) ? `
                    <div class="form-group">
                        <label>Room *</label>
                        <input type="text" value="${lineItem.room || ''}" onchange="updateLineItem(${lineItem.id}, 'room', this.value)" placeholder="e.g., Living Room" required data-field-id="line-item-${lineItem.id}-room">
                    </div>
                    ` : ''}
                    ${isFieldVisible('floor', product_type) ? `
                    <div class="form-group">
                        <label>Floor *</label>
                        <input type="number" value="${lineItem.floor || ''}" onchange="updateLineItem(${lineItem.id}, 'floor', this.value)" min="1" required data-field-id="line-item-${lineItem.id}-floor">
                    </div>
                    ` : ''}
                    ${isFieldVisible('quantity', product_type) ? `
                    <div class="form-group">
                        <label>Quantity *</label>
                        <input type="number" value="${lineItem.quantity || 1}" onchange="updateLineItem(${lineItem.id}, 'quantity', this.value)" min="1" required data-field-id="line-item-${lineItem.id}-quantity">
                    </div>
                    ` : ''}
                </div>
            </div>
        `;
    }
    
    // 📐 Section: Dimensions
    html += `
        <div class="line-item-section">
            <h3 class="section-heading">Dimensions</h3>
            <hr class="section-divider">
            <div class="form-row">
    `;
    
    // Unit Type field (first field for all product types)
    if (isFieldVisible('unit_type', product_type)) {
        if (product_type === 'Windows') {
        html += `
            <div class="form-group">
                    <label>Unit Type *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'unit_type', this.value)" required data-field-id="line-item-${lineItem.id}-unit_type">
                    <option value="">Select Unit Type</option>
                    <optgroup label="Standard Windows">
                        <option value="SH" ${lineItem.unit_type === 'SH' ? 'selected' : ''}>Single Hung</option>
                        <option value="DH" ${lineItem.unit_type === 'DH' ? 'selected' : ''}>Double Hung</option>
                        <option value="CA" ${lineItem.unit_type === 'CA' ? 'selected' : ''}>Casement</option>
                        <option value="AW" ${lineItem.unit_type === 'AW' ? 'selected' : ''}>Awning</option>
                        <option value="PW" ${lineItem.unit_type === 'PW' ? 'selected' : ''}>Picture Window</option>
                    </optgroup>
                    <optgroup label="Horizontal Roller">
                        <option value="HR-XO" ${lineItem.unit_type === 'HR-XO' ? 'selected' : ''}>HR - XO</option>
                        <option value="HR-OX" ${lineItem.unit_type === 'HR-OX' ? 'selected' : ''}>HR - OX</option>
                        <option value="HR-XOX" ${lineItem.unit_type === 'HR-XOX' ? 'selected' : ''}>HR - XOX</option>
                    </optgroup>
                    <optgroup label="Specialty Windows">
                        <option value="CA2" ${lineItem.unit_type === 'CA2' ? 'selected' : ''}>Casement Window (Double Vent)</option>
                        <option value="AW2" ${lineItem.unit_type === 'AW2' ? 'selected' : ''}>Awning Window (Double Vent)</option>
                        <option value="FCA" ${lineItem.unit_type === 'FCA' ? 'selected' : ''}>Fixed Casement Window</option>
                        <option value="Shape" ${lineItem.unit_type === 'Shape' ? 'selected' : ''}>Architectural Window</option>
                        <option value="SH-Radius" ${lineItem.unit_type === 'SH-Radius' ? 'selected' : ''}>Radius Top Single Hung</option>
                        <option value="Combination" ${lineItem.unit_type === 'Combination' ? 'selected' : ''}>Combination</option>
                    </optgroup>
                </select>
            </div>
                ${isFieldVisible('width_initial', product_type) ? `
                <div class="form-group">
                    <label>Width (Initial) *</label>
                    <input type="number" step="0.01" value="${lineItem.width_initial || ''}" onchange="updateLineItem(${lineItem.id}, 'width_initial', this.value)" placeholder="" required data-field-id="line-item-${lineItem.id}-width_initial">
                </div>
                ` : ''}
                ${isFieldVisible('height_initial', product_type) ? `
                <div class="form-group">
                    <label>Height (Initial) *</label>
                    <input type="number" step="0.01" value="${lineItem.height_initial || ''}" onchange="updateLineItem(${lineItem.id}, 'height_initial', this.value)" placeholder="" required data-field-id="line-item-${lineItem.id}-height_initial">
                </div>
                ` : ''}
            </div>
        `;
        
            // Row 2: Oriel Sash checkbox (only for Windows with SH or Combination unit type) - placed in its own row
            // Always render for Windows, but show/hide based on unit type
            const showOrielSash = (lineItem.unit_type === 'SH' || lineItem.unit_type === 'Combination');
            // Check if oriel_sash should be checked - handle string '1', integer 1, boolean true
            const orielSashValue = lineItem.oriel_sash;
            const isOrielSashChecked = orielSashValue === '1' || orielSashValue === 1 || orielSashValue === true;
            html += `
            <div class="form-row" id="oriel-sash-row-${lineItem.id}" style="display: ${showOrielSash ? 'flex' : 'none'};">
                <div class="form-group" id="oriel-sash-${lineItem.id}">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <input type="checkbox" id="oriel-sash-checkbox-${lineItem.id}" onchange="updateLineItem(${lineItem.id}, 'oriel_sash', this.checked ? 1 : 0)" ${isOrielSashChecked ? 'checked' : ''} style="margin: 0;" data-field-id="line-item-${lineItem.id}-oriel_sash">
                        <label for="oriel-sash-checkbox-${lineItem.id}" style="margin: 0; font-weight: normal;">Oriel Sash</label>
                    </div>
                </div>
            </div>
            `;
        } else if (product_type === 'Sliding Glass Door') {
            html += `
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <input type="checkbox" id="pocket-${lineItem.id}" onchange="togglePocketOptions(${lineItem.id})" style="margin: 0;">
                        <label for="pocket-${lineItem.id}" style="margin: 0; font-weight: normal;">Pocket</label>
                    </div>
                    <label>Unit Type *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'unit_type', this.value)" required data-field-id="line-item-${lineItem.id}-unit_type" id="unit-type-${lineItem.id}">
                        <option value="">Select Unit Type</option>
                        <optgroup label="2-Panel" class="standard-options">
                            <option value="XO" ${lineItem.unit_type === 'XO' ? 'selected' : ''}>XO</option>
                            <option value="OX" ${lineItem.unit_type === 'OX' ? 'selected' : ''}>OX</option>
                            <option value="XX" ${lineItem.unit_type === 'XX' ? 'selected' : ''}>XX</option>
                        </optgroup>
                        <optgroup label="3-Panel" class="standard-options">
                            <option value="XOX" ${lineItem.unit_type === 'XOX' ? 'selected' : ''}>XOX</option>
                            <option value="OXX" ${lineItem.unit_type === 'OXX' ? 'selected' : ''}>OXX</option>
                            <option value="XXO" ${lineItem.unit_type === 'XXO' ? 'selected' : ''}>XXO</option>
                            <option value="XXX" ${lineItem.unit_type === 'XXX' ? 'selected' : ''}>XXX</option>
                        </optgroup>
                        <optgroup label="4-Panel" class="standard-options">
                            <option value="OXXO" ${lineItem.unit_type === 'OXXO' ? 'selected' : ''}>OXXO</option>
                            <option value="XXOO" ${lineItem.unit_type === 'XXOO' ? 'selected' : ''}>XXOO</option>
                            <option value="OOXX" ${lineItem.unit_type === 'OOXX' ? 'selected' : ''}>OOXX</option>
                            <option value="XOOX" ${lineItem.unit_type === 'XOOX' ? 'selected' : ''}>XOOX</option>
                            <option value="OXOX" ${lineItem.unit_type === 'OXOX' ? 'selected' : ''}>OXOX</option>
                            <option value="XXXX" ${lineItem.unit_type === 'XXXX' ? 'selected' : ''}>XXXX</option>
                        </optgroup>
                        <optgroup label="2-Panel Pocket" class="pocket-options" style="display: none;">
                            <option value="2-Panel-P" ${lineItem.unit_type === '2-Panel-P' ? 'selected' : ''}>2-Panel-P</option>
                        </optgroup>
                        <optgroup label="3-Panel Pocket" class="pocket-options" style="display: none;">
                            <option value="3-Panel-P" ${lineItem.unit_type === '3-Panel-P' ? 'selected' : ''}>3-Panel-P</option>
                        </optgroup>
                        <optgroup label="4-Panel Pocket" class="pocket-options" style="display: none;">
                            <option value="4-Panel-P" ${lineItem.unit_type === '4-Panel-P' ? 'selected' : ''}>4-Panel-P</option>
                        </optgroup>
                    </select>
                </div>
            `;
        } else if (product_type === 'Swing Door') {
            html += `
                <div class="form-group">
                    <label>Unit Type *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'unit_type', this.value)" required data-field-id="line-item-${lineItem.id}-unit_type">
                        <option value="">Select Unit Type</option>
                        <optgroup label="Door Configurations">
                            <option value="Single" ${lineItem.unit_type === 'Single' ? 'selected' : ''}>Single</option>
                            <option value="Snl L-Sidelite" ${lineItem.unit_type === 'Snl L-Sidelite' ? 'selected' : ''}>Snl L-Sidelite</option>
                            <option value="Snl w/Transom" ${lineItem.unit_type === 'Snl w/Transom' ? 'selected' : ''}>Sgl w/Transom</option>
                            <option value="Snl R-Sidelite" ${lineItem.unit_type === 'Snl R-Sidelite' ? 'selected' : ''}>Snl R-Sidelite</option>
                            <option value="Snl 2-Sidelites" ${lineItem.unit_type === 'Sl 2-Sidelites' ? 'selected' : ''}>Snl 2-Sidelites</option>
                            <option value="Snl 2-Sidelites w/Transom" ${lineItem.unit_type === 'Snl 2-Sidelites w/Transom' ? 'selected' : ''}>Snl 2-Sidelites w/Transom</option>
                            <option value="Double" ${lineItem.unit_type === 'Double' ? 'selected' : ''}>Double</option>
                            <option value="Dbl L-Sidelite" ${lineItem.unit_type === 'Dbl L-Sidelite' ? 'selected' : ''}>Dbl L-Sidelite</option>
                            <option value="Dbl R-Sidelite" ${lineItem.unit_type === 'Dbl R-Sidelite' ? 'selected' : ''}>Dbl R-Sidelite</option>
                            <option value="Dbl 2-Sidelites" ${lineItem.unit_type === 'Dbl 2-Sidelites' ? 'selected' : ''}>Dbl 2-Sidelites</option>
                        </optgroup>
                    </select>
                </div>
            `;
        } else if (product_type === 'Specialty Door') {
            html += `
                <div class="form-group">
                    <label>Unit Type *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'unit_type', this.value)" required data-field-id="line-item-${lineItem.id}-unit_type">
                        <option value="">Select Unit Type</option>
                        <option value="Bi-Fold" ${lineItem.unit_type === 'Bi-Fold' ? 'selected' : ''}>Bi-Fold</option>
                        <option value="Pivot" ${lineItem.unit_type === 'Pivot' ? 'selected' : ''}>Pivot</option>
                    </select>
                </div>
            `;
        }
    }
    
    // Size Code field (for sliding glass doors)
    if (isFieldVisible('size_code', product_type)) {
        html += `
                <div class="form-group">
                <label>Size Code</label>
                <select onchange="updateLineItem(${lineItem.id}, 'size_code', this.value)" data-field-id="line-item-${lineItem.id}-size_code">
                    ${getSizeCodeOptions(lineItem.size_code)}
                </select>
                </div>
        `;
    }

    // Width and Height are now moved up to the Unit Type row for Windows, so skip them here for Windows
    if (product_type !== 'Windows') {
        html += `
                ${isFieldVisible('width_initial', product_type) ? `
                <div class="form-group">
                    <label>Width (Initial) *</label>
                    <input type="number" step="0.01" value="${lineItem.width_initial || ''}" onchange="updateLineItem(${lineItem.id}, 'width_initial', this.value)" placeholder="" required data-field-id="line-item-${lineItem.id}-width_initial">
                </div>
                ` : ''}
                ${isFieldVisible('height_initial', product_type) ? `
                <div class="form-group">
                    <label>Height (Initial) *</label>
                    <input type="number" step="0.01" value="${lineItem.height_initial || ''}" onchange="updateLineItem(${lineItem.id}, 'height_initial', this.value)" placeholder="" required data-field-id="line-item-${lineItem.id}-height_initial">
                </div>
                ` : ''}
            </div>
        `;
    }
    
    html += `
            ${isFieldVisible('rough_width', product_type) || isFieldVisible('rough_height', product_type) ? `
            <div class="form-row">
                ${isFieldVisible('rough_width', product_type) ? `
                <div class="form-group">
                    <label>Rough Opening Width</label>
                    <input type="number" step="0.01" value="${lineItem.rough_width || ''}" onchange="updateLineItem(${lineItem.id}, 'rough_width', this.value)" placeholder="" data-field-id="line-item-${lineItem.id}-rough_width">
                </div>
                ` : ''}
                ${isFieldVisible('rough_height', product_type) ? `
                <div class="form-group">
                    <label>Rough Opening Height</label>
                    <input type="number" step="0.01" value="${lineItem.rough_height || ''}" onchange="updateLineItem(${lineItem.id}, 'rough_height', this.value)" placeholder="" data-field-id="line-item-${lineItem.id}-rough_height">
                </div>
                ` : ''}
            </div>
            ` : ''}
            <!-- Row 3: Leg Height | Privacy Glass | Tempered Glass -->
            <div class="form-row">
                ${isFieldVisible('leg_height_initial', product_type) ? `
                <div class="form-group">
                    <label>Leg Height</label>
                    <input type="number" step="0.01" value="${lineItem.leg_height_initial || ''}" onchange="updateLineItem(${lineItem.id}, 'leg_height_initial', this.value)" placeholder="" ${(lineItem.unit_type === 'Shape' || lineItem.unit_type === 'SH-Radius' || lineItem.unit_type === 'Combination') ? '' : 'disabled'} data-field-id="line-item-${lineItem.id}-leg_height_initial">
                </div>
                ` : ''}
                
                ${product_type === 'Swing Door' ? `
                <!-- Decorative Glass Textbox for Swing Doors -->
                <div class="form-group">
                    <label>Decorative Glass</label>
                    <input type="text" value="${lineItem.decorative_glass || ''}" onchange="updateLineItem(${lineItem.id}, 'decorative_glass', this.value)" placeholder="Enter decorative glass details" data-field-id="line-item-${lineItem.id}-decorative_glass">
                </div>
                ` : `
                <!-- Privacy Glass Checkbox and Dropdown -->
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <input type="checkbox" id="privacy-glass-${lineItem.id}" onchange="togglePrivacyGlassOptions(${lineItem.id})" ${lineItem.privacy_glass ? 'checked' : ''} style="margin: 0;">
                        <label for="privacy-glass-${lineItem.id}" style="margin: 0; font-weight: normal;">Privacy Glass</label>
                    </div>
                    <select onchange="updateLineItem(${lineItem.id}, 'privacy_glass', this.value)" data-field-id="line-item-${lineItem.id}-privacy_glass" id="privacy-glass-select-${lineItem.id}" style="display: ${lineItem.privacy_glass ? 'block' : 'none'}; width: 100%;">
                        <option value="">Select Privacy Glass</option>
                        <option value="Obscure" ${lineItem.privacy_glass === 'Obscure' ? 'selected' : ''}>Obscure</option>
                        <option value="Interlayer" ${lineItem.privacy_glass === 'Interlayer' ? 'selected' : ''}>Interlayer</option>
                        <option value="Both" ${lineItem.privacy_glass === 'Both' ? 'selected' : ''}>Both</option>
                        <option value="None" ${lineItem.privacy_glass === 'None' ? 'selected' : ''}>None</option>
                    </select>
                </div>
                `}

                ${isFieldVisible('tempered_glass', product_type) && product_type !== 'Swing Door' ? `
                <!-- Tempered Glass Checkbox and Dropdown -->
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <input type="checkbox" id="tempered-glass-${lineItem.id}" onchange="toggleTemperedGlassOptions(${lineItem.id})" ${lineItem.tempered_glass ? 'checked' : ''} style="margin: 0;">
                        <label for="tempered-glass-${lineItem.id}" style="margin: 0; font-weight: normal;">Tempered Glass</label>
                    </div>
                    <select onchange="updateLineItem(${lineItem.id}, 'tempered_glass', this.value)" data-field-id="line-item-${lineItem.id}-tempered_glass" id="tempered-glass-select-${lineItem.id}" style="display: ${lineItem.tempered_glass ? 'block' : 'none'}; width: 100%;">
                        <option value="">Select Tempered Glass</option>
                        <option value="Tempered" ${lineItem.tempered_glass === 'Tempered' ? 'selected' : ''}>Tempered</option>
                        <option value="Tempered Sash" ${lineItem.tempered_glass === 'Tempered Sash' ? 'selected' : ''}>Tempered Sash</option>
                        <option value="Tempered Fixed" ${lineItem.tempered_glass === 'Tempered Fixed' ? 'selected' : ''}>Tempered Fixed</option>
                        <option value="None" ${lineItem.tempered_glass === 'None' ? 'selected' : ''}>None</option>
                    </select>
                </div>
                ` : ''}
            </div>
            
            ${isFieldVisible('frame_depth', product_type) || isFieldVisible('track_depth', product_type) || product_type === 'Swing Door' ? `
            <div class="form-row">
                ${isFieldVisible('frame_depth', product_type) ? `
                <div class="form-group">
                    <label>Frame Depth *</label>
                    <input type="number" step="0.01" min="0" max="999.99" value="${lineItem.frame_depth || ''}" onchange="updateLineItem(${lineItem.id}, 'frame_depth', this.value)" placeholder="e.g., 4.56, 6.56" required data-field-id="line-item-${lineItem.id}-frame_depth">
                </div>
                ` : ''}
                
                ${isFieldVisible('track_depth', product_type) ? `
                <div class="form-group">
                    <label>Track Depth *</label>
                    <input type="number" step="0.01" min="0" max="999.99" value="${lineItem.track_depth || ''}" onchange="updateLineItem(${lineItem.id}, 'track_depth', this.value)" placeholder="e.g., 4.56, 6.56" required data-field-id="line-item-${lineItem.id}-track_depth">
                </div>
                ` : ''}
                
                ${product_type === 'Swing Door' ? `
                <div class="form-group">
                    <label>Swing Handing *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'swing_handing', this.value)" data-field-id="line-item-${lineItem.id}-swing_handing">
                        <option value="">Select Swing Handing</option>
                        <option value="LHIS" ${lineItem.swing_handing === 'LHIS' ? 'selected' : ''}>LHIS - Left Hand Inswing</option>
                        <option value="RHOS" ${lineItem.swing_handing === 'RHOS' ? 'selected' : ''}>RHOS - Right Hand Outswing</option>
                        <option value="LHOS" ${lineItem.swing_handing === 'LHOS' ? 'selected' : ''}>LHOS - Left Hand Outswing</option>
                        <option value="RHIS" ${lineItem.swing_handing === 'RHIS' ? 'selected' : ''}>RHIS - Right Hand Inswing</option>
                    </select>
                </div>
                ` : ''}
            </div>
            ` : ''}
    `;
    
    // Cutdown fields (for doors) - inside Dimensions section
    // Explicitly exclude Sliding Glass Door - cutdown was removed from SGD
    if (isFieldVisible('cutdown_required', product_type) && product_type !== 'Sliding Glass Door') {
        html += `
            <div class="form-row">
                <div class="form-group">
                    <label>Cut Down Required? *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'cutdown_required', this.value)" data-field-id="line-item-${lineItem.id}-cutdown_required">
                        <option value="">Select Option</option>
                        <option value="0" ${lineItem.cutdown_required === '0' || lineItem.cutdown_required === 0 ? 'selected' : ''}>No</option>
                        <option value="1" ${lineItem.cutdown_required === '1' || lineItem.cutdown_required === 1 ? 'selected' : ''}>Yes</option>
                    </select>
                </div>
                <div class="form-group" id="cutdown-height-group-${lineItem.id}" style="${lineItem.cutdown_required !== '1' && lineItem.cutdown_required !== 1 ? 'display: none;' : ''}">
                    <label>Cutdown Height By *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'cutdown_height', this.value)" data-field-id="line-item-${lineItem.id}-cutdown_height" ${lineItem.cutdown_required !== '1' && lineItem.cutdown_required !== 1 ? 'disabled' : ''}>
                        <option value="">Select Cutdown</option>
                        <option value="1/4\"" ${lineItem.cutdown_height === '1/4"' ? 'selected' : ''}>1/4"</option>
                        <option value="1/2\"" ${lineItem.cutdown_height === '1/2"' ? 'selected' : ''}>1/2"</option>
                        <option value="3/4\"" ${lineItem.cutdown_height === '3/4"' ? 'selected' : ''}>3/4"</option>
                        <option value="1\"" ${lineItem.cutdown_height === '1"' ? 'selected' : ''}>1"</option>
                        <option value="1-1/4\"" ${lineItem.cutdown_height === '1-1/4"' ? 'selected' : ''}>1-1/4"</option>
                        <option value="1-1/2\"" ${lineItem.cutdown_height === '1-1/2"' ? 'selected' : ''}>1-1/2"</option>
                        <option value="1-3/4\"" ${lineItem.cutdown_height === '1-3/4"' ? 'selected' : ''}>1-3/4"</option>
                        <option value="2\"" ${lineItem.cutdown_height === '2"' ? 'selected' : ''}>2"</option>
                    </select>
                </div>
            </div>
        `;
    }
    
    // Close Dimensions section
    html += `
        </div>
    `;
    
    // 🧱 Section: Product Details - HIDDEN (moved to defaults)
    // html += `
    //     <div class="line-item-section">
    //         <h3 class="section-heading">Product Details</h3>
    //         <hr class="section-divider">
    //         <div class="form-row">
    // `;
    
    // Material Type field - HIDDEN (moved to defaults)
    // if (isFieldVisible('material_type', product_type)) {
    //     const isDefault = defaults.material_type && lineItem.material_type === defaults.material_type;
    //     html += `
    //         <div class="form-group">
    //             <label>Material Type * ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
    //             <select onchange="updateMaterialTypeAndFrameColor(${lineItem.id}, this.value)" required data-field-id="line-item-${lineItem.id}-material_type">
    //                 <option value="">Select Material Type</option>
    //                 ${getMaterialOptions(lineItem, product_type)}
    //                 </select>
    //             </div>
    //         `;
    // }
    
    // Frame Color field - HIDDEN (moved to defaults)
    // if (isFieldVisible('frame_color', product_type)) {
    //     const isDefault = defaults.frame_color && lineItem.frame_color === defaults.frame_color;
    //     html += `
    //         <div class="form-group">
    //             <label>Frame Color * ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
    //             <select onchange="updateLineItem(${lineItem.id}, 'frame_color', this.value)" required data-field-id="line-item-${lineItem.id}-frame_color">
    //                 <option value="">Select Frame Color</option>
    //                 ${getFrameColorOptions(lineItem.material_type, lineItem.frame_color)}
    //                 </select>
    //             </div>
    //         `;
    // }
    
    // Glass Rating field - HIDDEN (moved to defaults)
    // if (isFieldVisible('glass_rating', product_type)) {
    //     const isDefault = defaults.glass_rating && lineItem.glass_rating === defaults.glass_rating;
    //     html += `
    //         <div class="form-group">
    //             <label>Glass Rating * ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
    //             <select onchange="updateGlassRatingAndMakeUp(${lineItem.id}, this.value)" required data-field-id="line-item-${lineItem.id}-glass_rating">
    //                 <option value="">Select Glass Rating</option>
    //                 <option value="Impact" ${lineItem.glass_rating === 'Impact' ? 'selected' : ''}>Impact</option>
    //                 <option value="Non-Impact" ${lineItem.glass_rating === 'Non-Impact' ? 'selected' : ''}>Non-Impact</option>
    //                 </select>
    //             </div>
    //         `;
    // }
    
    // Glass Make-Up field - HIDDEN (moved to defaults)
    // if (isFieldVisible('glass_make_up', product_type)) {
    //     const isDefault = defaults.glass_make_up && lineItem.glass_make_up === defaults.glass_make_up;
    //     html += `
    //         <div class="form-group">
    //             <label>Glass Make-Up * ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
    //             <select onchange="updateLineItem(${lineItem.id}, 'glass_make_up', this.value)" required data-field-id="line-item-${lineItem.id}-glass_make_up" data-line-item-id="${lineItem.id}">
    //                 <option value="">Select Glass Make-Up</option>
    //                 ${getGlassMakeUpOptions(lineItem.glass_rating, lineItem.glass_make_up)}
    //                 </select>
    //             </div>
    //         `;
    // }
    
    // Glass Color field - HIDDEN (moved to defaults)
    // if (isFieldVisible('glass_color', product_type)) {
    //     html += `
    //         <div class="form-group">
    //             <label>Glass Color *</label>
    //             <select onchange="updateLineItem(${lineItem.id}, 'glass_color', this.value)" required data-field-id="line-item-${lineItem.id}-glass_color">
    //                 <option value="">Select Glass Color</option>
    //                 <option value="Clear" ${lineItem.glass_color === 'Clear' ? 'selected' : ''}>Clear</option>
    //                 <option value="Bronze" ${lineItem.glass_color === 'Bronze' ? 'selected' : ''}>Bronze</option>
    //                 <option value="Gray" ${lineItem.glass_color === 'Gray' ? 'selected' : ''}>Gray</option>
    //                 <option value="Graylite II" ${lineItem.glass_color === 'Graylite II' ? 'selected' : ''}>Graylite II</option>
    //                 <option value="Blue" ${lineItem.glass_color === 'Blue' ? 'selected' : ''}>Blue</option>
    //                 <option value="Azure Blue" ${lineItem.glass_color === 'Azure Blue' ? 'selected' : ''}>Azure Blue</option>
    //                 <option value="Green" ${lineItem.glass_color === 'Green' ? 'selected' : ''}>Green</option>
    //                 </select>
    //             </div>
    //         `;
    // }
    
    // Privacy Glass field - HIDDEN (moved to defaults)
    // if (isFieldVisible('privacy_glass', product_type)) {
    //     html += `
    //         <div class="form-group">
    //             <label>Privacy Glass *</label>
    //             <select onchange="updateLineItem(${lineItem.id}, 'privacy_glass', this.value)" required data-field-id="line-item-${lineItem.id}-privacy_glass">
    //                 <option value="">Select Privacy Glass</option>
    //                 <option value="Obscure" ${lineItem.privacy_glass === 'Obscure' ? 'selected' : ''}>Obscure</option>
    //                 <option value="Interlayer" ${lineItem.privacy_glass === 'Interlayer' ? 'selected' : ''}>Interlayer</option>
    //                 <option value="Both" ${lineItem.privacy_glass === 'Both' ? 'selected' : ''}>Both</option>
    //                 <option value="None" ${lineItem.privacy_glass === 'None' ? 'selected' : ''}>None</option>
    //                 </select>
    //             </div>
    //         `;
    // }
    
    // html += `
    //         </div>
    // </div>
    // `;
    
    // 🧩 Section: Grid Options
    if (isFieldVisible('grid_type', product_type) || isFieldVisible('grid_vertical_qty', product_type) || isFieldVisible('grid_horizontal_qty', product_type)) {
        html += `
            <div class="line-item-section">
                <h3 class="section-heading">Grid Options</h3>
                <hr class="section-divider">
                <div class="form-row">
        `;
        
        // Grid field with checkbox
        if (isFieldVisible('grid_type', product_type)) {
            html += `
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <input type="checkbox" id="grid-type-${lineItem.id}" onchange="toggleGridTypeOptions(${lineItem.id})" ${lineItem.grid_type ? 'checked' : ''} style="margin: 0;">
                        <label for="grid-type-${lineItem.id}" style="margin: 0; font-weight: normal;">Grid</label>
                    </div>
                    <select onchange="updateLineItem(${lineItem.id}, 'grid_type', this.value)" data-field-id="line-item-${lineItem.id}-grid_type" id="grid-type-select-${lineItem.id}" style="display: ${lineItem.grid_type ? 'block' : 'none'};">
                        <option value="">Select Grid Type</option>
                        <option value="None" ${lineItem.grid_type === 'None' ? 'selected' : ''}>None</option>
                        <option value="Equal" ${lineItem.grid_type === 'Equal' ? 'selected' : ''}>Equal</option>
                        <option value="Brittany/Prairie" ${(lineItem.grid_type === 'Prairie' || lineItem.grid_type === 'Brittany' || lineItem.grid_type === 'Brittany/Prairie') ? 'selected' : ''}>Brittany/Prairie</option>
                        ${product_type === 'Windows' ? `
                        <option value="Top Row" ${lineItem.grid_type === 'Top Row' ? 'selected' : ''}>Top Row</option>
                        <option value="Bottom Row" ${lineItem.grid_type === 'Bottom Row' ? 'selected' : ''}>Bottom Row</option>
                        ` : ''}
                        <option value="Custom" ${lineItem.grid_type === 'Custom' ? 'selected' : ''}>Custom</option>
                    </select>
                </div>
            `;
        }
        
        // Grid Vertical Quantity field (hidden by default, shown when grid is checked)
        if (isFieldVisible('grid_vertical_qty', product_type)) {
            html += `
                <div class="form-group" id="grid-vertical-qty-${lineItem.id}" style="display: ${lineItem.grid_type ? 'block' : 'none'};">
                    <label>Grid Vertical Qty</label>
                    <input type="number" min="0" max="10" value="${lineItem.grid_vertical_qty || ''}" onchange="updateLineItem(${lineItem.id}, 'grid_vertical_qty', this.value)" placeholder="0-10" data-field-id="line-item-${lineItem.id}-grid_vertical_qty">
                </div>
            `;
        }

        // Grid Horizontal Quantity field (hidden by default, shown when grid is checked)
        if (isFieldVisible('grid_horizontal_qty', product_type)) {
            html += `
                <div class="form-group" id="grid-horizontal-qty-${lineItem.id}" style="display: ${lineItem.grid_type ? 'block' : 'none'};">
                    <label>Grid Horizontal Qty</label>
                    <input type="number" min="0" max="10" value="${lineItem.grid_horizontal_qty || ''}" onchange="updateLineItem(${lineItem.id}, 'grid_horizontal_qty', this.value)" placeholder="0-10" data-field-id="line-item-${lineItem.id}-grid_horizontal_qty">
                </div>
            `;
        }
        
        html += `
                </div>
            </div>
        `;
    }
    
    // 🔧 Section: Hardware & Configuration
    // Only render this section if at least one field should be visible
    if ((product_type === 'Sliding Glass Door' || product_type === 'Swing Door' || product_type === 'Specialty Door') && 
        (isFieldVisible('hardware_finish', product_type) || isFieldVisible('door_finish', product_type) || isFieldVisible('bore_prep', product_type))) {
        html += `
            <div class="line-item-section">
                <h3 class="section-heading">Hardware & Configuration</h3>
                <hr class="section-divider">
                <div class="form-row">
        `;
        
        // Hardware Finish field (for doors)
        if (isFieldVisible('hardware_finish', product_type)) {
            const isDefault = defaults.hardware_finish && lineItem.hardware_finish === defaults.hardware_finish;
            html += `
                <div class="form-group">
                    <label>Hardware Finish ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'hardware_finish', this.value)" data-field-id="line-item-${lineItem.id}-hardware_finish">
                        <option value="">Select Hardware Finish</option>
                        <option value="Blk Nickel" ${lineItem.hardware_finish === 'Blk Nickel' ? 'selected' : ''}>Blk Nickel</option>
                        <option value="Brush Nickel" ${lineItem.hardware_finish === 'Brush Nickel' ? 'selected' : ''}>Brush Nickel</option>
                        <option value="ORB" ${lineItem.hardware_finish === 'ORB' ? 'selected' : ''}>ORB</option>
                        <option value="Satin Nickel" ${lineItem.hardware_finish === 'Satin Nickel' ? 'selected' : ''}>Satin Nickel</option>
                        <option value="Polished Brass" ${lineItem.hardware_finish === 'Polished Brass' ? 'selected' : ''}>Polished Brass</option>
                        <option value="Antique Brass" ${lineItem.hardware_finish === 'Antique Brass' ? 'selected' : ''}>Antique Brass</option>
                        ${product_type !== 'Swing Door' ? `
                        <option value="Black" ${lineItem.hardware_finish === 'Black' ? 'selected' : ''}>Black</option>
                        <option value="White" ${lineItem.hardware_finish === 'White' ? 'selected' : ''}>White</option>
                        <option value="Bronze" ${lineItem.hardware_finish === 'Bronze' ? 'selected' : ''}>Bronze</option>
                        <option value="Custom" ${lineItem.hardware_finish === 'Custom' ? 'selected' : ''}>Custom</option>
                        ` : ''}
                        <option value="Stainless Steel" ${lineItem.hardware_finish === 'Stainless Steel' ? 'selected' : ''}>Stainless Steel</option>
                        <option value="Zinc" ${lineItem.hardware_finish === 'Zinc' ? 'selected' : ''}>Zinc</option>
                    </select>
                </div>
            `;
        }
        
        // Door Finish field (for doors)
        if (isFieldVisible('door_finish', product_type)) {
            const isDefault = defaults.door_finish && lineItem.door_finish === defaults.door_finish;
            html += `
                <div class="form-group">
                    <label>Door Finish ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'door_finish', this.value)" data-field-id="line-item-${lineItem.id}-door_finish">
                        <option value="">Select Door Finish</option>
                        ${product_type === 'Specialty Door' ? `
                        <option value="White" ${lineItem.door_finish === 'White' ? 'selected' : ''}>White</option>
                        <option value="Black" ${lineItem.door_finish === 'Black' ? 'selected' : ''}>Black</option>
                        <option value="Bronze" ${lineItem.door_finish === 'Bronze' ? 'selected' : ''}>Bronze</option>
                        <option value="Woodgrain" ${lineItem.door_finish === 'Woodgrain' ? 'selected' : ''}>Woodgrain</option>
                        <option value="Custom" ${lineItem.door_finish === 'Custom' ? 'selected' : ''}>Custom</option>
                        ` : `
                        <option value="Smooth" ${lineItem.door_finish === 'Smooth' ? 'selected' : ''}>Smooth</option>
                        <option value="Woodgrain" ${lineItem.door_finish === 'Woodgrain' ? 'selected' : ''}>Woodgrain</option>
                        `}
                    </select>
                </div>
            `;
        }
        
        // Bore Preparation field (for Swing Doors and Specialty Doors)
        if (isFieldVisible('bore_prep', product_type)) {
            const isDefault = defaults.bore_prep && lineItem.bore_prep === defaults.bore_prep;
            html += `
                <div class="form-group">
                    <label>Bore Preparation ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'bore_prep', this.value)" data-field-id="line-item-${lineItem.id}-bore_prep">
                        <option value="">Select Bore Preparation</option>
                        <option value="Bore Prep" ${lineItem.bore_prep === 'Bore Prep' ? 'selected' : ''}>Bore Prep</option>
                        <option value="Double Bore" ${lineItem.bore_prep === 'Double Bore' ? 'selected' : ''}>Double Bore</option>
                        <option value="Multi-Point" ${lineItem.bore_prep === 'Multi-Point' ? 'selected' : ''}>Multi-Point</option>
                    </select>
                </div>
            `;
        }
        
        html += `
                </div>
            </div>
        `;
    }
    
    // 🧱 Section: Trim & Surrounding
    html += `
        <div class="line-item-section">
            <h3 class="section-heading">Trim & Surrounding</h3>
            <hr class="section-divider">
            <div class="form-row">
                ${isFieldVisible('int_trim', product_type) ? `
                <div class="form-group">
                    ${product_type === 'Sliding Glass Door' ? `
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <input type="checkbox" id="int-trim-${lineItem.id}" onchange="toggleIntTrimOptions(${lineItem.id})" ${lineItem.int_trim ? 'checked' : ''} style="margin: 0;">
                        <label for="int-trim-${lineItem.id}" style="margin: 0; font-weight: normal;">Int. Trim</label>
                    </div>
                    <select onchange="updateLineItem(${lineItem.id}, 'int_trim', this.value)" data-field-id="line-item-${lineItem.id}-int_trim" id="int-trim-select-${lineItem.id}" style="display: ${lineItem.int_trim ? 'block' : 'none'};">
                        <option value="">Select Option</option>
                        <option value="Pine" ${lineItem.int_trim === 'Pine' ? 'selected' : ''}>Pine</option>
                        <option value="Oak" ${lineItem.int_trim === 'Oak' ? 'selected' : ''}>Oak</option>
                        <option value="Maple" ${lineItem.int_trim === 'Maple' ? 'selected' : ''}>Maple</option>
                        <option value="White" ${lineItem.int_trim === 'White' ? 'selected' : ''}>White</option>
                        <option value="Bronze" ${lineItem.int_trim === 'Bronze' ? 'selected' : ''}>Bronze</option>
                        <option value="Tan" ${lineItem.int_trim === 'Tan' ? 'selected' : ''}>Tan</option>
                        <option value="Black" ${lineItem.int_trim === 'Black' ? 'selected' : ''}>Black</option>
                        <option value="Black/White" ${lineItem.int_trim === 'Black/White' ? 'selected' : ''}>Black/White</option>
                        <option value="Bronze/White" ${lineItem.int_trim === 'Bronze/White' ? 'selected' : ''}>Bronze/White</option>
                        <option value="Anodized" ${lineItem.int_trim === 'Anodized' ? 'selected' : ''}>Anodized</option>
                        <option value="None" ${lineItem.int_trim === 'None' ? 'selected' : ''}>None</option>
                        <option value="Custom" ${lineItem.int_trim === 'Custom' ? 'selected' : ''}>Custom</option>
                    </select>
                    ` : `
                    <label>Int. Trim *</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'int_trim', this.value)" required data-field-id="line-item-${lineItem.id}-int_trim">
                        <option value="">Select Option</option>
                        <option value="Pine" ${lineItem.int_trim === 'Pine' ? 'selected' : ''}>Pine</option>
                        <option value="Oak" ${lineItem.int_trim === 'Oak' ? 'selected' : ''}>Oak</option>
                        <option value="Maple" ${lineItem.int_trim === 'Maple' ? 'selected' : ''}>Maple</option>
                        <option value="White" ${lineItem.int_trim === 'White' ? 'selected' : ''}>White</option>
                        <option value="Bronze" ${lineItem.int_trim === 'Bronze' ? 'selected' : ''}>Bronze</option>
                        <option value="Tan" ${lineItem.int_trim === 'Tan' ? 'selected' : ''}>Tan</option>
                        <option value="Black" ${lineItem.int_trim === 'Black' ? 'selected' : ''}>Black</option>
                        <option value="Black/White" ${lineItem.int_trim === 'Black/White' ? 'selected' : ''}>Black/White</option>
                        <option value="Bronze/White" ${lineItem.int_trim === 'Bronze/White' ? 'selected' : ''}>Bronze/White</option>
                        <option value="Anodized" ${lineItem.int_trim === 'Anodized' ? 'selected' : ''}>Anodized</option>
                        <option value="None" ${lineItem.int_trim === 'None' ? 'selected' : ''}>None</option>
                        <option value="Custom" ${lineItem.int_trim === 'Custom' ? 'selected' : ''}>Custom</option>
                    </select>
                    `}
                </div>
                ` : ''}
                ${isFieldVisible('int_casing_pattern', product_type) ? `
                <div class="form-group">
                    <label>Int. Casing Pattern</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'int_casing_pattern', this.value)" data-field-id="line-item-${lineItem.id}-int_casing_pattern">
                        <option value="">Select Pattern</option>
                        ${product_type === 'Swing Door' ? `
                        <option value="1x4 (Casing Shipped Loose)" ${lineItem.int_casing_pattern === '1x4 (Casing Shipped Loose)' ? 'selected' : ''}>1x4 (Casing Shipped Loose)</option>
                        <option value="1x4 9/16\" Depth (Casing Shipped Loose)" ${lineItem.int_casing_pattern === '1x4 9/16" Depth (Casing Shipped Loose)' ? 'selected' : ''}>1x4 9/16" Depth (Casing Shipped Loose)</option>
                        <option value="1x4 Legs – 1x6 Head (Casing Shipped Loose)" ${lineItem.int_casing_pattern === '1x4 Legs – 1x6 Head (Casing Shipped Loose)' ? 'selected' : ''}>1x4 Legs – 1x6 Head (Casing Shipped Loose)</option>
                        <option value="Baby Howe" ${lineItem.int_casing_pattern === 'Baby Howe' ? 'selected' : ''}>Baby Howe</option>
                        <option value="RB3 3-1/4\" (Casing Shipped Loose)" ${lineItem.int_casing_pattern === 'RB3 3-1/4" (Casing Shipped Loose)' ? 'selected' : ''}>RB3 3-1/4" (Casing Shipped Loose)</option>
                        <option value="WM445 3-1/4\" (Casing Shipped Loose)" ${lineItem.int_casing_pattern === 'WM445 3-1/4" (Casing Shipped Loose)' ? 'selected' : ''}>WM445 3-1/4" (Casing Shipped Loose)</option>
                        <option value="WM316 2-1/4\"" ${lineItem.int_casing_pattern === 'WM316 2-1/4"' ? 'selected' : ''}>WM316 2-1/4"</option>
                        <option value="WM356 2-1/4\"" ${lineItem.int_casing_pattern === 'WM356 2-1/4"' ? 'selected' : ''}>WM356 2-1/4"</option>
                        <option value="WM366 2-1/4\"" ${lineItem.int_casing_pattern === 'WM366 2-1/4"' ? 'selected' : ''}>WM366 2-1/4"</option>
                        <option value="WM376 2-1/4\"" ${lineItem.int_casing_pattern === 'WM376 2-1/4"' ? 'selected' : ''}>WM376 2-1/4"</option>
                        <option value="WM453 2-1/4\"" ${lineItem.int_casing_pattern === 'WM453 2-1/4"' ? 'selected' : ''}>WM453 2-1/4"</option>
                        ` : `
                        <option value="WM176" ${lineItem.int_casing_pattern === 'WM176' ? 'selected' : ''}>WM176</option>
                        <option value="WM180" ${lineItem.int_casing_pattern === 'WM180' ? 'selected' : ''}>WM180</option>
                        <option value="None" ${lineItem.int_casing_pattern === 'None' ? 'selected' : ''}>None</option>
                        <option value="Custom" ${lineItem.int_casing_pattern === 'Custom' ? 'selected' : ''}>Custom</option>
                        `}
                    </select>
                </div>
                ` : ''}
                ${isFieldVisible('ext_trim', product_type) ? `
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <input type="checkbox" id="ext-trim-${lineItem.id}" onchange="toggleExtTrimOptions(${lineItem.id})" ${lineItem.ext_trim ? 'checked' : ''} style="margin: 0;">
                        <label for="ext-trim-${lineItem.id}" style="margin: 0; font-weight: normal;">Ext. Trim</label>
                    </div>
                    <select onchange="updateLineItem(${lineItem.id}, 'ext_trim', this.value)" data-field-id="line-item-${lineItem.id}-ext_trim" id="ext-trim-select-${lineItem.id}" style="display: ${lineItem.ext_trim ? 'block' : 'none'};">
                        <option value="">Select Option</option>
                        ${product_type === 'Swing Door' ? `
                        <option value="WM176" ${lineItem.ext_trim === 'WM176' ? 'selected' : ''}>WM176</option>
                        <option value="WM180" ${lineItem.ext_trim === 'WM180' ? 'selected' : ''}>WM180</option>
                        ` : product_type === 'Sliding Glass Door' ? `
                        <option value="1x4 Hardi" ${lineItem.ext_trim === '1x4 Hardi' ? 'selected' : ''}>1x4 Hardi</option>
                        <option value="1 x 6 Hardi" ${lineItem.ext_trim === '1 x 6 Hardi' ? 'selected' : ''}>1 x 6 Hardi</option>
                        <option value="PVC Trim" ${lineItem.ext_trim === 'PVC Trim' ? 'selected' : ''}>PVC Trim</option>
                        ` : `
                        <option value="Prd Comp" ${lineItem.ext_trim === 'Prd Comp' ? 'selected' : ''}>Prd Comp (Pre-molded Composite)</option>
                        <option value="WG Comp" ${lineItem.ext_trim === 'WG Comp' ? 'selected' : ''}>WG Comp (Wood Grain Composite)</option>
                        <option value="White" ${lineItem.ext_trim === 'White' ? 'selected' : ''}>White</option>
                        <option value="Bronze" ${lineItem.ext_trim === 'Bronze' ? 'selected' : ''}>Bronze</option>
                        <option value="Tan" ${lineItem.ext_trim === 'Tan' ? 'selected' : ''}>Tan</option>
                        <option value="Black" ${lineItem.ext_trim === 'Black' ? 'selected' : ''}>Black</option>
                        <option value="Black/White" ${lineItem.ext_trim === 'Black/White' ? 'selected' : ''}>Black/White</option>
                        <option value="Bronze/White" ${lineItem.ext_trim === 'Bronze/White' ? 'selected' : ''}>Bronze/White</option>
                        <option value="Anodized" ${lineItem.ext_trim === 'Anodized' ? 'selected' : ''}>Anodized</option>
                        <option value="None" ${lineItem.ext_trim === 'None' ? 'selected' : ''}>None</option>
                        <option value="Custom" ${lineItem.ext_trim === 'Custom' ? 'selected' : ''}>Custom</option>
                        `}
                    </select>
                </div>
                ` : ''}
                ${isFieldVisible('ext_casing_pattern', product_type) ? `
                <div class="form-group">
                    <label>Ext. Casing Pattern</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'ext_casing_pattern', this.value)" data-field-id="line-item-${lineItem.id}-ext_casing_pattern">
                        <option value="">Select Pattern</option>
                        <option value="WM176" ${lineItem.ext_casing_pattern === 'WM176' ? 'selected' : ''}>WM176</option>
                        <option value="WM180" ${lineItem.ext_casing_pattern === 'WM180' ? 'selected' : ''}>WM180</option>
                        <option value="None" ${lineItem.ext_casing_pattern === 'None' ? 'selected' : ''}>None</option>
                        <option value="Custom" ${lineItem.ext_casing_pattern === 'Custom' ? 'selected' : ''}>Custom</option>
                    </select>
                </div>
                ` : ''}
                ${isFieldVisible('stucco', product_type) ? `
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <input type="checkbox" id="stucco-${lineItem.id}" onchange="updateLineItem(${lineItem.id}, 'stucco', this.checked ? 'Yes' : 'No')" ${lineItem.stucco === 'Yes' ? 'checked' : ''} style="margin: 0;">
                        <label for="stucco-${lineItem.id}" style="margin: 0; font-weight: normal;">Stucco</label>
                    </div>
                </div>
                ` : ''}
            </div>
        </div>
    `;
    

    
    // 🏗 Section: Installation Conditions
    // Only render this section if at least one field should be visible
    if (isFieldVisible('wocd', product_type) || isFieldVisible('mulled', product_type) || isFieldVisible('fin_flange', product_type)) {
        html += `
            <div class="line-item-section">
                <h3 class="section-heading">Installation Conditions</h3>
                <hr class="section-divider">
                <div class="form-row">
        `;
    
    // WOCD field (checkbox for all product types)
        if (isFieldVisible('wocd', product_type)) {
            // Check if wocd should be checked - handle string '1', integer 1, boolean true
            // Explicitly check for false/0/'0'/'', null, undefined to avoid auto-checking
            const wocdValue = lineItem.wocd;
            const isWocdChecked = wocdValue === '1' || wocdValue === 1 || wocdValue === true;
            html += `
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <input type="checkbox" id="wocd-${lineItem.id}" onchange="updateLineItem(${lineItem.id}, 'wocd', this.checked ? '1' : '0')" ${isWocdChecked ? 'checked' : ''} style="margin: 0;">
                        <label for="wocd-${lineItem.id}" style="margin: 0; font-weight: normal;">WOCD</label>
                    </div>
                </div>
            `;
        }
    
        if (isFieldVisible('mulled', product_type)) {
            // Check if mulled should be checked - handle string '1', integer 1, boolean true
            // Explicitly check for false/0/'0'/'', null, undefined to avoid auto-checking
            const mulledValue = lineItem.mulled;
            const isMulledChecked = mulledValue === '1' || mulledValue === 1 || mulledValue === true;
            html += `
                <div class="form-group">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <input type="checkbox" id="mulled-${lineItem.id}" onchange="updateLineItem(${lineItem.id}, 'mulled', this.checked ? '1' : '0')" ${isMulledChecked ? 'checked' : ''} style="margin: 0;">
                        <label for="mulled-${lineItem.id}" style="margin: 0; font-weight: normal;">Mulled</label>
                    </div>
                </div>
            `;
        }
    
        if (isFieldVisible('fin_flange', product_type)) {
            const isDefault = defaults.fin_flange && lineItem.fin_flange === defaults.fin_flange;
            html += `
                <div class="form-group">
                    <label>Frame Type * ${isDefault ? '<span class="default-indicator">(D)</span>' : ''}</label>
                    <select onchange="updateLineItem(${lineItem.id}, 'fin_flange', this.value)" required data-field-id="line-item-${lineItem.id}-fin_flange">
                        <option value="">Select Option</option>
                        <option value="Fin" ${lineItem.fin_flange === 'Fin' ? 'selected' : ''}>Fin</option>
                        <option value="Flange" ${lineItem.fin_flange === 'Flange' ? 'selected' : ''}>Flange</option>
                        <option value="Fin/Flange" ${lineItem.fin_flange === 'Fin/Flange' ? 'selected' : ''}>Fin/Flange</option>
                        <option value="Box" ${lineItem.fin_flange === 'Box' ? 'selected' : ''}>Box</option>
                        <option value="None" ${lineItem.fin_flange === 'None' ? 'selected' : ''}>None</option>
                    </select>
                </div>
            `;
        }
    
        html += `
            </div>
        </div>
    `;
    }
    
    // 🏷 Section: Manufacturer
    if (isFieldVisible('manufacturer', product_type)) {
        html += `
            <div class="line-item-section">
                <h3 class="section-heading">Manufacturer</h3>
                <hr class="section-divider">
                <div class="form-row">
                    <div class="form-group">
                        <label>Manufacturer</label>
                        <select onchange="updateLineItem(${lineItem.id}, 'manufacturer', this.value)" data-field-id="line-item-${lineItem.id}-manufacturer">
                            <option value="">Select Manufacturer</option>
                            <option value="Provia" ${lineItem.manufacturer === 'Provia' ? 'selected' : ''}>Provia</option>
                            <option value="Therma Tru" ${lineItem.manufacturer === 'Therma Tru' ? 'selected' : ''}>Therma Tru</option>
                            <option value="Aldora" ${lineItem.manufacturer === 'Aldora' ? 'selected' : ''}>Aldora</option>
                            <option value="BHI" ${lineItem.manufacturer === 'BHI' ? 'selected' : ''}>BHI</option>
                            <option value="CWS" ${lineItem.manufacturer === 'CWS' ? 'selected' : ''}>CWS</option>
                            <option value="Euro Wall" ${lineItem.manufacturer === 'Euro Wall' ? 'selected' : ''}>Euro Wall</option>
                            <option value="Florida Made" ${lineItem.manufacturer === 'Florida Made' ? 'selected' : ''}>Florida Made</option>
                            <option value="Unsure" ${lineItem.manufacturer === 'Unsure' ? 'selected' : ''}>Unsure</option>
                            <option value="Other" ${lineItem.manufacturer === 'Other' ? 'selected' : ''}>Other</option>
                        </select>
                    </div>
                </div>
            </div>
        `;
    }
    
    // 📝 Section: Notes
    html += `
        <div class="line-item-section">
            <h3 class="section-heading">Notes</h3>
            <hr class="section-divider">
            <div class="form-row">
                <div class="form-group" style="grid-column: span 3;">
                    <label>Notes</label>
                    <textarea rows="2" onchange="updateLineItem(${lineItem.id}, 'notes', this.value)" placeholder="Any special notes for this item..." data-field-id="line-item-${lineItem.id}-notes">${lineItem.notes}</textarea>
                </div>
            </div>
        </div>
    `;

    return html;
}

// Function to reset line item to defaults
function resetToDefaults(lineItemId, product_type) {
    const lineItem = window.lineItems.find(item => item.id === lineItemId);
    if (!lineItem) return;
    
    // Find the panel for this line item to preserve its state
    const panel = window.accordionPanels.find(p => p.lineItemId === lineItemId);
    if (!panel) return;
    
    // Check if the panel is currently expanded
    const panelElement = document.getElementById(panel.id);
    const wasExpanded = panelElement && panelElement.querySelector('.accordion-content').classList.contains('active');
    
    const defaults = getDefaultValues(product_type);
    
    // Apply defaults to the line item
    Object.keys(defaults).forEach(field => {
        if (defaults[field]) {
            lineItem[field] = defaults[field];
        }
    });
    
    // Re-render the accordion panels to show updated values
    renderAccordionPanels();
    if (window.updateReviewTable) {
        window.updateReviewTable();
    }
    
    // Restore the panel's expanded/collapsed state
    if (wasExpanded) {
        setTimeout(() => {
            const newPanelElement = document.getElementById(panel.id);
            if (newPanelElement) {
                const content = newPanelElement.querySelector('.accordion-content');
                const toggleBtn = newPanelElement.querySelector('.accordion-toggle');
                if (content && toggleBtn) {
                    content.classList.add('active');
                    toggleBtn.innerHTML = '▼';
                }
            }
        }, 50); // Small delay to ensure re-render is complete
    }
}

// Function to add line item with existing data
function addLineItemWithData(lineItemData) {
    // Use global variables
    if (!window.lineItems) window.lineItems = [];
    if (!window.accordionPanels) window.accordionPanels = [];
    if (!window.lineItemCounter) window.lineItemCounter = 0;
    
    // Helper function to handle null/undefined values
    const safeValue = (value, defaultValue = '') => {
        return value !== null && value !== undefined ? value : defaultValue;
    };
    
    // Helper function to convert boolean values to string format
    const convertBooleanValue = (value) => {
        if (value === null || value === undefined) return '0';
        if (value === true || value === 1 || value === '1') return '1';
        if (value === false || value === 0 || value === '0') return '0';
        return String(value);
    };
    
    // Create a new line item with the provided data
    // Always use a unique counter for the ID to avoid conflicts
    window.lineItemCounter++;
    const newLineItem = {
        id: window.lineItemCounter,
        line_item_number: safeValue(lineItemData.line_item_number),
        product_type: safeValue(lineItemData.product_type, 'Windows'),
        room: safeValue(lineItemData.room),
        floor: safeValue(lineItemData.floor),
        quantity: safeValue(lineItemData.quantity, 1),
        width_initial: safeValue(lineItemData.width_initial),
        height_initial: safeValue(lineItemData.height_initial),
        rough_width: safeValue(lineItemData.rough_width),
        rough_height: safeValue(lineItemData.rough_height),
        leg_height_initial: safeValue(lineItemData.leg_height_initial),
        cutdown_required: convertBooleanValue(lineItemData.cutdown_required),
        cutdown_height: safeValue(lineItemData.cutdown_height),
        unit_type: safeValue(lineItemData.unit_type),
        material_type: safeValue(lineItemData.material_type),
        frame_color: safeValue(lineItemData.frame_color),
        frame_depth: safeValue(lineItemData.frame_depth),
        track_depth: safeValue(lineItemData.track_depth),
        glass_make_up: safeValue(lineItemData.glass_make_up),
        glass_rating: safeValue(lineItemData.glass_rating),
        glass_color: safeValue(lineItemData.glass_color),
        privacy_glass: safeValue(lineItemData.privacy_glass),
        tempered_glass: safeValue(lineItemData.tempered_glass),
        decorative_glass: safeValue(lineItemData.decorative_glass),
        grid_type: safeValue(lineItemData.grid_type),
        grid_vertical_qty: safeValue(lineItemData.grid_vertical_qty),
        grid_horizontal_qty: safeValue(lineItemData.grid_horizontal_qty),
        hardware_finish: safeValue(lineItemData.hardware_finish),
        door_finish: safeValue(lineItemData.door_finish),
        swing_handing: safeValue(lineItemData.swing_handing),
        bore_prep: safeValue(lineItemData.bore_prep),
        wocd: convertBooleanValue(lineItemData.wocd),
        mulled: convertBooleanValue(lineItemData.mulled),
        oriel_sash: convertBooleanValue(lineItemData.oriel_sash),
        fin_flange: safeValue(lineItemData.fin_flange),
        int_trim: safeValue(lineItemData.int_trim),
        int_casing_pattern: safeValue(lineItemData.int_casing_pattern),
        ext_trim: safeValue(lineItemData.ext_trim),
        ext_casing_pattern: safeValue(lineItemData.ext_casing_pattern),
        stucco: convertBooleanValue(lineItemData.stucco),
        lift_scaffold: convertBooleanValue(lineItemData.lift_scaffold),
        pool_screen: convertBooleanValue(lineItemData.pool_screen),
        roof_access: convertBooleanValue(lineItemData.roof_access),
        manufacturer: safeValue(lineItemData.manufacturer) || safeValue(lineItemData.product_mfg),
        notes: safeValue(lineItemData.notes)
    };

    // Add to line items array
    window.lineItems.push(newLineItem);

    // Create accordion panel
    const panelId = `panel-${newLineItem.id}`;
    const panel = {
        id: panelId,
        lineItemId: newLineItem.id,
        product_type: newLineItem.product_type
    };
    window.accordionPanels.push(panel);

    // Render the accordion panels
    if (window.renderAccordionPanels) {
        window.renderAccordionPanels();
    }
    
    // Update review table
    if (window.updateReviewTable) {
        window.updateReviewTable();
    }
}

// Function to apply defaults to a line item
function applyDefaultsToLineItem(lineItem, product_type) {
    console.log('Applying defaults to line item:', lineItem.id, 'for product type:', product_type);
    const defaults = getDefaultValues(product_type);
    console.log('Defaults retrieved:', defaults);

    // Apply each default value to the line item if it's not already set
    Object.keys(defaults).forEach(field => {
        if (defaults[field] && (!lineItem[field] || lineItem[field] === '')) {
            lineItem[field] = defaults[field];
            console.log(`Applied default for ${field}: ${defaults[field]}`);
        } else {
            console.log(`Skipped default for ${field} - current value: ${lineItem[field]}, default value: ${defaults[field]}`);
        }
    });
    
    // Ensure quantity is always set to 1 if not already set
    if (!lineItem.quantity || lineItem.quantity === '' || lineItem.quantity === null || lineItem.quantity === undefined) {
        lineItem.quantity = 1;
    }

    console.log('Line item after applying defaults:', lineItem);
    return lineItem;
}

// Function to add new product panel
function addProductPanel(productType) {
    // Use global variables
    if (!window.lineItems) window.lineItems = [];
    if (!window.accordionPanels) window.accordionPanels = [];
    if (!window.lineItemCounter) window.lineItemCounter = 0;
    
    // CRITICAL: Save all current form field values to lineItems array BEFORE adding new panel
    // This ensures any unsaved changes in form fields are captured for ALL existing panels
    // because re-rendering will rebuild all panels from window.lineItems
    window.accordionPanels.forEach(p => {
        const lineItem = window.lineItems.find(item => item.id === p.lineItemId);
        if (!lineItem) return;
        
        const panelElement = document.getElementById(p.id);
        if (!panelElement) return;
        
        // Get all form fields - query from the entire panel (works for both expanded and collapsed)
        const formFields = panelElement.querySelectorAll('input, select, textarea');
        
        formFields.forEach(field => {
            let fieldName = null;
            
            // Method 1: Extract from data-field-id attribute (most reliable)
            const dataFieldId = field.getAttribute('data-field-id');
            if (dataFieldId) {
                // Pattern: "line-item-{id}-{fieldName}"
                const match = dataFieldId.match(/^line-item-\d+-(.+)$/);
                if (match) {
                    fieldName = match[1];
                }
            }
            
            // Method 2: Fall back to extracting from onchange attribute
            if (!fieldName) {
                const onchangeAttr = field.getAttribute('onchange');
                if (onchangeAttr) {
                    const fieldMatch = onchangeAttr.match(/updateLineItem\(\d+,\s*'([^']+)'/);
                    if (fieldMatch) {
                        fieldName = fieldMatch[1];
                    }
                }
            }
            
            // If we found a field name, save the value
            if (fieldName) {
                // Handle different field types
                if (field.type === 'checkbox') {
                    // For checkboxes, check what value the onchange sets
                    const onchangeAttr = field.getAttribute('onchange') || '';
                    if (onchangeAttr.includes("this.checked ? '1' : '0'")) {
                        lineItem[fieldName] = field.checked ? '1' : '0';
                    } else if (onchangeAttr.includes("this.checked ? 'Yes' : 'No'")) {
                        lineItem[fieldName] = field.checked ? 'Yes' : 'No';
                    } else {
                        lineItem[fieldName] = field.checked ? '1' : '0'; // Default to '1'/'0' format
                    }
                } else if (field.type === 'number') {
                    // For number fields, preserve empty string or convert to number/null
                    const value = field.value.trim();
                    if (value === '') {
                        lineItem[fieldName] = null;
                    } else {
                        const parsed = parseFloat(value.replace(/,/g, ''));
                        lineItem[fieldName] = isNaN(parsed) ? null : parsed;
                    }
                } else {
                    // For text, select, textarea fields - save the value as-is
                    lineItem[fieldName] = field.value || '';
                }
            }
        });
    });
    
    // Collapse all existing panels before adding a new one (if auto-collapse is enabled)
    if (window.collapseAllPanels) {
        window.collapseAllPanels();
    }
    
    // Create a new line item with unique ID
    window.lineItemCounter++;
    
    // Calculate the next line_item_number (should be the next sequential number)
    const nextLineNumber = window.lineItems.length + 1;
    
    const newLineItem = {
        id: window.lineItemCounter,
        line_item_number: nextLineNumber,
        product_type: productType,
        room: '',
        floor: '',
        quantity: 1,
        width_initial: '',
        height_initial: '',
        rough_width: '',
        rough_height: '',
        leg_height_initial: '',
        cutdown_required: '',
        cutdown_height: '',
        unit_type: '',
        material_type: '',
        frame_color: '',
        frame_depth: '',
        track_depth: '',
        glass_make_up: '',
        glass_rating: '',
        glass_color: '',
        privacy_glass: '',
        tempered_glass: '',
        decorative_glass: '',
        grid_type: '',
        grid_vertical_qty: '',
        grid_horizontal_qty: '',
        hardware_finish: '',
        door_finish: '',
        bore_prep: '',
        wocd: '',
        mulled: '',
        oriel_sash: 0,
        fin_flange: '',
        int_trim: '',
        int_casing_pattern: '',
        ext_trim: '',
        ext_casing_pattern: '',
        stucco: '',
        lift_scaffold: '',
        pool_screen: '',
        roof_access: '',
        manufacturer: '',
        notes: ''
    };
    
    // Apply default values to the new line item
    applyDefaultsToLineItem(newLineItem, productType);
    
    // Add to line items array
    window.lineItems.push(newLineItem);
    
    // Create accordion panel
    const panelId = `panel-${newLineItem.id}`;
    console.log('Creating accordion panel with ID:', panelId, 'for line item:', newLineItem.id);
    const panel = {
        id: panelId,
        lineItemId: newLineItem.id,
        product_type: productType
    };
    window.accordionPanels.push(panel);
    console.log('Current accordion panels:', window.accordionPanels.map(p => ({ id: p.id, lineItemId: p.lineItemId, product_type: p.product_type })));
    
    // Render the accordion panels
    if (window.renderAccordionPanels) {
        window.renderAccordionPanels();
    }
    
    // Update review table
    if (window.updateReviewTable) {
        window.updateReviewTable();
    }
    
    // NOTE: Removed auto-expand - all panels should start collapsed
    // Scroll to the new panel (but keep it collapsed)
    setTimeout(() => {
        if (window.scrollToPanel) {
            window.scrollToPanel(panelId);
        }
    }, 100);
}

// Function to remove accordion panel
function removeAccordionPanel(panelId) {
    const panel = window.accordionPanels.find(p => p.id === panelId);
    if (panel) {
        // CRITICAL: Save all current form field values to lineItems array BEFORE deletion
        // This ensures any unsaved changes in form fields are captured for ALL panels
        // because re-rendering will rebuild all panels from window.lineItems
        window.accordionPanels.forEach(p => {
            const lineItem = window.lineItems.find(item => item.id === p.lineItemId);
            if (!lineItem) {
                console.warn(`[removeAccordionPanel] Line item not found for panel ${p.id}, lineItemId: ${p.lineItemId}`);
                return;
            }
            
            const panelElement = document.getElementById(p.id);
            if (!panelElement) {
                console.warn(`[removeAccordionPanel] Panel element not found: ${p.id}`);
                return;
            }
            
            // Get all form fields - query from the entire panel (works for both expanded and collapsed)
            const formFields = panelElement.querySelectorAll('input, select, textarea');
            let fieldsSaved = 0;
            
            formFields.forEach(field => {
                let fieldName = null;
                
                // Method 1: Extract from data-field-id attribute (most reliable)
                const dataFieldId = field.getAttribute('data-field-id');
                if (dataFieldId) {
                    // Pattern: "line-item-{id}-{fieldName}"
                    const match = dataFieldId.match(/^line-item-\d+-(.+)$/);
                    if (match) {
                        fieldName = match[1];
                    }
                }
                
                // Method 2: Fall back to extracting from onchange attribute
                if (!fieldName) {
                    const onchangeAttr = field.getAttribute('onchange');
                    if (onchangeAttr) {
                        const fieldMatch = onchangeAttr.match(/updateLineItem\(\d+,\s*'([^']+)'/);
                        if (fieldMatch) {
                            fieldName = fieldMatch[1];
                        }
                    }
                }
                
                // If we found a field name, save the value
                if (fieldName) {
                    fieldsSaved++;
                    // Handle different field types
                    if (field.type === 'checkbox') {
                        // For checkboxes, check what value the onchange sets
                        const onchangeAttr = field.getAttribute('onchange') || '';
                        if (onchangeAttr.includes("this.checked ? '1' : '0'")) {
                            lineItem[fieldName] = field.checked ? '1' : '0';
                        } else if (onchangeAttr.includes("this.checked ? 'Yes' : 'No'")) {
                            lineItem[fieldName] = field.checked ? 'Yes' : 'No';
                        } else {
                            lineItem[fieldName] = field.checked ? '1' : '0'; // Default to '1'/'0' format
                        }
                    } else if (field.type === 'number') {
                        // For number fields, preserve empty string or convert to number/null
                        const value = field.value.trim();
                        if (value === '') {
                            lineItem[fieldName] = null;
                        } else {
                            const parsed = parseFloat(value.replace(/,/g, ''));
                            lineItem[fieldName] = isNaN(parsed) ? null : parsed;
                        }
                    } else {
                        // For text, select, textarea fields - save the value as-is
                        lineItem[fieldName] = field.value || '';
                    }
                }
            });
            
            console.log(`[removeAccordionPanel] Saved ${fieldsSaved} fields for line item ${lineItem.id} (${p.product_type})`);
        });
        
        // Debug: Log all line items before deletion
        console.log('[removeAccordionPanel] Line items before deletion:', window.lineItems.map(item => ({
            id: item.id,
            line_item_number: item.line_item_number,
            product_type: window.accordionPanels.find(p => p.lineItemId === item.id)?.product_type,
            room: item.room,
            floor: item.floor,
            unit_type: item.unit_type
        })));
        
        // Remove the line item and panel
        window.lineItems = window.lineItems.filter(item => item.id !== panel.lineItemId);
        window.accordionPanels = window.accordionPanels.filter(p => p.id !== panelId);
        
        // Renumber remaining line items sequentially (backend will renumber on save, but this keeps UI consistent)
        window.lineItems.forEach((item, index) => {
            item.line_item_number = index + 1;
        });
        
        if (window.renderAccordionPanels) {
            window.renderAccordionPanels();
        }
        if (window.updateReviewTable) {
            window.updateReviewTable();
        }
    }
}

// Function to duplicate accordion panel
function duplicateAccordionPanel(panelId) {
    const panel = window.accordionPanels.find(p => p.id === panelId);
    if (panel) {
        const originalLineItem = window.lineItems.find(item => item.id === panel.lineItemId);
        if (originalLineItem) {
            // CRITICAL: Save all current form field values to lineItems array BEFORE duplicating
            // This ensures any unsaved changes in form fields are captured
            const panelElement = document.getElementById(panelId);
            if (panelElement) {
                const formFields = panelElement.querySelectorAll('input, select, textarea');
                formFields.forEach(field => {
                    // Extract the field name from the onchange attribute
                    const onchangeAttr = field.getAttribute('onchange');
                    if (onchangeAttr) {
                        const fieldMatch = onchangeAttr.match(/updateLineItem\(\d+,\s*'([^']+)'/);
                        if (fieldMatch) {
                            const fieldName = fieldMatch[1];

                            // Handle different field types
                            if (field.type === 'checkbox') {
                                // For checkboxes, check what value the onchange sets
                                if (onchangeAttr.includes("this.checked ? '1' : '0'")) {
                                    originalLineItem[fieldName] = field.checked ? '1' : '0';
                                } else if (onchangeAttr.includes("this.checked ? 'Yes' : 'No'")) {
                                    originalLineItem[fieldName] = field.checked ? 'Yes' : 'No';
                                } else {
                                    originalLineItem[fieldName] = field.checked;
                                }
                            } else {
                                // For text, number, select fields
                                originalLineItem[fieldName] = field.value;
                            }
                        }
                    }
                });
            }

            // Collapse all existing panels before duplicating (if auto-collapse is enabled)
            if (window.collapseAllPanels) {
                window.collapseAllPanels();
            }

            window.lineItemCounter++;
            const newPanelId = `panel-${window.lineItemCounter}`;

            // Create a deep copy of the line item - include ALL fields
            const duplicatedLineItem = {
                id: window.lineItemCounter,
                product_type: originalLineItem.product_type,
                room: originalLineItem.room,
                floor: originalLineItem.floor,
                quantity: originalLineItem.quantity || 1,
                width_initial: originalLineItem.width_initial,
                height_initial: originalLineItem.height_initial,
                rough_width: originalLineItem.rough_width,
                rough_height: originalLineItem.rough_height,
                leg_height_initial: originalLineItem.leg_height_initial,
                cutdown_required: originalLineItem.cutdown_required,
                cutdown_height: originalLineItem.cutdown_height,
                unit_type: originalLineItem.unit_type,
                material_type: originalLineItem.material_type,
                frame_color: originalLineItem.frame_color,
                frame_depth: originalLineItem.frame_depth,
                track_depth: originalLineItem.track_depth,
                glass_make_up: originalLineItem.glass_make_up,
                glass_rating: originalLineItem.glass_rating,
                glass_color: originalLineItem.glass_color,
                privacy_glass: originalLineItem.privacy_glass,
                tempered_glass: originalLineItem.tempered_glass,
                decorative_glass: originalLineItem.decorative_glass,
                grid_type: originalLineItem.grid_type,
                grid_vertical_qty: originalLineItem.grid_vertical_qty,
                grid_horizontal_qty: originalLineItem.grid_horizontal_qty,
                hardware_finish: originalLineItem.hardware_finish,
                door_finish: originalLineItem.door_finish,
                bore_prep: originalLineItem.bore_prep,
                swing_handing: originalLineItem.swing_handing,
                wocd: originalLineItem.wocd,
                mulled: originalLineItem.mulled,
                fin_flange: originalLineItem.fin_flange,
                int_trim: originalLineItem.int_trim,
                int_casing_pattern: originalLineItem.int_casing_pattern,
                ext_trim: originalLineItem.ext_trim,
                ext_casing_pattern: originalLineItem.ext_casing_pattern,
                drywall: originalLineItem.drywall,
                stucco: originalLineItem.stucco,
                lift_scaffold: originalLineItem.lift_scaffold,
                pool_screen: originalLineItem.pool_screen,
                roof_access: originalLineItem.roof_access,
                manufacturer: originalLineItem.manufacturer,
                notes: originalLineItem.notes
            };

            window.lineItems.push(duplicatedLineItem);
            window.accordionPanels.push({
                id: newPanelId,
                product_type: originalLineItem.product_type,
                lineItemId: window.lineItemCounter
            });

            if (window.renderAccordionPanels) {
                window.renderAccordionPanels();
            }
            if (window.updateReviewTable) {
                window.updateReviewTable();
            }

            // NOTE: Removed auto-expand - all panels should start collapsed
            // Scroll to the new panel (but keep it collapsed)
            setTimeout(() => {
                if (window.scrollToPanel) {
                    window.scrollToPanel(newPanelId);
                }
            }, 100);
        }
    }
}

// Export functions and variables to global scope
window.renderAccordionPanels = renderAccordionPanels;
window.updateLineItem = updateLineItem;
window.resetToDefaults = resetToDefaults;
window.addLineItemWithData = addLineItemWithData;
window.addProductPanel = addProductPanel;
window.removeAccordionPanel = removeAccordionPanel;
window.duplicateAccordionPanel = duplicateAccordionPanel;
window.updateMaterialDropdowns = updateMaterialDropdowns;
window.isFieldVisible = isFieldVisible;
window.getDefaultValues = getDefaultValues;
window.applyDefaultsToLineItem = applyDefaultsToLineItem;
window.updateMaterialTypeAndFrameColor = updateMaterialTypeAndFrameColor;
window.getFrameColorOptions = getFrameColorOptions;
window.updateDefaultFrameColorOptions = updateDefaultFrameColorOptions;
window.updateLineItemFrameColorOptions = updateLineItemFrameColorOptions;
window.lineItems = lineItems;
window.accordionPanels = accordionPanels;
window.lineItemCounter = lineItemCounter;

// Function to update material type and refresh frame color options
function updateMaterialTypeAndFrameColor(lineItemId, newMaterialType) {
    console.log('Updating material type and frame color for line item:', lineItemId, 'to:', newMaterialType);
    
    // Update the line item's material type
    updateLineItem(lineItemId, 'material_type', newMaterialType);
    
    // Get the line item to check current frame color
    const lineItem = window.lineItems.find(item => item.id === lineItemId);
    if (!lineItem) {
        console.error('Line item not found:', lineItemId);
        return;
    }
    
    // Get the frame color select element
    const frameColorSelect = document.querySelector(`[data-field-id="line-item-${lineItemId}-frame_color"]`);
    if (!frameColorSelect) {
        console.error('Frame color select element not found for line item:', lineItemId);
        return;
    }
    
    // Get the current frame color value
    const currentFrameColor = lineItem.frame_color;
    
    // Clear the current options
    frameColorSelect.innerHTML = '<option value="">Select Frame Color</option>';
    
    // Add new options based on material type
    const newOptionsHTML = getFrameColorOptions(newMaterialType, currentFrameColor);
    frameColorSelect.innerHTML += newOptionsHTML;
    
    // If the current frame color is not valid for the new material type, clear it
    const validColors = getFrameColorOptions(newMaterialType).match(/value="([^"]+)"/g);
    if (validColors) {
        const validColorValues = validColors.map(match => match.match(/value="([^"]+)"/)[1]);
        if (currentFrameColor && !validColorValues.includes(currentFrameColor)) {
            console.log('Current frame color', currentFrameColor, 'is not valid for material type', newMaterialType, '- clearing it');
            updateLineItem(lineItemId, 'frame_color', '');
            frameColorSelect.value = '';
        }
    }
    
    console.log('Updated frame color options for material type:', newMaterialType);
}

// Function to update frame color options in line items when default material type changes
function updateLineItemFrameColorOptions() {
    // Get current default material types
    const defaultWindowMaterial = document.getElementById('defaultWindowType')?.value;
    const defaultDoorMaterial = document.getElementById('defaultDoorType')?.value;
    
    accordionPanels.forEach(panel => {
        const lineItem = lineItems.find(item => item.id === panel.lineItemId);
        if (!lineItem) return;
        
        // Find the accordion panel
        const accordionDiv = document.getElementById(panel.id);
        if (!accordionDiv) return;
        
        // Determine which default material type to use based on product type
        let relevantDefaultMaterial = null;
        if (panel.product_type === 'Windows' && defaultWindowMaterial) {
            relevantDefaultMaterial = defaultWindowMaterial;
        } else if ((panel.product_type === 'Sliding Glass Door' || panel.product_type === 'Swing Door' || panel.product_type === 'Specialty Door') && defaultDoorMaterial) {
            relevantDefaultMaterial = defaultDoorMaterial;
        }
        
        // Only update if this line item uses the default material type
        if (relevantDefaultMaterial && lineItem.material_type === relevantDefaultMaterial) {
            const frameColorSelect = accordionDiv.querySelector('select[onchange*="frame_color"]');
            if (frameColorSelect) {
                const currentFrameColor = lineItem.frame_color;
                
                // Clear current options
                frameColorSelect.innerHTML = '<option value="">Select Frame Color</option>';
                
                // Add new options based on default material type
                const newFrameColorOptions = getFrameColorOptions(relevantDefaultMaterial, currentFrameColor);
                frameColorSelect.innerHTML += newFrameColorOptions;
                
                // If the current frame color is not valid for the new default material type, clear it
                const validColors = getFrameColorOptions(relevantDefaultMaterial).match(/value="([^"]+)"/g);
                if (validColors) {
                    const validColorValues = validColors.map(match => match.match(/value="([^"]+)"/)[1]);
                    if (currentFrameColor && !validColorValues.includes(currentFrameColor)) {
                        console.log('Current frame color', currentFrameColor, 'is not valid for default material type', relevantDefaultMaterial, '- clearing it');
                        updateLineItem(lineItem.id, 'frame_color', '');
                        frameColorSelect.value = '';
                    }
                }
                
                console.log(`Updated frame color options for line item ${lineItem.id} (${panel.product_type}) to match default material type: ${relevantDefaultMaterial}`);
            }
        }
    });
    
    // Update the review table
    updateReviewTable();
}

// Function to update default frame color options based on material type
function updateDefaultFrameColorOptions(type) {
    let materialSelect, colorSelect;
    
    if (type === 'window') {
        materialSelect = document.getElementById('defaultWindowType');
        colorSelect = document.getElementById('defaultWindowColor');
    } else if (type === 'door') {
        materialSelect = document.getElementById('defaultDoorType');
        colorSelect = document.getElementById('defaultDoorColor');
    } else {
        return;
    }

    if (!materialSelect || !colorSelect) {
        return;
    }
    
    const selectedMaterial = materialSelect.value;
    const currentColor = colorSelect.value;

    // Clear current options
    colorSelect.innerHTML = '<option value="">Frame Color</option>';
    
    // Add new options based on material type
    const newOptionsHTML = getFrameColorOptions(selectedMaterial, currentColor);
    colorSelect.innerHTML += newOptionsHTML;
    
    // If the current frame color is not valid for the new material type, clear it
    const validColors = getFrameColorOptions(selectedMaterial).match(/value="([^"]+)"/g);
    if (validColors) {
        const validColorValues = validColors.map(match => match.match(/value="([^"]+)"/)[1]);
        if (currentColor && !validColorValues.includes(currentColor)) {
            colorSelect.value = '';
        }
    }

    // Also update frame color options in existing line items that use the default material type
    if (typeof updateLineItemFrameColorOptions === 'function') {
        updateLineItemFrameColorOptions();
    }
}

// Function to get frame color options based on material type

// Function to toggle pocket options for Sliding Glass Doors
function togglePocketOptions(lineItemId) {
    const checkbox = document.getElementById(`pocket-${lineItemId}`);
    const select = document.getElementById(`unit-type-${lineItemId}`);
    
    if (!checkbox || !select) return;
    
    const isPocketChecked = checkbox.checked;
    
    // Get all optgroups
    const standardOptions = select.querySelectorAll('.standard-options');
    const pocketOptions = select.querySelectorAll('.pocket-options');
    
    if (isPocketChecked) {
        // Show pocket options, hide standard options
        standardOptions.forEach(optgroup => {
            optgroup.style.display = 'none';
        });
        pocketOptions.forEach(optgroup => {
            optgroup.style.display = 'block';
        });
    } else {
        // Show standard options, hide pocket options
        standardOptions.forEach(optgroup => {
            optgroup.style.display = 'block';
        });
        pocketOptions.forEach(optgroup => {
            optgroup.style.display = 'none';
        });
    }
    
    // Clear the current selection if it's not valid for the new mode
    const currentValue = select.value;
    const validOptions = isPocketChecked ? 
        ['2-Panel-P', '3-Panel-P', '4-Panel-P'] : 
        ['XO', 'OX', 'XOX', 'OXX', 'XXO', 'OXXO', 'XXOO', 'OOXX', 'XOOX', 'OXOX'];
    
    if (currentValue && !validOptions.includes(currentValue)) {
        select.value = '';
        updateLineItem(lineItemId, 'unit_type', '');
    }
    
    // Ensure the placeholder option is not selected when switching modes
    const placeholderOption = select.querySelector('option[value=""]');
    if (placeholderOption) {
        placeholderOption.selected = false;
    }
}

// Function to toggle privacy glass options for Sliding Glass Doors
function togglePrivacyGlassOptions(lineItemId) {
    const checkbox = document.getElementById(`privacy-glass-${lineItemId}`);
    const select = document.getElementById(`privacy-glass-select-${lineItemId}`);
    
    if (!checkbox || !select) return;
    
    const isPrivacyGlassChecked = checkbox.checked;
    
    if (isPrivacyGlassChecked) {
        // Show privacy glass dropdown
        select.style.display = 'block';
    } else {
        // Hide privacy glass dropdown and clear selection
        select.style.display = 'none';
        select.value = '';
        updateLineItem(lineItemId, 'privacy_glass', '');
    }
}

// Function to toggle tempered glass options
function toggleTemperedGlassOptions(lineItemId) {
    const checkbox = document.getElementById(`tempered-glass-${lineItemId}`);
    const select = document.getElementById(`tempered-glass-select-${lineItemId}`);

    if (!checkbox || !select) return;

    const isTemperedGlassChecked = checkbox.checked;

    if (isTemperedGlassChecked) {
        // Show tempered glass dropdown
        select.style.display = 'block';
    } else {
        // Hide tempered glass dropdown and clear selection
        select.style.display = 'none';
        select.value = '';
        updateLineItem(lineItemId, 'tempered_glass', '');
    }
}

// Function to toggle grid type options for all product types
function toggleGridTypeOptions(lineItemId) {
    const checkbox = document.getElementById(`grid-type-${lineItemId}`);
    const select = document.getElementById(`grid-type-select-${lineItemId}`);
    const verticalQty = document.getElementById(`grid-vertical-qty-${lineItemId}`);
    const horizontalQty = document.getElementById(`grid-horizontal-qty-${lineItemId}`);
    
    if (!checkbox || !select) return;
    
    const isGridTypeChecked = checkbox.checked;
    
    if (isGridTypeChecked) {
        // Show grid type dropdown
        select.style.display = 'block';
        // Show grid quantity fields
        if (verticalQty) verticalQty.style.display = 'block';
        if (horizontalQty) horizontalQty.style.display = 'block';
    } else {
        // Hide grid type dropdown and clear selection
        select.style.display = 'none';
        select.value = '';
        updateLineItem(lineItemId, 'grid_type', '');
        // Hide grid quantity fields and clear values
        if (verticalQty) {
            verticalQty.style.display = 'none';
            const verticalInput = verticalQty.querySelector('input');
            if (verticalInput) {
                verticalInput.value = '';
                updateLineItem(lineItemId, 'grid_vertical_qty', '');
            }
        }
        if (horizontalQty) {
            horizontalQty.style.display = 'none';
            const horizontalInput = horizontalQty.querySelector('input');
            if (horizontalInput) {
                horizontalInput.value = '';
                updateLineItem(lineItemId, 'grid_horizontal_qty', '');
            }
        }
    }
}

// Function to toggle ext trim options for all product types
function toggleExtTrimOptions(lineItemId) {
    const checkbox = document.getElementById(`ext-trim-${lineItemId}`);
    const select = document.getElementById(`ext-trim-select-${lineItemId}`);
    
    if (!checkbox || !select) return;
    
    const isExtTrimChecked = checkbox.checked;
    
    if (isExtTrimChecked) {
        // Show ext trim dropdown
        select.style.display = 'block';
    } else {
        // Hide ext trim dropdown and clear selection
        select.style.display = 'none';
        select.value = '';
        updateLineItem(lineItemId, 'ext_trim', '');
    }
}

// Function to toggle int trim options for Sliding Glass Doors
function toggleIntTrimOptions(lineItemId) {
    const checkbox = document.getElementById(`int-trim-${lineItemId}`);
    const select = document.getElementById(`int-trim-select-${lineItemId}`);
    
    if (!checkbox || !select) return;
    
    const isIntTrimChecked = checkbox.checked;
    
    if (isIntTrimChecked) {
        // Show int trim dropdown
        select.style.display = 'block';
    } else {
        // Hide int trim dropdown and clear selection
        select.style.display = 'none';
        select.value = '';
        updateLineItem(lineItemId, 'int_trim', '');
    }
}