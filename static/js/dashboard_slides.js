document.addEventListener("DOMContentLoaded", function () {
    let slides = [];
    let currentSlideIndex = 0;
    let isTransitioning = false; // ✅ Now globally accessible

    async function fetchSlides() {
        try {
            console.log("🔄 Fetching slides...");
    
            const response = await fetch("/api/slides");
            if (!response.ok) {
                throw new Error(`HTTP error! Status: ${response.status}`);
            }
    
            slides = await response.json();
            console.log("✅ Slides received:", slides);
    
            // 🚨 Ensure slides are valid before updating
            if (!Array.isArray(slides) || slides.length === 0) {
                console.error("🚨 No slides received! Skipping update.");
                return;
            }
    
            if (!slides[0] || !slides[0].id) {
                console.warn("⚠️ Warning: First slide is empty or invalid. Skipping update.");
                return;
            }
    
            // ✅ Keep the current slide active instead of resetting to Slide 1
            updateSlide(currentSlideIndex);
            console.log(`✅ Fetch complete, keeping slide ${currentSlideIndex} active.`);

    
        } catch (error) {
            console.error("❌ Error fetching slides:", error);
        }
    }
    


    function updateSlide(index) {
        // 🚨 Prevent running updateSlide if no slides are available
        if (!slides || slides.length === 0) {
            console.error("❌ No slides available to display. Skipping update.");
            return;
        }
    
        // ✅ Ensure index is within bounds
        if (index < 0 || index >= slides.length) {
            console.warn("⚠️ Invalid slide index:", index);
            return;
        }
    
        // ✅ Assign slideData only if slides exist
        const slideData = slides[index];
    
        if (!slideData || !slideData.id) {
            console.warn("⚠️ Warning: Slide data is missing or undefined. Skipping update.");
            return;
        }
    
        console.log(`📝 Updating Slide: ${slideData.id}`);
        
        const slideContainer = document.querySelector(".slide_show_container");
        if (!slideContainer) {
            console.error("❌ Slide container not found.");
            return;
        }


        const slideTop = document.querySelector(".slide-top");
        const slideMiddle = document.querySelector(".slide-middle");
        const slideBottom = document.querySelector(".slide-bottom");
    
        if (!slideMiddle || !slideTop || !slideBottom) {
            console.error("❌ Slide containers not found.");
            return;
        }
  
    
        // ✅ Ensure the slideshow container is visible
        slideContainer.style.opacity = "1";
    
        // ✅ Reset content
        slideMiddle.className = "slide-middle"; 
        slideMiddle.innerHTML = "";
    
        // ✅ Set title and footer
        slideTop.innerHTML = slideData.title || "Untitled";
        slideBottom.innerHTML = "STH WINDOWS & DOORS";


        /** ==============================
         * ✅ Slide 1: Installs & Vendor Deliveries
         * ============================== */
        if (parseInt(slideData.id) === 1) {
            slideMiddle.classList.add("two-column-layout");
    
            let leftColumn = document.createElement("div");
            leftColumn.classList.add("left-content");
    
            let rightColumn = document.createElement("div");
            rightColumn.classList.add("right-content");
    
            // ✅ LEFT CONTENT (Grouped by Date & Vendor)
            if (slideData.left_content && slideData.left_content.length > 1) {
                let groupedData = {};
    
                slideData.left_content.slice(1).forEach((row) => {
                    if (row.length >= 2) {
                        let rawDate = row[0];
                        let vendor = row[1];
                        let project = row.slice(2).join(", "); // ✅ Get all project details
    
                        let dateObj = new Date(rawDate);
                        let formattedDate = dateObj.toLocaleDateString("en-US", { month: "numeric", day: "numeric" });
                        let dayOfWeek = dateObj.toLocaleDateString("en-US", { weekday: "long" });
                        let formattedKey = `${dayOfWeek} ${formattedDate}`;
    
                        if (!groupedData[formattedKey]) {
                            groupedData[formattedKey] = {};
                        }
    
                        if (!groupedData[formattedKey][vendor]) {
                            groupedData[formattedKey][vendor] = [];
                        }
    
                        groupedData[formattedKey][vendor].push(project);
                    }
                });
    
                let tableTitle = document.createElement("div");
                tableTitle.classList.add("slide-table-title");
                tableTitle.textContent = "Recent & Upcoming Deliveries";
                leftColumn.appendChild(tableTitle);
    
                Object.entries(groupedData).forEach(([date, vendors]) => {
                    let dateElement = document.createElement("div");
                    dateElement.classList.add("date-header");
                    dateElement.textContent = date;
                    leftColumn.appendChild(dateElement);
    
                    Object.entries(vendors).forEach(([vendor, projects]) => {
                        let vendorElement = document.createElement("div");
                        vendorElement.classList.add("slide-date"); 
                        vendorElement.textContent = vendor;
                        leftColumn.appendChild(vendorElement);
    
                        projects.forEach((project) => {
                            let projectElement = document.createElement("div");
                            projectElement.classList.add("date-content");
                            projectElement.textContent = project;
                            leftColumn.appendChild(projectElement);
                        });
                    });
                });
            }
    
            // ✅ RIGHT CONTENT (Table Format)
            if (slideData.right_content && slideData.right_content.length > 0) {
                let table = document.createElement("table");
                table.classList.add("project-table");
    
                let thead = document.createElement("thead");
                let headerRow = document.createElement("tr");
    
                ["Current & Scheduled Installs", "Project #"].forEach((headerText) => {
                    let th = document.createElement("th");
                    th.textContent = headerText;
                    headerRow.appendChild(th);
                });
    
                thead.appendChild(headerRow);
                table.appendChild(thead);
    
                let tbody = document.createElement("tbody");
    
                slideData.right_content.forEach((row) => {
                    if (row.length >= 2) {
                        let tr = document.createElement("tr");
    
                        row.forEach((cell) => {
                            let td = document.createElement("td");
                            td.textContent = cell;
                            tr.appendChild(td);
                        });
    
                        tbody.appendChild(tr);
                    }
                });
    
                table.appendChild(tbody);
                rightColumn.appendChild(table);
            }
    
            // ✅ Append both columns back to slideMiddle
            slideMiddle.appendChild(leftColumn);
            slideMiddle.appendChild(rightColumn);
        }
    
        /** ==============================
         * ✅ Slide 2: Appointments Recent & Future (Calendar)
         * ============================== */
        if (parseInt(slideData.id) === 2) {  
            slideMiddle.classList.add("calendar-layout");
        
            let calendarContainer = document.createElement("div");
            calendarContainer.id = "calendar";
            slideMiddle.appendChild(calendarContainer);
        
            calendarContainer.innerHTML = "";
            calendarContainer.classList.add("calendar-horizontal");  
            calendarContainer.style.display = "flex"; 
            calendarContainer.style.flexDirection = "row"; 
            calendarContainer.style.justifyContent = "space-between"; 
            calendarContainer.style.width = "100%"; 
            calendarContainer.style.overflowX = "auto";
        
            let daysOfWeek = slideData.left_content;
        
            if (!Array.isArray(daysOfWeek) || daysOfWeek.length === 0) {
                console.warn("⚠️ No calendar data found in API response.");
                return;
            }
        
            daysOfWeek.forEach(day => {
                let dayColumn = document.createElement("div");
                dayColumn.classList.add("calendar-day-column");
        
                let dayHeader = document.createElement("div");
                dayHeader.classList.add("calendar-day-header");
                dayHeader.textContent = day.day;
        
                let dateHeader = document.createElement("div");
                dateHeader.classList.add("calendar-date-header");
                dateHeader.textContent = day.date;
        
                dayColumn.appendChild(dayHeader);
                dayColumn.appendChild(dateHeader);
        
                // ✅ Ensure there are events before looping
                if (Array.isArray(day.events) && day.events.length > 0) {
                    day.events.forEach(event => {
                        let eventDiv = document.createElement("div");
                        eventDiv.classList.add("calendar-event");
        
                        // ✅ Apply Custom Colors for Specific Owners
                        if (event.owner && typeof event.owner === "string") {
                            let ownerLower = event.owner.toLowerCase();
                            if (ownerLower === "rafa") {
                                eventDiv.classList.add("event-rafa");
                            } else if (ownerLower === "brooks") {
                                eventDiv.classList.add("event-brooks");
                            } else if (ownerLower === "sean") {
                                eventDiv.classList.add("event-sean");
                            } else {
                                eventDiv.classList.add("event-default"); // ✅ Default color for unrecognized owners
                            }
                        }
        
                        // ✅ Properly formatted innerHTML
                        eventDiv.innerHTML = `<span class="event-time">${event.details}</span>`;
        
                        dayColumn.appendChild(eventDiv);
                    });
                } else {
                    // ✅ Handle empty events for a day
                    let noEventDiv = document.createElement("div");
                    noEventDiv.classList.add("no-event");
                    noEventDiv.textContent = "No events scheduled";
                    dayColumn.appendChild(noEventDiv);
                }
        
                calendarContainer.appendChild(dayColumn);
            });
        
            return;
        }
        
    
        /** ==============================
         * ✅ Slide 3: Current Jobs - Work In Progress (Three Columns)
         * ============================== */
        if (parseInt(slideData.id) === 3) {
            slideMiddle.classList.add("three-column-layout");
    
            let columnContainer = document.createElement("div");
            columnContainer.classList.add("three-column-container");
    
            if (!Array.isArray(slideData.left_content) || slideData.left_content.length === 0) {
                console.warn("⚠️ No data found for Slide 3.");
                return;
            }
    
            let totalRows = slideData.left_content.length;
            let rowsPerColumn = Math.ceil(totalRows / 3);
    
            for (let colIndex = 0; colIndex < 3; colIndex++) {
                let columnDiv = document.createElement("div");
                columnDiv.classList.add("three-column");
    
                let start = colIndex * rowsPerColumn;
                let end = start + rowsPerColumn;
    
                for (let i = start; i < end && i < totalRows; i++) {
                    let rowData = slideData.left_content[i];
                    let rowElement = document.createElement("div");
                    rowElement.classList.add("column-row");
                    // rowElement.textContent = ${rowData[0]} - ${rowData[1]};
                    rowElement.innerHTML = `${rowData[0]} <span class="align-right">${rowData[1]}</span>`;
                    columnDiv.appendChild(rowElement);
                }
    
                columnContainer.appendChild(columnDiv);
            }
    
            slideMiddle.appendChild(columnContainer);
        }

        // let outgoingSlide = document.querySelector(".slide.active");
        // let newSlide = document.createElement("div");
        // newSlide.classList.add("slide", "active", "wipe-in");

        // // ✅ Apply transition effect to `.slide_show_container`
        // slideContainer.classList.add("wipe-in");

        // setTimeout(() => {
        //     slideContainer.classList.remove("wipe-in");
        // }, 800);


        // if (outgoingSlide) {
        //     outgoingSlide.classList.add("wipe-out");
        //     setTimeout(() => {
        //         outgoingSlide.remove(); // ✅ This ensures the old slide disappears properly
        //     }, 800);
        // }
    }
    
    function nextSlide() {
        if (isTransitioning) return;
        isTransitioning = true;
    
        let nextIndex = (currentSlideIndex + 1) % slides.length;
        updateSlide(nextIndex);
    
        setTimeout(() => {
            isTransitioning = false;
        }, 800);
    }
    
    function prevSlide() {
        if (isTransitioning) return;
        isTransitioning = true;
    
        let prevIndex = (currentSlideIndex - 1 + slides.length) % slides.length;
        updateSlide(prevIndex);
    
        setTimeout(() => {
            isTransitioning = false;
        }, 800);
    }
    

    let slideInterval; // ✅ Store interval globally

    function startSlideshow() {
        fetchSlides(); // ✅ Fetch slides once before starting slideshow
    
        if (slides.length > 0) {
            updateSlide(0); // ✅ Make sure the first slide is visible on load
        }
    
        if (slideInterval) {
            clearInterval(slideInterval);
        }
    
        slideInterval = setInterval(nextSlide, 30000); // ✅ Set to 30 seconds
        setInterval(fetchSlides, 60000); // ✅ Refresh slides every 60 seconds
    }
    
    startSlideshow();
});
