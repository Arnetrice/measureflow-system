/**
 * Browser Console Diagnostic Script
 *
 * Run this in your browser console when you have measure sheet 1052 loaded
 * and after adding a new line item but BEFORE saving.
 *
 * Instructions:
 * 1. Load measure sheet 1052
 * 2. Add a new line item (Windows or Specialty Door)
 * 3. Open Dev Tools Console (F12 → Console tab)
 * 4. Copy and paste this entire script into the console
 * 5. Press Enter
 * 6. Copy all the output and send it to me
 */

console.log("=".repeat(80));
console.log("DIAGNOSTIC REPORT - Line Items Investigation");
console.log("=".repeat(80));

// 1. Check window.lineItems
console.log("\n1. window.lineItems Array:");
console.log(`   Length: ${window.lineItems ? window.lineItems.length : 'UNDEFINED'}`);
if (window.lineItems && window.lineItems.length > 0) {
    console.log(`   Line Items:`);
    window.lineItems.forEach((item, idx) => {
        console.log(`      [${idx}] ID:${item.id}, Product:${item.product_type}, Room:${item.room}, line_item_number:${item.line_item_number}`);
    });
} else {
    console.log(`   ❌ window.lineItems is empty or undefined!`);
}

// 2. Check window.lineItemCounter
console.log(`\n2. window.lineItemCounter: ${window.lineItemCounter}`);

// 3. Check window.accordionPanels
console.log(`\n3. window.accordionPanels:`);
console.log(`   Length: ${window.accordionPanels ? window.accordionPanels.length : 'UNDEFINED'}`);

// 4. Check the toggle states
console.log(`\n4. Product Type Toggle States:`);
const windowsToggle = document.querySelector('[data-target="containsWindows"].active');
const sgdToggle = document.querySelector('[data-target="containsSlidingDoors"].active');
const swingDoorToggle = document.querySelector('[data-target="containsSwingDoors"].active');
const specDoorToggle = document.querySelector('[data-target="containsSpecialtyDoors"].active');

console.log(`   Windows: ${windowsToggle ? windowsToggle.getAttribute('data-value') : 'NO ACTIVE BUTTON'}`);
console.log(`   Sliding Glass Door: ${sgdToggle ? sgdToggle.getAttribute('data-value') : 'NO ACTIVE BUTTON'}`);
console.log(`   Swing Door: ${swingDoorToggle ? swingDoorToggle.getAttribute('data-value') : 'NO ACTIVE BUTTON'}`);
console.log(`   Specialty Door: ${specDoorToggle ? specDoorToggle.getAttribute('data-value') : 'NO ACTIVE BUTTON'}`);

// 5. Check button states
console.log(`\n5. Add Product Button States:`);
const windowsBtn = document.querySelector('button[onclick*="Windows"]');
const sgdBtn = document.querySelector('button[onclick*="Sliding Glass Door"]');
const swingDoorBtn = document.querySelector('button[onclick*="Swing Door"]');
const specDoorBtn = document.querySelector('button[onclick*="Specialty Door"]');

console.log(`   Windows Button: disabled=${windowsBtn?.disabled}, opacity=${windowsBtn?.style.opacity}`);
console.log(`   SGD Button: disabled=${sgdBtn?.disabled}, opacity=${sgdBtn?.style.opacity}`);
console.log(`   Swing Door Button: disabled=${swingDoorBtn?.disabled}, opacity=${swingDoorBtn?.style.opacity}`);
console.log(`   Specialty Door Button: disabled=${specDoorBtn?.disabled}, opacity=${specDoorBtn?.style.opacity}`);

// 6. Test collectFormData
console.log(`\n6. Testing collectFormData():`);
try {
    if (typeof collectFormData === 'function') {
        const formData = collectFormData();
        console.log(`   Form data collected successfully`);
        console.log(`   line_items length: ${formData.line_items ? formData.line_items.length : 'UNDEFINED'}`);
        console.log(`   includes_windows: ${formData.includes_windows}`);
        console.log(`   includes_sgd: ${formData.includes_sgd}`);
        console.log(`   includes_swing_door: ${formData.includes_swing_door}`);
        console.log(`   includes_spec_door: ${formData.includes_spec_door}`);

        // Show line items in form data
        if (formData.line_items && formData.line_items.length > 0) {
            console.log(`   Line items in formData:`);
            formData.line_items.forEach((item, idx) => {
                console.log(`      [${idx}] Product:${item.product_type}, Room:${item.room}`);
            });
        }
    } else {
        console.log(`   ❌ collectFormData function not found!`);
    }
} catch (e) {
    console.log(`   ❌ Error calling collectFormData: ${e.message}`);
}

// 7. Check measure sheet ID
console.log(`\n7. Current Measure Sheet:`);
const measureSheetId = document.getElementById('measureSheetId')?.value;
console.log(`   Measure Sheet ID: ${measureSheetId || 'NOT SET'}`);
console.log(`   window.currentMeasureSheetId: ${window.currentMeasureSheetId || 'NOT SET'}`);

console.log("\n" + "=".repeat(80));
console.log("END DIAGNOSTIC REPORT");
console.log("=".repeat(80));
