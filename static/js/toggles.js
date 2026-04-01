/**
 * Toggles JavaScript
 * Handles Yes/No toggle functionality and conditional section visibility
 */

function initializeYesNoToggles() {
    // Add click event listeners to all toggle buttons
    document.querySelectorAll('.toggle-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const target = this.getAttribute('data-target');
            const value = this.getAttribute('data-value');
            
            // Update active state
            const toggleGroup = this.parentElement;
            toggleGroup.querySelectorAll('.toggle-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Show/hide dropdown based on selection
            if (target === 'windowType') {
                const dropdown = document.getElementById('windowTypeDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
                
                // Clear material selection when changing to "No"
                if (value === 'no') {
                    const materialSelect = document.getElementById('defaultWindowType');
                    if (materialSelect) {
                        materialSelect.value = '';
                    }
                }
                
                // Update existing line items when material selection changes
                if (typeof updateMaterialDropdowns === 'function') {
                    updateMaterialDropdowns();
                }
            } else if (target === 'windowInstallation') {
                const dropdown = document.getElementById('windowInstallationDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'windowGlass') {
                const dropdown = document.getElementById('windowGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'windowColor') {
                const dropdown = document.getElementById('windowColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'windowGlassMakeUp') {
                const dropdown = document.getElementById('windowGlassMakeUpDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'windowGlassColor') {
                const dropdown = document.getElementById('windowGlassColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'windowPrivacyGlass') {
                const dropdown = document.getElementById('windowPrivacyGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'windowTemperedGlass') {
                const dropdown = document.getElementById('windowTemperedGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorGlass') {
                const dropdown = document.getElementById('doorGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';

            } else if (target === 'doorHardware') {
                const dropdown = document.getElementById('doorHardwareDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorFinish') {
                const dropdown = document.getElementById('doorFinishDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorFrameColor') {
                const dropdown = document.getElementById('doorFrameColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorGlassMakeUp') {
                const dropdown = document.getElementById('doorGlassMakeUpDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorGlassColor') {
                const dropdown = document.getElementById('doorGlassColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorPrivacyGlass') {
                const dropdown = document.getElementById('doorPrivacyGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorTemperedGlass') {
                const dropdown = document.getElementById('doorTemperedGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorFrameColor') {
                const dropdown = document.getElementById('doorFrameColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'doorType') {
                const dropdown = document.getElementById('doorTypeDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
                
                // Clear material selection when changing to "No"
                if (value === 'no') {
                    const materialSelect = document.getElementById('defaultDoorType');
                    if (materialSelect) {
                        materialSelect.value = '';
                    }
                }
                
                // Update existing line items when material selection changes
                if (typeof updateMaterialDropdowns === 'function') {
                    updateMaterialDropdowns();
                }
            } else if (target === 'swingDoorHardware') {
                const dropdown = document.getElementById('swingDoorHardwareDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorGlassMakeUp') {
                const dropdown = document.getElementById('swingDoorGlassMakeUpDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorGlassColor') {
                const dropdown = document.getElementById('swingDoorGlassColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorPrivacyGlass') {
                const dropdown = document.getElementById('swingDoorPrivacyGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorTemperedGlass') {
                const dropdown = document.getElementById('swingDoorTemperedGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorFrameColor') {
                const dropdown = document.getElementById('swingDoorFrameColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorMaterial') {
                const dropdown = document.getElementById('swingDoorMaterialDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorGlassRating') {
                const dropdown = document.getElementById('swingDoorGlassRatingDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorHardware') {
                const dropdown = document.getElementById('specialtyDoorHardwareDropdown');
                if (dropdown) {
                    dropdown.style.display = value === 'yes' ? 'block' : 'none';
                    // Don't clear the value when hiding - preserve it for saving
                }
            } else if (target === 'specialtyDoorGlassMakeUp') {
                const dropdown = document.getElementById('specialtyDoorGlassMakeUpDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorGlassColor') {
                const dropdown = document.getElementById('specialtyDoorGlassColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorPrivacyGlass') {
                const dropdown = document.getElementById('specialtyDoorPrivacyGlassDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorTemperedGlass') {
                const dropdown = document.getElementById('specialtyDoorTemperedGlassDropdown');
                if (dropdown) {
                    dropdown.style.display = value === 'yes' ? 'block' : 'none';
                    // Don't clear the value when hiding - preserve it for saving
                }
            } else if (target === 'specialtyDoorMaterial') {
                const dropdown = document.getElementById('specialtyDoorMaterialDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorGlassRating') {
                const dropdown = document.getElementById('specialtyDoorGlassRatingDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorFrameColor') {
                const dropdown = document.getElementById('specialtyDoorFrameColorDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorPrefinished') {
                const dropdown = document.getElementById('swingDoorPrefinishedDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'specialtyDoorPrefinished') {
                const dropdown = document.getElementById('specialtyDoorPrefinishedDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'swingDoorBorePrep') {
                // Find all bore prep dropdowns (there might be multiple)
                const dropdowns = document.querySelectorAll('#swingDoorBorePrepDropdown');
                dropdowns.forEach(dropdown => {
                    dropdown.style.display = value === 'yes' ? 'block' : 'none';
                });
            } else if (target === 'specialtyDoorBorePrep') {
                const dropdown = document.getElementById('specialtyDoorBorePrepDropdown');
                dropdown.style.display = value === 'yes' ? 'block' : 'none';
            } else if (target === 'containsWindows') {
                toggleConditionalSection('windowDefaultsSection', value === 'yes');
                toggleConditionalSection('manufacturersSection', value === 'yes');
                updateProductButtons();
                // Update product group visibility when Windows toggle changes
                if (typeof updateProductGroupVisibility === 'function') {
                    updateProductGroupVisibility([]);
                }
                // Also call the main conditional visibility function
                if (typeof applyConditionalSectionVisibility === 'function') {
                    applyConditionalSectionVisibility();
                }
            } else if (target === 'containsSlidingDoors') {
                toggleConditionalSection('slidingDoorDefaultsSection', value === 'yes');
                updateProductButtons();
                // Update product group visibility when Sliding Doors toggle changes
                if (typeof updateProductGroupVisibility === 'function') {
                    updateProductGroupVisibility([]);
                }
                // Also call the main conditional visibility function
                if (typeof applyConditionalSectionVisibility === 'function') {
                    applyConditionalSectionVisibility();
                }
            } else if (target === 'containsSwingDoors') {
                toggleConditionalSection('swingDoorDefaultsSection', value === 'yes');
                updateProductButtons();
                // Ensure Swing Door defaults are visible when toggled to yes
                if (value === 'yes') {
                    ensureSwingDoorDefaultsVisible();
                }
                // Update product group visibility when Swing Doors toggle changes
                if (typeof updateProductGroupVisibility === 'function') {
                    updateProductGroupVisibility([]);
                }
                // Also call the main conditional visibility function
                if (typeof applyConditionalSectionVisibility === 'function') {
                    applyConditionalSectionVisibility();
                }
            } else if (target === 'containsSpecialtyDoors') {
                toggleConditionalSection('specialtyDoorDefaultsSection', value === 'yes');
                updateProductButtons();
                // Update product group visibility when Specialty Doors toggle changes
                if (typeof updateProductGroupVisibility === 'function') {
                    updateProductGroupVisibility([]);
                }
                // Also call the main conditional visibility function
                if (typeof applyConditionalSectionVisibility === 'function') {
                    applyConditionalSectionVisibility();
                }
            }
        });
    });
}

// Helper function to toggle conditional sections
function toggleConditionalSection(sectionId, show) {
    const section = document.getElementById(sectionId);
    if (section) {
        if (show) {
            section.classList.remove('hidden');
        } else {
            section.classList.add('hidden');
        }
    }
}

// Helper function to update product buttons based on toggles
function updateProductButtons() {
    const windowsToggle = document.querySelector('[data-target="containsWindows"].active');
    const slidingDoorsToggle = document.querySelector('[data-target="containsSlidingDoors"].active');
    const swingDoorsToggle = document.querySelector('[data-target="containsSwingDoors"].active');
    const specialtyDoorsToggle = document.querySelector('[data-target="containsSpecialtyDoors"].active');
    
    const windowsEnabled = windowsToggle && windowsToggle.getAttribute('data-value') === 'yes';
    const slidingDoorsEnabled = slidingDoorsToggle && slidingDoorsToggle.getAttribute('data-value') === 'yes';
    const swingDoorsEnabled = swingDoorsToggle && swingDoorsToggle.getAttribute('data-value') === 'yes';
    const specialtyDoorsEnabled = specialtyDoorsToggle && specialtyDoorsToggle.getAttribute('data-value') === 'yes';
    
    // Get all product buttons
    const windowBtn = document.querySelector('.product-btn[onclick*="Windows"]');
    const slidingDoorBtn = document.querySelector('.product-btn[onclick*="Sliding Glass Door"]');
    const swingDoorBtn = document.querySelector('.product-btn[onclick*="Swing Door"]');
    const specialtyDoorBtn = document.querySelector('.product-btn[onclick*="Specialty Door"]');
    
    // Enable/disable buttons based on toggles
    if (windowBtn) {
        windowBtn.disabled = !windowsEnabled;
        windowBtn.style.opacity = windowsEnabled ? '1' : '0.5';
        windowBtn.style.cursor = windowsEnabled ? 'pointer' : 'not-allowed';
    }
    
    if (slidingDoorBtn) {
        slidingDoorBtn.disabled = !slidingDoorsEnabled;
        slidingDoorBtn.style.opacity = slidingDoorsEnabled ? '1' : '0.5';
        slidingDoorBtn.style.cursor = slidingDoorsEnabled ? 'pointer' : 'not-allowed';
    }
    
    if (swingDoorBtn) {
        swingDoorBtn.disabled = !swingDoorsEnabled;
        swingDoorBtn.style.opacity = swingDoorsEnabled ? '1' : '0.5';
        swingDoorBtn.style.cursor = swingDoorsEnabled ? 'pointer' : 'not-allowed';
    }
    
    if (specialtyDoorBtn) {
        specialtyDoorBtn.disabled = !specialtyDoorsEnabled;
        specialtyDoorBtn.style.opacity = specialtyDoorsEnabled ? '1' : '0.5';
        specialtyDoorBtn.style.cursor = specialtyDoorsEnabled ? 'pointer' : 'not-allowed';
    }
}

// Initialize product buttons on page load
function initializeProductButtons() {
    // Also ensure Swing Door defaults are visible if needed
    setTimeout(() => {
        ensureSwingDoorDefaultsVisible();
    }, 100);
    // Set initial state - all buttons should be disabled by default
    const windowBtn = document.querySelector('.product-btn[onclick*="Windows"]');
    const slidingDoorBtn = document.querySelector('.product-btn[onclick*="Sliding Glass Door"]');
    const swingDoorBtn = document.querySelector('.product-btn[onclick*="Swing Door"]');
    const specialtyDoorBtn = document.querySelector('.product-btn[onclick*="Specialty Door"]');
    
    if (windowBtn) {
        windowBtn.disabled = true;
        windowBtn.style.opacity = '0.5';
        windowBtn.style.cursor = 'not-allowed';
    }
    
    if (slidingDoorBtn) {
        slidingDoorBtn.disabled = true;
        slidingDoorBtn.style.opacity = '0.5';
        slidingDoorBtn.style.cursor = 'not-allowed';
    }
    
    if (swingDoorBtn) {
        swingDoorBtn.disabled = true;
        swingDoorBtn.style.opacity = '0.5';
        swingDoorBtn.style.cursor = 'not-allowed';
    }
    
    if (specialtyDoorBtn) {
        specialtyDoorBtn.disabled = true;
        specialtyDoorBtn.style.opacity = '0.5';
        specialtyDoorBtn.style.cursor = 'not-allowed';
    }
}

// Function to ensure Swing Door defaults are visible when needed
function ensureSwingDoorDefaultsVisible() {
    const swingDoorToggle = document.querySelector('[data-target="containsSwingDoors"].active');
    const swingDoorDefaultsSection = document.getElementById('swingDoorDefaultsSection');
    
    if (swingDoorToggle && swingDoorToggle.getAttribute('data-value') === 'yes') {
        if (swingDoorDefaultsSection) {
            swingDoorDefaultsSection.classList.remove('hidden');
        }
    }
}

// Export functions to global scope
window.initializeYesNoToggles = initializeYesNoToggles;
window.initializeProductButtons = initializeProductButtons;
window.updateProductButtons = updateProductButtons;
window.toggleConditionalSection = toggleConditionalSection;
window.ensureSwingDoorDefaultsVisible = ensureSwingDoorDefaultsVisible; 