/**
 * Materials JavaScript
 * Handles dynamic material loading and filtering functionality
 */

// Function to load materials from API
async function loadMaterials() {
    try {
        // Load window materials
        const windowMaterialsResponse = await fetch('/materials/frame/window');
        if (windowMaterialsResponse.ok) {
            const windowMaterials = await windowMaterialsResponse.json();
            populateMaterialDropdown('defaultWindowType', windowMaterials);
        }
        
        // Load door materials
        const doorMaterialsResponse = await fetch('/materials/frame/door');
        if (doorMaterialsResponse.ok) {
            const doorMaterials = await doorMaterialsResponse.json();
            populateMaterialDropdown('defaultDoorType', doorMaterials);
        }
    } catch (error) {
        console.error('Error loading materials:', error);
        // Fallback to hardcoded materials
        populateMaterialDropdown('defaultWindowType', ['Vinyl', 'Aluminum']);
        populateMaterialDropdown('defaultDoorType', ['Vinyl', 'Aluminum']);
    }
}

// Function to populate material dropdown
function populateMaterialDropdown(selectId, materials) {
    const select = document.getElementById(selectId);
    if (select) {
        // Clear existing options except the first one
        while (select.children.length > 1) {
            select.removeChild(select.lastChild);
        }
        
        // Add new material options
        materials.forEach(material => {
            const option = document.createElement('option');
            option.value = material;
            option.textContent = material;
            select.appendChild(option);
        });
    }
}

// Function to handle material selection and filter product lines
async function handleMaterialSelection(material, category = 'window') {
    if (!material) return;
    
    try {
        // Store the selection
        userSelections.selectedWindowMaterial = material;
        userSelections.windowSameMaterial = true;
        
        console.log(`Filtering product lines for ${material} ${category}`);
        
        // Fetch filtered product lines
        const response = await fetch(`/product-lines/filter?material=${encodeURIComponent(material)}&unit_type_category=${category}`);
        if (response.ok) {
            const productLines = await response.json();
            userSelections.filteredProductLines = productLines;
            
            console.log('Filtered product lines:', productLines);
            
            // Update vendor dropdown with filtered vendors
            await updateVendorDropdown(material, category);
            
            // Update unit type dropdown with filtered unit types
            await updateUnitTypeDropdown(material, category);
            
            // Store in session storage for persistence
            sessionStorage.setItem('userSelections', JSON.stringify(userSelections));
            
        } else {
            console.error('Failed to fetch filtered product lines');
        }
    } catch (error) {
        console.error('Error filtering product lines:', error);
    }
}

// Function to update vendor dropdown with filtered vendors
async function updateVendorDropdown(material, category) {
    try {
        const response = await fetch(`/product-lines/vendors?material=${encodeURIComponent(material)}&unit_type_category=${category}`);
        if (response.ok) {
            const vendors = await response.json();
            userSelections.filteredVendors = vendors;
            
            // Update the vendor dropdown
            const vendorSelect = document.getElementById('defaultWindowVendor');
            if (vendorSelect) {
                // Clear existing options except the first one
                while (vendorSelect.children.length > 1) {
                    vendorSelect.removeChild(vendorSelect.lastChild);
                }
                
                // Add filtered vendor options
                vendors.forEach(vendor => {
                    const option = document.createElement('option');
                    option.value = vendor;
                    option.textContent = vendor;
                    vendorSelect.appendChild(option);
                });
            }
        }
    } catch (error) {
        console.error('Error updating vendor dropdown:', error);
    }
}

// Function to update unit type dropdown with filtered unit types
async function updateUnitTypeDropdown(material, category) {
    try {
        const response = await fetch(`/product-lines/unit-types?material=${encodeURIComponent(material)}&unit_type_category=${category}`);
        if (response.ok) {
            const unitTypes = await response.json();
            userSelections.filteredUnitTypes = unitTypes;
            
            console.log('Filtered unit types:', unitTypes);
            
            // Note: This would update unit type dropdowns in the line items section
            // For now, we'll just store the data for future use
        }
    } catch (error) {
        console.error('Error updating unit type dropdown:', error);
    }
} 