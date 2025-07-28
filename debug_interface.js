// Debug script to check line number population
console.log("🔍 Debugging line number population...");

// Check if groupedLines is being created
function debugGroupedLines(groupedLines) {
    console.log("📊 Grouped Lines:", groupedLines);
    console.log("📈 Number of unique items:", Object.keys(groupedLines).length);
    
    Object.entries(groupedLines).forEach(([key, item], index) => {
        console.log(`Line ${index + 1}: ${key}`, item);
    });
}

// Add this to the displayMeasureSheet function after groupedLines is created
// debugGroupedLines(groupedLines); 