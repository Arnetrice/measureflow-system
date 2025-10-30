/**
 * Accordion JavaScript
 * Handles accordion panel behavior (expand/collapse, duplicate, remove)
 * All line item logic is now in line_items.js
 */

// Configuration for accordion behavior
const ACCORDION_CONFIG = {
    enableAutoCollapse: true,  // Only allow one panel expanded at a time
    autoExpandNew: false,      // DO NOT auto-expand newly added panels - start collapsed
    smoothAnimation: true      // Enable smooth expand/collapse animations
};

// Function to toggle accordion panel expand/collapse
function toggleAccordion(panelId, event) {
    // Prevent event bubbling
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    

    
    console.log('Toggling accordion panel:', panelId);
    console.log('Event target:', event ? event.target : 'No event');
    console.log('Current target:', event ? event.currentTarget : 'No event');
    
    const panel = document.getElementById(panelId);
    if (!panel) {
        console.error('Panel not found:', panelId);
        return;
    }
    
    console.log('Found panel:', panel);
    console.log('Panel ID:', panel.id);
    console.log('Panel classes:', panel.className);
    
    const content = panel.querySelector('.accordion-content');
    const toggleBtn = panel.querySelector('.accordion-toggle');
    
    if (!content || !toggleBtn) {
        console.error('Accordion elements not found for panel:', panelId);
        console.log('Content found:', !!content);
        console.log('Toggle button found:', !!toggleBtn);
        return;
    }
    
    const isCurrentlyActive = content.classList.contains('active');
    console.log('Panel', panelId, 'is currently active:', isCurrentlyActive);
    
    // If auto-collapse is enabled, collapse all other panels first
    if (ACCORDION_CONFIG.enableAutoCollapse && !isCurrentlyActive) {
        const allPanels = document.querySelectorAll('.accordion-panel');
        console.log('Found', allPanels.length, 'total panels');
        
        allPanels.forEach((otherPanel, index) => {
            console.log(`Panel ${index}:`, otherPanel.id, 'vs target:', panelId);
            if (otherPanel.id !== panelId) {
                const otherContent = otherPanel.querySelector('.accordion-content');
                const otherToggleBtn = otherPanel.querySelector('.accordion-toggle');
                
                if (otherContent && otherContent.classList.contains('active')) {
                    console.log('Collapsing other panel:', otherPanel.id);
                    otherContent.classList.remove('active');
                    if (otherToggleBtn) {
                        otherToggleBtn.innerHTML = '▶';
                    }
                }
            }
        });
    }
    
    // Toggle current panel
    if (isCurrentlyActive) {
        console.log('Collapsing panel:', panelId);
        content.classList.remove('active');
        toggleBtn.innerHTML = '▶';
    } else {
        console.log('Expanding panel:', panelId);
        content.classList.add('active');
        toggleBtn.innerHTML = '▼';
    }
}

// Function to expand a specific panel
function expandPanel(panelId) {
    const content = document.querySelector(`#${panelId} .accordion-content`);
    const toggleBtn = document.querySelector(`#${panelId} .accordion-toggle`);
    
    if (content && toggleBtn) {
        content.classList.add('active');
        toggleBtn.innerHTML = '▼';
    }
}

// Function to collapse a specific panel
function collapsePanel(panelId) {
    const content = document.querySelector(`#${panelId} .accordion-content`);
    const toggleBtn = document.querySelector(`#${panelId} .accordion-toggle`);
    
    if (content && toggleBtn) {
        content.classList.remove('active');
        toggleBtn.innerHTML = '▶';
    }
}

// Function to collapse all panels
function collapseAllPanels() {
    const allPanels = document.querySelectorAll('.accordion-content');
    const allToggleBtns = document.querySelectorAll('.accordion-toggle');
    
    allPanels.forEach(panel => {
        panel.classList.remove('active');
    });
    
    allToggleBtns.forEach(btn => {
        btn.innerHTML = '▶';
    });
}

// Function to expand all panels
function expandAllPanels() {
    const allPanels = document.querySelectorAll('.accordion-content');
    const allToggleBtns = document.querySelectorAll('.accordion-toggle');
    
    allPanels.forEach(panel => {
        panel.classList.add('active');
    });
    
    allToggleBtns.forEach(btn => {
        btn.innerHTML = '▼';
    });
}

// Function to scroll to a specific panel
function scrollToPanel(panelId) {
    const panel = document.getElementById(panelId);
    if (panel) {
        panel.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });
    }
}

// Function to handle section toggles (for form sections, not accordion panels)
function toggleSection(sectionId) {
    const content = document.getElementById(`${sectionId}Content`);
    const toggleBtn = document.querySelector(`[onclick*="${sectionId}"] .section-toggle`);
    
    if (!content || !toggleBtn) {
        console.error('Section elements not found for:', sectionId);
        return;
    }
    
    const isCurrentlyActive = content.style.display !== 'none';
    
    if (isCurrentlyActive) {
        content.style.display = 'none';
        toggleBtn.innerHTML = '▶';
    } else {
        content.style.display = 'block';
        toggleBtn.innerHTML = '▼';
    }
}

// Export functions to global scope
window.toggleAccordion = toggleAccordion;
window.expandPanel = expandPanel;
window.collapsePanel = collapsePanel;
window.collapseAllPanels = collapseAllPanels;
window.expandAllPanels = expandAllPanels;
window.scrollToPanel = scrollToPanel;
window.toggleSection = toggleSection; 