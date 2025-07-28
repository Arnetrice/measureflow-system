from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook
from datetime import datetime
import re

router = APIRouter()

EXCEL_FILE = Path(__file__).parent / "Combined Job Process Flow.xlsx"

# Function to read data from a table or range

def read_excel_data(sheet_name, cell_range_or_table, divs=1, is_table=False, slide_id=None):
    """Retrieve data from an Excel sheet, handling both tables and ranges separately."""
    
    try:
        wb = load_workbook(EXCEL_FILE, data_only=True)

        if sheet_name not in wb.sheetnames:
            print(f"❌ ERROR: Sheet '{sheet_name}' not found in Excel.")
            return [], []

        sheet = wb[sheet_name]

        # ✅ Special handling for the Calendar sheet
        if sheet_name == "Calendar":
            extracted_rows_lists = [[cell.value for cell in row] for row in sheet[cell_range_or_table]]

            if not extracted_rows_lists or len(extracted_rows_lists) < 3:
                print(f"❌ ERROR: No event data found in Calendar sheet!")
                return [], []

            calendar_day_headers = extracted_rows_lists[0]  # Monday, Tuesday, etc.
            calendar_date_headers = extracted_rows_lists[1]  # Mar 10, Mar 11, etc.
            calendar_event_data = extracted_rows_lists[2]  # Events in each day's column

            weekly_events_list = []

            for col_index in range(len(calendar_day_headers)):
                calendar_day_name = calendar_day_headers[col_index]
                calendar_day_date = calendar_date_headers[col_index]

                if not isinstance(calendar_day_name, str) or not isinstance(calendar_day_date, str):
                    continue  # Skip invalid columns

                daily_events_list = []
                # daily_event_text = calendar_event_data[col_index]
                daily_event_text = calendar_event_data[col_index] if col_index < len(calendar_event_data) else ""


                if daily_event_text and isinstance(daily_event_text, str):
                    for event in daily_event_text.split("\n"):  # Handle multiple events per day
                        event = event.strip()
                        if not event:
                            continue  

                        time_match = re.match(r"(\d{1,2}:\d{2} ?[APMapm]{2})", event)
                        event_time = time_match.group(1) if time_match else ""

                        owner_match = re.search(r"\[(.*?)\]", event)
                        event_owner = owner_match.group(1) if owner_match else ""

                        # ✅ Ensure event_time is removed from event text ONLY ONCE
                        clean_event = event
                        if event_time in event:
                            clean_event = event.replace(event_time, "", 1).strip()

                        # ✅ Prevent duplicate owner names
                        if event_owner and f"[{event_owner}]" in clean_event:
                            formatted_details = f"{event_time} {clean_event}"  # Owner already exists in event
                        else:
                            formatted_details = f"{event_time} {f'[{event_owner}] ' if event_owner else ''}{clean_event}"

                        daily_events_list.append({
                            "time": event_time,
                            "owner": event_owner,
                            "details": formatted_details.strip(),
                            "day": calendar_day_name,
                            "date": calendar_day_date
                        })

                weekly_events_list.append({
                    "day": calendar_day_name,
                    "date": calendar_day_date,
                    "events": daily_events_list
                })

            print(f"✅ DEBUG: Extracted events for the full week.")


            return weekly_events_list, []


        # ✅ Special handling for Slide 3
        if slide_id == 3:
            try:
                range_cells = sheet[cell_range_or_table]
                raw_data = [[cell.value for cell in row] for row in range_cells]

                if not raw_data or len(raw_data) == 0:
                    print(f"❌ ERROR: No data found in range '{cell_range_or_table}' on sheet '{sheet_name}'")
                    return [], []

                print(f"✅ DEBUG: Extracted {len(raw_data)} rows from '{cell_range_or_table}' in sheet '{sheet_name}'")

                # ✅ Limit to 45 rows for display
                max_display_rows = 45
                display_data = raw_data[:max_display_rows]  # Only show first 45 rows in UI

                return display_data, raw_data  # First: UI display, Second: Full JSON data

            except Exception as e:
                print(f"❌ ERROR: Invalid cell range '{cell_range_or_table}' in sheet '{sheet_name}'. Exception: {e}")
                return [], []        

        # ✅ Extract from a TABLE
        if is_table:
            available_tables = list(sheet._tables.keys())
            if cell_range_or_table in available_tables:
                print(f"✅ Found table '{cell_range_or_table}' in sheet '{sheet_name}', extracting data...")

                table = sheet._tables[cell_range_or_table]
                raw_data = [[cell.value for cell in row] for row in sheet[table.ref]]
            else:
                print(f"❌ ERROR: Table '{cell_range_or_table}' not found in sheet '{sheet_name}'.")
                return [], []
        
        # ✅ Extract from a RANGE
        else:
            try:
                raw_data = [[cell.value for cell in row] for row in sheet[cell_range_or_table]]

            except Exception as e:
                print(f"❌ ERROR: Invalid cell range '{cell_range_or_table}' in sheet '{sheet_name}'. Exception: {e}")
                return [], []

        # ✅ Convert datetime objects to strings
        formatted_data = [
            [cell.strftime("%Y-%m-%d") if isinstance(cell, datetime) else cell for cell in row]
            for row in raw_data
        ]

        print(f"✅ Extracted {len(formatted_data)} rows from '{cell_range_or_table}' in sheet '{sheet_name}'")

        # ✅ Handle Two-Column Logic (Left = Table, Right = Range)
        if divs == 2:
            if is_table:
                left_content = formatted_data  # Left side from table
                return left_content, []
            else:
                right_content = formatted_data  # Right side from range
                return [], right_content

        return formatted_data, []



    except Exception as e:
        print(f"❌ ERROR reading Excel file: {e}")
        return [], []


@router.get("/api/slides")
async def get_slides():
    """Retrieve all slides from the Excel file and format them for the slideshow."""
    try:
        if not EXCEL_FILE.exists():
            return JSONResponse(content={"error": "Excel file not found"}, status_code=500)

        df_slides = pd.read_excel(EXCEL_FILE, sheet_name="Slides", engine="openpyxl")

        slides = []
        for _, row in df_slides.iterrows():
            slide_id = int(row["Slide ID"])
            slide_title = str(row["Title"]).strip() if pd.notna(row["Title"]) else "Untitled"
            layout_type = str(row["Layout Type"]).strip() if pd.notna(row["Layout Type"]) else "Single Column"
            divs = int(row["Divs"]) if pd.notna(row["Divs"]) else 1

            # ✅ Left-side content details (TABLE)
            left_source_sheet = str(row["Left Source Sheet"]).strip() if pd.notna(row["Left Source Sheet"]) else None
            left_data_range = str(row["Left Data Range/Table"]).strip() if pd.notna(row["Left Data Range/Table"]) else None

            # ✅ Right-side content details (RANGE)
            right_source_sheet = str(row["Right Source Sheet"]).strip() if pd.notna(row["Right Source Sheet"]) else None
            right_data_range = str(row["Right Data Range/Table"]).strip() if pd.notna(row["Right Data Range/Table"]) else None

            left_content, right_content = ([], [])
            

            # ✅ Handle Slide 3: "Current Jobs - Work In Progress" (3-column format)
            if slide_id == 3:
                if left_source_sheet and left_data_range:
                    raw_left_content, _ = read_excel_data(left_source_sheet, left_data_range, divs, is_table=False)
                    # ✅ Fix: Ensure the content is stored as separate values, NOT joined by commas
                    left_content = [[str(row[0]).strip(), str(row[1]).strip()] for row in raw_left_content if len(row) >= 2]
                else:
                    left_content = []

                max_display_rows = 45
                formatted_content = left_content[:max_display_rows]  # ✅ Only send the first 45 rows

                slide = {
                    "id": slide_id,
                    "title": slide_title,
                    "layout_type": layout_type,
                    "divs": divs,
                    "left_content": formatted_content,  # ✅ Ensure correct format
                    "full_data": left_content  # ✅ Keep full data in JSON
                }


            else:
                # ✅ Extract left content from a TABLE (for other slides)
                if left_source_sheet and left_data_range:
                    left_content, _ = read_excel_data(left_source_sheet, left_data_range, divs, is_table=True)

                # ✅ Extract right content from a RANGE (for other slides)
                if right_source_sheet and right_data_range:
                    _, right_content = read_excel_data(right_source_sheet, right_data_range, divs, is_table=False)

                slide = {
                    "id": slide_id,
                    "title": slide_title,
                    "layout_type": layout_type,
                    "divs": divs,
                    "left_content": left_content,  
                    "right_content": right_content  
                }

            slides.append(slide)

        return JSONResponse(content=slides)

    except Exception as e:
        print(f"❌ ERROR in get_slides(): {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)
