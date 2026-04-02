#!/usr/bin/env python3
"""
PDF Generation Service for Measure Sheets
"""

from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image, Frame
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import KeepTogether
import os
import glob
import re
from datetime import datetime
from typing import Dict, List, Tuple
from src.core.pdf.pdf_formatters import InitialPDFFormatter, FinalPDFFormatter


def sanitize_text_for_pdf(text):
    """Sanitize text for PDF compatibility.

    Removes emoji characters and escapes XML/HTML special characters that can break
    ReportLab's Paragraph parser.

    Args:
        text: String to sanitize

    Returns:
        Sanitized string safe for PDF generation
    """
    if not text:
        return text

    # Convert to string if not already
    text = str(text)

    # First, remove emoji characters
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags (iOS)
        "\U00002702-\U000027B0"  # dingbats
        "\U000024C2-\U0001F251"
        "\U0001F900-\U0001F9FF"  # supplemental symbols
        "\U0001FA00-\U0001FA6F"  # chess symbols
        "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended-A
        "\U00002600-\U000026FF"  # miscellaneous symbols
        "\U00002700-\U000027BF"  # dingbats
        "]+",
        flags=re.UNICODE
    )
    text = emoji_pattern.sub('', text)

    # Escape XML/HTML special characters that break ReportLab's Paragraph parser
    text = text.replace('&', '&amp;')  # Must be first
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')

    return text


class PageNumberCanvas(canvas.Canvas):
    """Custom canvas class to add page numbers and footer"""
    def __init__(self, document_type="Initial Measure Sheet", *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
        self.document_type = document_type

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """Add page numbers and footer to each page"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_footer(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_footer(self, page_count):
        """Draw footer with company name, document type, and page number"""
        # Set font for footer
        self.setFont("Helvetica", 8)
        
        # Footer text
        footer_text = f"STH Windows & Doors  |  {self.document_type}"
        
        # Position footer within the reserved 0.75 inch margin
        # Center vertically within the margin (0.75" margin, so center at ~0.375" from bottom)
        footer_y = 0.375 * inch
        
        # Draw footer in bottom left corner (0.5 inch from left, centered in margin)
        self.drawString(0.5*inch, footer_y, footer_text)
        
        # Draw page number in bottom right corner (0.5 inch from right, centered in margin)
        page_num_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(self._pagesize[0] - 0.5*inch, footer_y, page_num_text)


class MeasureSheetPDF:
    """Generate professional PDF measure sheets"""

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.initial_formatter = InitialPDFFormatter()
        self.final_formatter = FinalPDFFormatter()

    def _sanitize_data_for_pdf(self, data):
        """Recursively strip emojis from all string values in data structure.

        Args:
            data: Dictionary, list, or string to sanitize

        Returns:
            Sanitized copy of the data
        """
        if isinstance(data, dict):
            return {k: self._sanitize_data_for_pdf(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._sanitize_data_for_pdf(item) for item in data]
        elif isinstance(data, str):
            sanitized = sanitize_text_for_pdf(data)
            return sanitized
        else:
            return data
    
    def _cleanup_old_pdfs(self, measure_sheet_id: str, pdf_type: str = "final"):
        """
        Delete old PDFs for a specific measure sheet ID
        
        Args:
            measure_sheet_id: The measure sheet ID
            pdf_type: 'final' or 'initial'
        """
        try:
            # Look for PDFs in temp directory
            temp_dir = "temp"
            if not os.path.exists(temp_dir):
                os.makedirs(temp_dir)

            # Pattern to match PDFs for this measure sheet
            # Fixed pattern to match actual filename format: {pdf_type}_measure_sheet_{id}_{timestamp}.pdf
            pattern = f"{temp_dir}/{pdf_type}_measure_sheet_{measure_sheet_id}_*.pdf"
            old_pdfs = glob.glob(pattern)

            # Delete old PDFs
            for pdf_file in old_pdfs:
                try:
                    os.remove(pdf_file)
                    print(f"✅ Cleaned up old PDF: {pdf_file}")
                except Exception as e:
                    pass  # Silently ignore cleanup errors
        except Exception as e:
            pass  # Silently ignore PDF cleanup errors

    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=2,  # Minimal spacing after company name
            alignment=TA_CENTER,
            textColor=colors.black  # Changed to black for cleaner look
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            alignment=TA_CENTER,  # Center the section headers
            textColor=colors.black  # Changed to black for cleaner look
        ))
        
        self.styles.add(ParagraphStyle(
            name='RedHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=2,  # Minimal spacing after "Final Measure Sheet"
            alignment=TA_CENTER,  # Center the section headers
            textColor=colors.HexColor('#B22222'),  # Red theme color
            letterSpacing=2  # Light letter-spacing for uppercase text
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeadingLeft',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            alignment=TA_LEFT,  # Left-align the section headers
            textColor=colors.black  # Black text for consistency
        ))
        
        # Muted section header style for better hierarchy
        self.styles.add(ParagraphStyle(
            name='MutedSectionHeader',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=12,
            spaceAfter=8,
            alignment=TA_CENTER,
            fontName='Helvetica',
            textColor=colors.HexColor('#666666')  # Muted gray
        ))
        
        self.styles.add(ParagraphStyle(
            name='NormalCentered',
            parent=self.styles['Normal'],
            alignment=TA_CENTER,  # Center the text
        ))
        
        # Add styles for table headers and cells
        self.styles.add(ParagraphStyle(
            name='TableHeader',
            parent=self.styles['Normal'],
            fontSize=9,  # Reverted back to 9
            alignment=TA_CENTER,
            textColor=colors.white,
            fontName='Helvetica-Bold',
            wordWrap='CJK',  # Better word wrapping
            spaceAfter=0,
            spaceBefore=0
        ))
        
        self.styles.add(ParagraphStyle(
            name='TableCell',
            parent=self.styles['Normal'],
            fontSize=8,  # Reverted back to 8
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2D3748'),
            fontName='Helvetica',
            wordWrap='CJK',  # Better word wrapping
            spaceAfter=0,
            spaceBefore=0
        ))
        
        self.styles.add(ParagraphStyle(
            name='TableCellLeft',
            parent=self.styles['Normal'],
            fontSize=8,  # Reverted back to 8
            alignment=TA_LEFT,
            textColor=colors.HexColor('#2D3748'),
            fontName='Helvetica',
            wordWrap='CJK',  # Better word wrapping
            spaceAfter=0,
            spaceBefore=0
        ))
    
    def _calculate_dynamic_column_widths(self, headers: List[str], data_rows: List[List], 
                                       available_width: float, min_width: float = 0.3*inch) -> List[float]:
        """
        Calculate dynamic column widths based on content length
        
        Args:
            headers: List of header strings
            data_rows: List of data rows
            available_width: Total available width for the table
            min_width: Minimum column width
            
        Returns:
            List of calculated column widths
        """
        try:
            # Helvetica is a built-in font in ReportLab, no need to register
            
            # Calculate content width for each column
            column_widths = []
            for col_idx in range(len(headers)):
                max_width = 0
                
                # Check header width
                header_width = pdfmetrics.stringWidth(headers[col_idx], 'Helvetica', 9)
                max_width = max(max_width, header_width)
                
                # Check data widths
                for row in data_rows:
                    if col_idx < len(row):
                        cell_text = str(row[col_idx]) if row[col_idx] is not None else ''
                        cell_width = pdfmetrics.stringWidth(cell_text, 'Helvetica', 8)
                        max_width = max(max_width, cell_width)
                
                # Add padding and ensure minimum width
                column_width = max(max_width + 0.1*inch, min_width)
                column_widths.append(column_width)
            
            # Normalize widths to fit available space
            total_width = sum(column_widths)
            if total_width > available_width:
                # Scale down proportionally
                scale_factor = available_width / total_width
                column_widths = [max(width * scale_factor, min_width) for width in column_widths]
            
            return column_widths
            
        except Exception as e:
            pass  # Silently handle dynamic width calculation errors
            # Fallback to equal distribution
            num_cols = len(headers)
            return [available_width / num_cols] * num_cols
    
    def _wrap_text_in_paragraphs(self, headers: List[str], data_rows: List[List], 
                                left_align_columns: List[int] = None) -> Tuple[List[List], List[List]]:
        """
        Wrap headers and cell content in Paragraph objects for better text handling
        
        Args:
            headers: List of header strings
            data_rows: List of data rows
            left_align_columns: List of column indices to left-align
            
        Returns:
            Tuple of (wrapped_headers, wrapped_data_rows)
        """
        if left_align_columns is None:
            left_align_columns = []
        
        # Wrap headers with non-breaking functionality
        wrapped_headers = []
        for header in headers:
            # Use unicode non-breaking space (U+00A0) to keep words together
            # This ensures "Bore Prep" breaks as "Bore" / "Prep", not "Bore Pr" / "ep"
            header_text = header.replace(' ', '\u00A0')
            if 'Bore' in header:
                print(f"DEBUG Header: '{header}' -> '{header_text}' (has nbsp: {chr(0xA0) in header_text})")
            wrapped_headers.append(Paragraph(header_text, self.styles['TableHeader']))
        
        # Wrap data rows
        wrapped_data_rows = []
        for row in data_rows:
            wrapped_row = []
            for col_idx, cell in enumerate(row):
                cell_text = str(cell) if cell is not None else ''
                
                # Check if cell contains red highlighting
                if '<font color=' in cell_text:
                    # Use a style that preserves HTML formatting
                    if col_idx in left_align_columns:
                        style = ParagraphStyle(
                            'TableCellLeftRed',
                            parent=self.styles['TableCellLeft'],
                            allowWidows=1,
                            allowOrphans=1
                        )
                    else:
                        style = ParagraphStyle(
                            'TableCellRed',
                            parent=self.styles['TableCell'],
                            allowWidows=1,
                            allowOrphans=1
                        )
                    wrapped_row.append(Paragraph(cell_text, style))
                else:
                    # Regular text without HTML
                    if col_idx in left_align_columns:
                        wrapped_row.append(Paragraph(cell_text, self.styles['TableCellLeft']))
                    else:
                        wrapped_row.append(Paragraph(cell_text, self.styles['TableCell']))
            wrapped_data_rows.append(wrapped_row)
        
        return wrapped_headers, wrapped_data_rows
    
    def _split_table_data(self, headers: List[str], data_rows: List[List], 
                         max_columns: int = 8) -> List[Tuple[List, List]]:
        """
        Split headers and rows into multiple smaller tables if too wide for a single page.
        Ensures Line # column is always present in every split for context.
        
        Args:
            headers: List of header strings
            data_rows: List of data rows
            max_columns: Maximum columns per table
            
        Returns:
            List of tuples containing (sub_headers, sub_data_rows) for each split table
        """
        if len(headers) <= max_columns:
            return [(headers, data_rows)]
        
        # Check if first column is Line # (case-insensitive)
        line_col_index = 0
        if headers and 'line' in headers[0].lower() and '#' in headers[0]:
            line_col_index = 0
        else:
            # If no Line # column found, just do regular splitting
            tables = []
            for i in range(0, len(headers), max_columns):
                sub_headers = headers[i:i+max_columns]
                sub_data_rows = []
                for row in data_rows:
                    sub_row = row[i:i+max_columns]
                    # Pad with empty strings if needed
                    while len(sub_row) < len(sub_headers):
                        sub_row.append('')
                    sub_data_rows.append(sub_row)
                tables.append((sub_headers, sub_data_rows))
            return tables
        
        tables = []
        # Always include Line # column in every split
        remaining_columns = max_columns - 1  # Reserve 1 column for Line #
        
        for i in range(1, len(headers), remaining_columns):
            # Include Line # column + remaining columns
            sub_headers = [headers[line_col_index]] + headers[i:i+remaining_columns]
            sub_data_rows = []
            for row in data_rows:
                # Include Line # data + remaining data
                sub_row = [row[line_col_index]] + row[i:i+remaining_columns]
                # Pad with empty strings if needed
                while len(sub_row) < len(sub_headers):
                    sub_row.append('')
                sub_data_rows.append(sub_row)
            tables.append((sub_headers, sub_data_rows))
        
        return tables
    
    def _create_initial_table_with_dynamic_layout(self, headers: List[str], data_rows: List[List],
                                                table_title: str = None, max_columns: int = None,
                                                left_align_columns: List[int] = None,
                                                available_width: float = None,
                                                custom_widths: List[float] = None) -> List:
        """
        Create table(s) for Initial Measure Sheet with dynamic layout, automatic splitting, and proper text wrapping

        Args:
            headers: List of header strings
            data_rows: List of data rows
            table_title: Optional title for the table
            max_columns: Maximum columns per table (defaults to formatter config)
            left_align_columns: List of column indices to left-align
            available_width: Available width for the table (defaults to formatter config)

        Returns:
            List of table elements
        """
        # Use formatter defaults if not specified
        if max_columns is None:
            max_columns = self.initial_formatter.get_max_columns()
        if available_width is None:
            available_width = self.initial_formatter.get_available_width()

        elements = []

        # Add table title if provided
        if table_title:
            elements.append(Paragraph(table_title, self.styles['CustomHeadingLeft']))

        # Split table data if needed
        table_splits = self._split_table_data(headers, data_rows, max_columns)

        for split_idx, (sub_headers, sub_data_rows) in enumerate(table_splits):
            # Calculate column widths for this split
            if custom_widths and len(custom_widths) > 0:
                # Use custom widths if provided
                try:
                    if split_idx == 0:
                        # First split: use custom widths for available columns
                        col_widths = custom_widths[:len(sub_headers)]
                    else:
                        # Subsequent splits: use remaining custom widths
                        start_idx = split_idx * (max_columns - 1) + 1  # Skip Line # column
                        end_idx = start_idx + len(sub_headers) - 1
                        col_widths = custom_widths[start_idx:end_idx]
                        # Ensure Line # column has appropriate width
                        if len(col_widths) > 0:
                            col_widths[0] = custom_widths[0]  # Line # column width
                    
                    # Convert to inches if needed
                    col_widths = [width * inch for width in col_widths]
                except Exception as e:
                    pass  # Silently handle custom width processing errors
                    # Fallback to dynamic calculation
                    col_widths = self._calculate_dynamic_column_widths(
                        sub_headers, sub_data_rows, available_width,
                        min_width=self.initial_formatter.get_min_column_width()
                    )
            else:
                # Calculate dynamic column widths for this split
                col_widths = self._calculate_dynamic_column_widths(
                    sub_headers, sub_data_rows, available_width,
                    min_width=self.initial_formatter.get_min_column_width()
                )

            # Wrap text in Paragraph objects
            wrapped_headers, wrapped_data_rows = self._wrap_text_in_paragraphs(
                sub_headers, sub_data_rows, left_align_columns
            )

            # Create table data
            table_data = [wrapped_headers] + wrapped_data_rows

            # Handle empty data
            if len(table_data) == 1:  # Only headers
                empty_row = [Paragraph('No data available', self.styles['TableCell'])] * len(sub_headers)
                table_data.append(empty_row)

            # Create table with header row protection
            table = Table(table_data, colWidths=col_widths, repeatRows=1)

            # Apply table styling from formatter
            table.setStyle(TableStyle(self.initial_formatter.get_table_style()))
            
            # Left-align specific columns if specified
            if left_align_columns:
                # Map original column indices to split table indices
                for original_col_idx in left_align_columns:
                    # Find the corresponding column in this split
                    if original_col_idx == 0:  # Line # column is always first
                        split_col_idx = 0
                    else:
                        # Calculate which split this column belongs to
                        split_start = split_idx * (max_columns - 1) + 1
                        split_end = split_start + (max_columns - 1)
                        if split_start <= original_col_idx < split_end:
                            split_col_idx = original_col_idx - split_start + 1  # +1 because Line # is at index 0
                        else:
                            continue  # This column is not in this split
                    
                    if split_col_idx < len(sub_headers):
                        table.setStyle(TableStyle([
                            ('ALIGN', (split_col_idx, 1), (split_col_idx, -1), 'LEFT'),
                            ('LEFTPADDING', (split_col_idx, 1), (split_col_idx, -1), 6),
                            ('RIGHTPADDING', (split_col_idx, 1), (split_col_idx, -1), 6)
                        ]))
            
            # Align table to the left
            table.hAlign = 'LEFT'
            elements.append(table)
            
            # Add spacing between split tables (except for the last one)
            if split_idx < len(table_splits) - 1:
                elements.append(Spacer(1, 20))
        
        return elements

    def _create_final_table_with_dynamic_layout(self, headers: List[str], data_rows: List[List],
                                              table_title: str = None, max_columns: int = None,
                                              left_align_columns: List[int] = None,
                                              available_width: float = None) -> List:
        """
        Create table(s) for Final Measure Sheet with dynamic layout, automatic splitting, and proper text wrapping

        Args:
            headers: List of header strings
            data_rows: List of data rows
            table_title: Optional title for the table
            max_columns: Maximum columns per table (defaults to formatter config)
            left_align_columns: List of column indices to left-align
            available_width: Available width for the table (defaults to formatter config)

        Returns:
            List of table elements
        """
        # Use formatter defaults if not specified
        if max_columns is None:
            max_columns = self.final_formatter.get_max_columns()
        if available_width is None:
            available_width = self.final_formatter.get_available_width()

        elements = []

        # Add table title if provided
        if table_title:
            elements.append(Paragraph(table_title, self.styles['CustomHeadingLeft']))

        # Split table data if needed
        table_splits = self._split_table_data(headers, data_rows, max_columns)

        for split_idx, (sub_headers, sub_data_rows) in enumerate(table_splits):
            # Calculate dynamic column widths for this split with higher minimum width for Final Measure Sheet
            col_widths = self._calculate_dynamic_column_widths(
                sub_headers, sub_data_rows, available_width,
                min_width=self.final_formatter.get_min_column_width()
            )
            
            # Wrap text in Paragraph objects
            wrapped_headers, wrapped_data_rows = self._wrap_text_in_paragraphs(
                sub_headers, sub_data_rows, left_align_columns
            )

            # Create table data
            table_data = [wrapped_headers] + wrapped_data_rows

            # Handle empty data
            if len(table_data) == 1:  # Only headers
                empty_row = [Paragraph('No data available', self.styles['TableCell'])] * len(sub_headers)
                table_data.append(empty_row)

            # Create table with header row protection
            table = Table(table_data, colWidths=col_widths, repeatRows=1)

            # Apply table styling from formatter
            table.setStyle(TableStyle(self.final_formatter.get_table_style()))

            # Left-align specific columns if specified
            if left_align_columns:
                # Map original column indices to split table indices
                for original_col_idx in left_align_columns:
                    # Find the corresponding column in this split
                    if original_col_idx == 0:  # Line # column is always first
                        split_col_idx = 0
                    else:
                        # Calculate which split this column belongs to
                        split_start = split_idx * (max_columns - 1) + 1
                        split_end = split_start + (max_columns - 1)
                        if split_start <= original_col_idx < split_end:
                            split_col_idx = original_col_idx - split_start + 1  # +1 because Line # is at index 0
                        else:
                            continue  # This column is not in this split

                    if split_col_idx < len(sub_headers):
                        table.setStyle(TableStyle([
                            ('ALIGN', (split_col_idx, 1), (split_col_idx, -1), 'LEFT'),
                            ('LEFTPADDING', (split_col_idx, 1), (split_col_idx, -1), 6),
                            ('RIGHTPADDING', (split_col_idx, 1), (split_col_idx, -1), 6)
                        ]))

            # Align table to the left
            table.hAlign = 'LEFT'
            elements.append(table)
            
            # Add spacing between split tables (except for the last one)
            if split_idx < len(table_splits) - 1:
                elements.append(Spacer(1, 20))
        
        return elements

    def generate_measure_sheet_pdf(self, measure_sheet_data: Dict, output_path: str) -> bool:
        """
        Generate a professional PDF measure sheet with improved spacing

        Args:
            measure_sheet_data: Complete measure sheet data
            output_path: Where to save the PDF file
        """
        try:
            # Sanitize data to remove emojis (ReportLab doesn't support them)
            measure_sheet_data = self._sanitize_data_for_pdf(measure_sheet_data)

            # Clean up old PDFs for this measure sheet
            measure_sheet_id = str(measure_sheet_data.get('measure_sheet_id', ''))
            if measure_sheet_id:
                self._cleanup_old_pdfs(measure_sheet_id, "final")

            # Set margins from formatter
            margins = self.final_formatter.get_page_margins()
            
            # Add bottom margin for footer - reserve 0.75 inches for footer
            footer_margin = 0.75 * inch
            margins['bottomMargin'] = footer_margin
            
            doc = SimpleDocTemplate(output_path, pagesize=landscape(letter), **margins)
            story = []
            
            # Add header with logo and company name
            logo_path = "static/images/logo.png"
            logo = Image(logo_path, width=0.8*inch, height=0.5*inch)
            company_name = Paragraph("STH Windows & Doors", self.styles['CustomTitle'])
            
            # Create header table with logo and company name - better centering
            header_table = Table([[logo, company_name, '']], colWidths=[0.9*inch, 9.1*inch, 0.9*inch])
            header_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                ('LEFTPADDING', (0, 0), (0, 0), 0.2*inch),  # Add left margin to logo
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),    # Logo left
                ('ALIGN', (1, 0), (1, 0), 'CENTER'),  # Company name center
                ('ALIGN', (2, 0), (2, 0), 'RIGHT'),   # Empty cell right
            ]))
            story.append(header_table)
            story.append(Spacer(1, 8))  # Space between company name and document type
            story.append(Paragraph("FINAL MEASURE SHEET", self.styles['RedHeading']))
            story.append(Spacer(1, 30))  # More space below document type for hierarchy
            
            # Add customer information using the same layout as initial (but show final status)
            story.extend(self._create_initial_customer_section(measure_sheet_data, pdf_type='final'))
            story.append(Spacer(1, 20))
            
            # Add measurements table
            story.extend(self._create_measurements_table(measure_sheet_data))
            story.append(Spacer(1, 15))
            
            # Add summary section (which now includes Final Notes)
            story.extend(self._create_summary_section(measure_sheet_data))
            
            # Build PDF with page numbers
            doc.build(story, canvasmaker=lambda *args, **kwargs: PageNumberCanvas("Final Measure Sheet", *args, **kwargs))
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {str(e)}")
            return False
    
    def _create_customer_section(self, data: Dict) -> List:
        """Create customer information section with improved spacing"""
        elements = []

        customer_info = [
            ["Customer Name:", data.get('customer_name', 'N/A')],
            ["Email:", data.get('customer_email', 'N/A')],
            ["Phone:", data.get('customer_phone', 'N/A')],
            ["Site:", data.get('full_address', 'N/A')],
            ["Branch:", data.get('branch', 'Tampa')],
            ["Created By:", data.get('created_by', 'N/A')],
            ["Date:", datetime.now().strftime('%Y-%m-%d')],
            ["Project Number:", data.get('project_number', 'N/A')],
            ["Measure Sheet:", data.get('project_number', 'N/A').replace('P-', 'M-')]
        ]

        customer_table = Table(customer_info, colWidths=[2*inch, 4*inch])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#4A5568')),  # Modern slate gray
            ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#2D3748')),  # Dark gray text
            ('RIGHTPADDING', (0, 0), (-1, -1), 50),  # Increased right padding for labels
        ]))

        # Align table to the left (matching Initial PDF)
        customer_table.hAlign = 'LEFT'
        elements.append(customer_table)

        return elements
    
    def _create_final_notes_section(self, data: Dict) -> List:
        """Create Final Notes section for Final Measure Sheet"""
        elements = []
        
        # Get final notes
        final_notes = data.get('final_notes', '')
        
        # Always show section (even if empty)
        # Section header
        notes_heading = Paragraph("Final Notes", self.styles['CustomHeadingLeft'])
        elements.append(notes_heading)
        elements.append(Spacer(1, 10))
        
        # Notes content with distinct styling
        notes_style = ParagraphStyle(
            'FinalNotes',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            leftIndent=20,
            rightIndent=20,
            spaceAfter=15,
            borderWidth=1,
            borderColor=colors.HexColor('#E74C3C'),  # Red border to distinguish from initial notes
            borderPadding=10,
            backgroundColor=colors.HexColor('#FDF2F2'),  # Light red background
            textColor=colors.HexColor('#2C3E50')
        )
        
        # Show notes or placeholder text
        notes_text = final_notes.strip() if final_notes and final_notes.strip() else "No additional notes at this time."
        notes_paragraph = Paragraph(notes_text, notes_style)
        elements.append(notes_paragraph)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_final_notes_content(self, data: Dict) -> List:
        """Create Final Notes content for inclusion in Summary section"""
        elements = []
        
        # Get final notes
        final_notes = data.get('final_notes', '')
        
        # Final Notes heading (matching "Generated" text color and style)
        notes_heading_style = ParagraphStyle(
            'FinalNotesHeading',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#2D3748'),  # Same color as "Generated" text
            fontName='Helvetica-Bold'  # Bold like other labels
        )
        notes_heading = Paragraph("Final Notes:", notes_heading_style)  # Added colon
        elements.append(notes_heading)
        elements.append(Spacer(1, 10))
        
        # Notes content with clean styling
        notes_style = ParagraphStyle(
            'FinalNotes',
            parent=self.styles['Normal'],
            fontSize=9,  # Slightly smaller to match notes styling
            leading=12,
            leftIndent=0,
            rightIndent=0,
            spaceAfter=15,
            textColor=colors.HexColor('#2D3748')  # Regular text color
        )
        
        # Show notes or placeholder text
        notes_text = final_notes.strip() if final_notes and final_notes.strip() else "No additional notes at this time."
        notes_paragraph = Paragraph(notes_text, notes_style)
        elements.append(notes_paragraph)
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_measurements_table(self, data: Dict) -> List:
        """Create Final Measure Sheet tables organized by product type (matching Initial PDF structure)"""
        elements = []
        lines = data.get('lines', [])
        
        # Create a mapping of initial lines by line_item_number for comparison
        initial_lines = {}
        final_lines = []
        
        for line in lines:
            if line.get('measure_type') == 'Initial':
                line_num = line.get('line_item_number')
                if line_num:
                    initial_lines[line_num] = line
            elif line.get('measure_type') == 'Final':
                final_lines.append(line)
        
        # Separate final lines by product type
        product_types = {
            'Windows': [],
            'Sliding Glass Door': [],
            'Swing Door': [],
            'Specialty Door': []
        }
        
        for line in final_lines:
            product_type = line.get('product_type', '')
            if product_type in product_types:
                product_types[product_type].append(line)
        
        # Create tables for each product type (matching Initial PDF structure)
        # Add red text note before the first section only
        first_section = True
        for product_type in ['Windows', 'Sliding Glass Door', 'Swing Door', 'Specialty Door']:
            product_lines = product_types[product_type]
            
            if product_lines:
                # Add note about red highlighting before the first product section
                if first_section:
                    note_text = '<font color="red">* Red text indicates differences from initial measurements</font>'
                    elements.append(Paragraph(note_text, self.styles['NormalCentered']))
                    elements.append(Spacer(1, 20))
                    first_section = False
                
                # Create product type section with table and summary
                elements.extend(self._create_final_product_type_section(
                    product_type, 
                    product_lines, 
                    initial_lines,
                    data
                ))
            else:
                # Show "no items" message (matching Initial PDF)
                elements.extend(self._create_no_items_section(product_type))
        
        return elements
    
    def _create_summary_section(self, data: Dict) -> List:
        """Create summary section for Final Measure PDF (matching Initial PDF format)"""
        elements = []
        
        # Summary heading
        summary_heading = Paragraph("Summary", self.styles['CustomHeadingLeft'])
        
        # Calculate counts for final measurements
        lines = data.get('line_items', data.get('lines', []))
        final_lines = [line for line in lines if isinstance(line, dict) and line.get('measure_type') == 'Final']
        completed_count = sum(1 for line in final_lines if line.get('final_width') and line.get('final_height'))
        total_count = len(final_lines)
        
        # Build summary info table
        summary_info = [
            ["Total Measurements:", str(total_count)],
            ["Completed:", str(completed_count)],
            ["Completion Rate:", f"{(completed_count/total_count*100):.1f}%" if total_count > 0 else "N/A"],
            ["Generated:", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        summary_table = Table(summary_info, colWidths=[2.5*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E2E8F0')),  # Light gray background for labels
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2D3748')),  # Dark gray text
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),  # Bold labels
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),  # Regular values
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('LINEABOVE', (0, 0), (-1, 0), 1, colors.HexColor('#CBD5E0')),  # Top border
            ('LINEBELOW', (0, -1), (-1, -1), 1, colors.HexColor('#CBD5E0')),  # Bottom border
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#E2E8F0')),  # Row separators
        ]))
        
        # Align table to the left (matching Initial PDF)
        summary_table.hAlign = 'LEFT'
        
        # Add Final Notes section
        final_notes_elements = self._create_final_notes_content(data)
        
        # Approval heading and paragraph
        approval_heading = Paragraph("Approval Section", self.styles['CustomHeadingLeft'])
        approval_text = """
        I certify that the above measurements are accurate and complete.<br/><br/>
        _________________________________<br/>
        Installer Signature & Date
        """
        approval_paragraph = Paragraph(approval_text, self.styles['Normal'])
        
        # Wrap everything in KeepTogether to prevent page breaks
        section_content = [
            summary_heading,
            Spacer(1, 10),
            summary_table,
            Spacer(1, 30)
        ]
        
        # Add Final Notes elements
        section_content.extend(final_notes_elements)
        
        # Add approval section
        section_content.extend([
            Spacer(1, 30),
            approval_heading,
            Spacer(1, 10),
            approval_paragraph
        ])
        elements.append(KeepTogether(section_content))
        
        return elements

    def generate_initial_measure_sheet_pdf(self, measure_sheet_id: str, output_dir: str = "pdfs") -> str:
        """
        Generate PDF for initial measure sheet
        
        Args:
            measure_sheet_id: ID of the measure sheet
            output_dir: Directory to save the PDF (default: "pdfs")
            
        Returns:
            Path to the generated PDF file
        """
        import sys
        print(f"🔍 PDF Debug - generate_initial_measure_sheet_pdf STARTED: measure_sheet_id={measure_sheet_id}, output_dir={output_dir}", flush=True)
        sys.stdout.flush()
        try:
            # Clean up old PDFs for this measure sheet
            self._cleanup_old_pdfs(measure_sheet_id, "initial")
            
            # Import here to avoid circular imports
            from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
            search_service = MeasureSheetSearchService()
            
            # Get measure sheet data using the search service
            measure_sheet_result = search_service.search_by_id(measure_sheet_id)
            if not measure_sheet_result or not measure_sheet_result.get('success'):
                raise Exception(f"Measure sheet {measure_sheet_id} not found")

            # Extract the actual measure sheet data from the result
            data_list = measure_sheet_result.get('data', [])
            if not data_list or len(data_list) == 0:
                raise Exception(f"Measure sheet {measure_sheet_id} does not exist")

            measure_sheet_data = data_list[0]
            

            
            # Get line items
            print(f"🔍 PDF Debug - generate_initial_measure_sheet_pdf: measure_sheet_id={measure_sheet_id}", flush=True)
            line_items_result = search_service.get_initial_line_items(measure_sheet_id)
            print(f"🔍 PDF Debug - get_initial_line_items result: success={line_items_result.get('success')}, items_count={len(line_items_result.get('data', []))}", flush=True)
            if line_items_result.get('success'):
                line_items = line_items_result.get('data', [])
                measure_sheet_data['line_items'] = line_items
                print(f"🔍 PDF Debug - Line items added to measure_sheet_data: {len(line_items)} items", flush=True)
            else:
                print(f"❌ PDF Debug - Failed to get line items: {line_items_result.get('error')}", flush=True)
                measure_sheet_data['line_items'] = []
            
            # Create output directory if it doesn't exist
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"initial_measure_sheet_{measure_sheet_id}_{timestamp}.pdf"
            output_path = os.path.join(output_dir, filename)
            
            # Generate PDF
            success = self.generate_initial_measure_sheet_pdf_content(measure_sheet_data, output_path)
            
            if success:
                return output_path
            else:
                raise Exception("Failed to generate PDF content")
                
        except Exception as e:
            print(f"Error generating initial measure sheet PDF: {str(e)}")
            return None

    def generate_initial_measure_sheet_pdf_content(self, measure_sheet_data: Dict, output_path: str) -> bool:
        """
        Generate initial measure sheet PDF content with modern design

        Args:
            measure_sheet_data: Complete measure sheet data
            output_path: Where to save the PDF file
        """
        try:
            # Sanitize data to remove emojis (ReportLab doesn't support them)
            measure_sheet_data = self._sanitize_data_for_pdf(measure_sheet_data)

            # Set margins from formatter
            margins = self.initial_formatter.get_page_margins()
            
            # Add bottom margin for footer - reserve 0.75 inches for footer
            footer_margin = 0.75 * inch
            margins['bottomMargin'] = footer_margin
            
            doc = SimpleDocTemplate(output_path, pagesize=landscape(letter), **margins)
            story = []
            
            # Add header with logo and company name
            logo_path = "static/images/logo.png"
            logo = Image(logo_path, width=0.8*inch, height=0.5*inch)
            company_name = Paragraph("STH Windows & Doors", self.styles['CustomTitle'])
            
            # Create header table with logo and company name - better centering
            header_table = Table([[logo, company_name, '']], colWidths=[0.9*inch, 9.1*inch, 0.9*inch])
            header_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                ('LEFTPADDING', (0, 0), (0, 0), 0.2*inch),  # Add left margin to logo
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),    # Logo left
                ('ALIGN', (1, 0), (1, 0), 'CENTER'),  # Company name center
                ('ALIGN', (2, 0), (2, 0), 'RIGHT'),   # Empty cell right
            ]))
            story.append(header_table)
            story.append(Spacer(1, 8))  # Space between company name and document type
            story.append(Paragraph("INITIAL MEASURE SHEET", self.styles['RedHeading']))
            story.append(Spacer(1, 30))  # More space below document type for hierarchy
            
            # Add customer information
            story.extend(self._create_initial_customer_section(measure_sheet_data))
            story.append(Spacer(1, 20))
            
            # Add General Preferences section
            story.extend(self._create_initial_general_preferences_section(measure_sheet_data))
            
            # Page break before measurements/product tables
            story.append(PageBreak())
            
            # Add measurements table
            story.extend(self._create_initial_measurements_table(measure_sheet_data))
            story.append(Spacer(1, 15))
            
            # Add summary section
            story.extend(self._create_initial_summary_section(measure_sheet_data))
            
            # Build PDF with page numbers
            doc.build(story, canvasmaker=lambda *args, **kwargs: PageNumberCanvas("Initial Measure Sheet", *args, **kwargs))
            return True
            
        except Exception as e:
            print(f"Error generating initial measure sheet PDF: {str(e)}")
            return False

    def _create_initial_customer_section(self, data: Dict, pdf_type: str = 'initial') -> List:
        """Create two-column layout with customer info, project overview, and notes below

        Args:
            data: Measure sheet data dictionary
            pdf_type: Either 'initial' or 'final' to determine which status to display
        """
        elements = []

        # Create centered section headers with muted styling
        customer_header = Paragraph("Customer Information", self.styles['MutedSectionHeader'])
        project_header = Paragraph("Project Overview", self.styles['MutedSectionHeader'])
        
        # Header layout table with form lines
        header_table = Table([[customer_header, project_header]], colWidths=[5.5*inch, 5.5*inch])
        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(header_table)
        
        # Add form lines under section titles
        form_lines = Table([['_' * 60, '_' * 60]], colWidths=[5.5*inch, 5.5*inch])
        form_lines.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#CCCCCC')),
        ]))
        elements.append(form_lines)

        # CUSTOMER INFORMATION TABLE (Left Column)
        customer_info = [
            ["Customer Name:", data.get('customer_name', 'N/A')],
            ["Email:", data.get('customer_email', 'N/A')],
            ["Phone:", data.get('customer_phone', 'N/A')],
            ["Site:", data.get('full_address', 'N/A')],
            ["Branch:", data.get('branch', 'Tampa')],
            ["Created By:", data.get('created_by', 'N/A')],
            ["Date:", datetime.now().strftime('%Y-%m-%d')],
            ["Project Number:", data.get('project_number', 'N/A')],
            ["Measure Sheet:", data.get('project_number', 'N/A').replace('P-', 'M-')]
        ]

        customer_table = Table(customer_info, colWidths=[2*inch, 3*inch])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.white),  # White background for all cells
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),    # Bold labels in black
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),    # Values in black
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),  # Bold labels only
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),       # Regular values
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
            # Add thin horizontal lines between rows
            ('LINEBELOW', (0, 0), (-1, 0), 0.5, colors.grey),
            ('LINEBELOW', (0, 1), (-1, 1), 0.5, colors.grey),
            ('LINEBELOW', (0, 2), (-1, 2), 0.5, colors.grey),
            ('LINEBELOW', (0, 3), (-1, 3), 0.5, colors.grey),
            ('LINEBELOW', (0, 4), (-1, 4), 0.5, colors.grey),
            ('LINEBELOW', (0, 5), (-1, 5), 0.5, colors.grey),
            ('LINEBELOW', (0, 6), (-1, 6), 0.5, colors.grey),
            ('LINEBELOW', (0, 7), (-1, 7), 0.5, colors.grey),
            ('LINEBELOW', (0, 8), (-1, 8), 0.5, colors.grey),
        ]))

        # PROJECT OVERVIEW TABLE (Right Column)
        # Get line item counts
        # Try both 'line_items' (used by initial PDF) and 'lines' (used by other contexts)
        lines = data.get('line_items', data.get('lines', []))
        # Filter by measure_type based on PDF type
        if lines and len(lines) > 0 and isinstance(lines[0], dict) and 'measure_type' in lines[0]:
            if pdf_type == 'final':
                # For Final PDF, use Final measure lines
                filtered_lines = [line for line in lines if line.get('measure_type') == 'Final']
            else:
                # For Initial PDF, use Initial measure lines
                filtered_lines = [line for line in lines if line.get('measure_type') == 'Initial']
        else:
            # If no measure_type field, assume all lines are for the current PDF type
            # For Initial PDF, get_initial_line_items already filters, so use all lines
            # For Final PDF, this shouldn't happen, but if it does, use all lines
            filtered_lines = lines  # Already filtered or empty
        
        # Product Types should sum quantities, not count lines
        windows_count = sum(int(line.get('quantity') or 1) for line in filtered_lines if line.get('product_type') == 'Windows')
        sgd_count = sum(int(line.get('quantity') or 1) for line in filtered_lines if line.get('product_type') == 'Sliding Glass Door')
        swing_count = sum(int(line.get('quantity') or 1) for line in filtered_lines if line.get('product_type') == 'Swing Door')
        spec_count = sum(int(line.get('quantity') or 1) for line in filtered_lines if line.get('product_type') == 'Specialty Door')
        # Total Line Items should sum all quantities for the respective measure type, not count lines
        # Convert quantity to int, defaulting to 1 if None or 0
        total_count = sum(int(line.get('quantity') or 1) for line in filtered_lines)
        print(f"🔍 DEBUG PDF Total Line Items: pdf_type={pdf_type}, filtered_lines_count={len(filtered_lines)}, total_count={total_count}")
        print(f"🔍 DEBUG Quantities: {[line.get('quantity') for line in filtered_lines]}")
        # Use final_measure_status for Final PDFs, measure_status for Initial PDFs
        if pdf_type == 'final':
            status = data.get('final_measure_status', 'Not Started')
        else:
            status = data.get('measure_status', 'Draft')

        # Get service options
        lift_scaffold = data.get('lift_scaffold')
        pool_screen = data.get('pool_screen')
        roof_access = data.get('roof_access')
        finance = data.get('finance')

        # Format as Yes/No values
        lift_value = "Yes" if lift_scaffold and lift_scaffold not in (None, 'To be determined') else "No"
        pool_value = "Yes" if pool_screen and pool_screen not in (None, 'To be determined') else "No"
        roof_value = "Yes" if roof_access and roof_access not in (None, 'To be determined') else "No"
        finance_value = "Yes" if finance and finance not in (None, 'To be determined') else "No"

        # Get manufacturers
        manufacturers = data.get('manufacturers', [])
        if isinstance(manufacturers, str):
            try:
                import json
                manufacturers = json.loads(manufacturers)
            except:
                manufacturers = []
        elif manufacturers is None:
            manufacturers = []
        
        manufacturer_text = ', '.join(manufacturers) if manufacturers else 'None selected'

        # Get version number
        version = data.get('version', '1')
        
        project_info = [
            ["Total Line Items:", str(total_count)],
            ["Product Types:", f"Windows: {windows_count} | SGD: {sgd_count} | Swing: {swing_count} | Spec: {spec_count}"],
            ["Version:", str(version)],
            ["Status:", status],
            ["Lift/Scaffold:", lift_value],
            ["Pool Screen:", pool_value],
            ["Roof Access:", roof_value],
            ["Finance:", finance_value],
            ["Manufacturers:", manufacturer_text]
        ]

        project_table = Table(project_info, colWidths=[2*inch, 3*inch])
        project_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.white),  # White background for all cells
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),    # Bold labels in black
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),    # Values in black
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),  # Bold labels only
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),       # Regular values
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 20),
            # Add thin horizontal lines between rows
            ('LINEBELOW', (0, 0), (-1, 0), 0.5, colors.grey),
            ('LINEBELOW', (0, 1), (-1, 1), 0.5, colors.grey),
            ('LINEBELOW', (0, 2), (-1, 2), 0.5, colors.grey),
            ('LINEBELOW', (0, 3), (-1, 3), 0.5, colors.grey),
            ('LINEBELOW', (0, 4), (-1, 4), 0.5, colors.grey),
            ('LINEBELOW', (0, 5), (-1, 5), 0.5, colors.grey),
            ('LINEBELOW', (0, 6), (-1, 6), 0.5, colors.grey),
            ('LINEBELOW', (0, 7), (-1, 7), 0.5, colors.grey),
            ('LINEBELOW', (0, 8), (-1, 8), 0.5, colors.grey),
        ]))

        # Create two-column layout with margins
        layout_table = Table([[customer_table, project_table]], colWidths=[5.5*inch, 5.5*inch])
        layout_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0.2*inch),  # Add left margin
            ('RIGHTPADDING', (0, 0), (-1, -1), 0.2*inch), # Add right margin
            ('SPACEAFTER', (0, 0), (-1, -1), 15),
        ]))
        elements.append(layout_table)

        # NOTES SECTION (Below both columns)
        elements.append(Spacer(1, 25))
        notes_header_style = ParagraphStyle(
            name='NotesHeader',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=12,
            spaceAfter=8,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold',
            textColor=colors.black
        )
        elements.append(Paragraph("Initial Notes:", notes_header_style))
        elements.append(Spacer(1, 8))

        # Check both 'general_notes' (from database) and 'notes' (legacy/alternative)
        notes = data.get('general_notes') or data.get('notes', '')
        if not notes or notes.strip() == '':
            # Create a softer placeholder with gray italic styling
            notes_placeholder = '<i><font color="gray">No additional notes at this time.</font></i>'
            notes_paragraph = Paragraph(notes_placeholder, self.styles['Normal'])
        else:
            notes_paragraph = Paragraph(notes, self.styles['Normal'])
        elements.append(notes_paragraph)

        return elements

    def _create_initial_general_preferences_section(self, data: Dict) -> List:
        """General Preferences section removed - content moved to Project Overview"""
        return []  # Empty - manufacturers and notes now in Project Overview section

    def _create_project_specifications_section(self, data: Dict) -> List:
        """Create project specifications section"""
        elements = []
        
        elements.append(Paragraph("Project Specifications", self.styles['CustomHeading']))
        
        # Get specifications from the measure sheet data
        # These would come from the sheet_metadata when creating the measure sheet
        specs_info = [
            ["Glass Type:", data.get('glass_type', 'To be determined')],
            ["Frame Color:", data.get('frame_color', 'To be determined')],
            ["Glass Color:", data.get('glass_color', 'To be determined')],
            ["Frame Type:", data.get('frame_type', 'To be determined')],
            ["Lift/Scaffold Required:", data.get('lift_scaffold', 'To be determined')],
            ["Pool Screen:", data.get('pool_screen', 'To be determined')],
            ["Roof Access:", data.get('roof_access', 'To be determined')],
            ["Finance:", data.get('finance', 'To be determined')]
        ]
        
        specs_table = Table(specs_info, colWidths=[2*inch, 4*inch])
        specs_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#2c3e50')),  # Updated to dark blue theme
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ]))
        
        elements.append(specs_table)
        return elements

    def _group_line_items_by_product_type(self, line_items: List) -> Dict:
        """Group line items by their product type"""
        groups = {}
        for item in line_items:
            product_type = item.get('product_type', 'Unknown')
            if product_type not in groups:
                groups[product_type] = []
            groups[product_type].append(item)
        return groups

    def _create_no_items_section(self, product_type: str) -> List:
        """Create a placeholder section when no items exist for a product type"""
        elements = []

        # Section title
        title_text = f"{product_type}"
        title_paragraph = Paragraph(title_text, self.styles['CustomHeadingLeft'])
        
        # No items message
        message_style = ParagraphStyle(
            'NoItemsMessage',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#6c757d'),
            alignment=TA_CENTER,
            spaceAfter=20
        )
        message_text = f"No {product_type.lower()} items in this measure sheet."
        message_paragraph = Paragraph(message_text, message_style)
        
        # Keep title and message together on the same page
        section_content = [
            title_paragraph,
            Spacer(1, 10),
            message_paragraph,
            Spacer(1, 15)  # Reduced spacing since we now have proper footer margins
        ]
        elements.append(KeepTogether(section_content))

        return elements

    def _generate_product_summary(self, product_type: str, items: List, measure_sheet_data: Dict = None) -> Dict:
        """
        Generate summary statistics for a product group.

        Returns a dictionary with:
        - count: Total quantity (sum of quantities, not count of lines)
        - value_distribution: Dict of field_name -> {value: quantity_sum}
        """
        # Sum quantities instead of counting lines
        total_quantity = sum(int(item.get('quantity', 1)) for item in items)
        
        summary = {
            'count': total_quantity,  # Now represents total quantity, not line count
            'value_distribution': {}  # All fields with their quantity sums
        }

        if not items:
            return summary

        # Get all field names from first item (excluding metadata fields and service options)
        sample_item = items[0]
        # Service options are measure sheet-level, not line item attributes, so exclude them
        # Also exclude database metadata fields (ids, timestamps, etc.) and free-form text fields
        excluded_fields = ['id', 'line_id', 'line_item_number', 'product_type', 'quantity',
                          'measure_sheet_id', 'measure_type', 'created_at', 'updated_at', 'notes',
                          'lift_scaffold', 'pool_screen', 'roof_access', 'finance']
        field_names = [key for key in sample_item.keys() if key not in excluded_fields]

        # Build value distribution for each field - sum quantities instead of counting
        for field_name in field_names:
            value_counts = {}

            for item in items:
                value = item.get(field_name)
                quantity = int(item.get('quantity', 1))
                # Convert to string for consistent comparison, keep empty values for missing field detection
                if value is not None:
                    str_value = str(value)
                    value_counts[str_value] = value_counts.get(str_value, 0) + quantity

            # Always store the field in value_distribution, even if empty
            # This ensures key_fields can always find the field and display "None (X)" if needed
            summary['value_distribution'][field_name] = value_counts

        # Apply measure sheet defaults for fields that don't exist in line items
        # Generic system that works for ALL default fields across ALL product types
        if measure_sheet_data:
            # Map product type to prefix for toggle/default field names
            product_prefix_map = {
                'Windows': 'window',
                'Sliding Glass Door': 'sgd',
                'Swing Door': 'swing_door',
                'Specialty Door': 'spec_door'
            }
            
            prefix = product_prefix_map.get(product_type, '')
            if prefix:
                # Field name transformations: line item field name -> toggle field name
                # Handles inconsistencies like glass_make_up -> glass_makeup, material_type -> material
                def get_toggle_field_name(line_item_field):
                    # Special cases for field name transformations
                    transformations = {
                        'glass_make_up': 'glass_makeup',
                        'material_type': 'material',
                        'hardware_finish': 'hardware_finish',
                        'door_finish': 'door_finish',
                        'frame_color': 'frame_color',
                        'glass_color': 'glass_color',
                        'glass_rating': 'glass_rating',
                        'privacy_glass': 'privacy_glass',
                        'tempered_glass': 'tempered_glass',
                        'install_method': 'install_method',
                        'bore_prep': 'bore_prep',
                        'prefinish': 'prefinish',
                        'finish': 'finish'
                    }
                    return transformations.get(line_item_field, line_item_field)
                
                # Check all fields in value_distribution (from key_fields)
                # Apply defaults when toggle is ON, regardless of line item values
                for field_name in summary['value_distribution'].keys():
                    # Convert line item field name to toggle field name
                    toggle_field_suffix = get_toggle_field_name(field_name)
                    toggle_field = f"{prefix}_same_{toggle_field_suffix}"
                    default_field = f"default_{prefix}_same_{toggle_field_suffix}"

                    # Check if toggle is "yes" and default value exists
                    toggle_value = measure_sheet_data.get(toggle_field, False)
                    default_value = measure_sheet_data.get(default_field, '')

                    # Apply default when toggle is ON and default value exists
                    # This overrides any line item values to ensure consistency
                    if (toggle_value in [True, 1, '1', 'Yes', 'yes'] and default_value and default_value.strip()):
                        # Apply default to all items (sum of all quantities)
                        summary['value_distribution'][field_name] = {default_value: total_quantity}
            
            # Add manufacturer information from measure sheet data (not line items)
            manufacturers = measure_sheet_data.get('manufacturers', [])
            if isinstance(manufacturers, str):
                try:
                    import json
                    manufacturers = json.loads(manufacturers)
                except:
                    manufacturers = []
            elif manufacturers is None:
                manufacturers = []
            
            if manufacturers:
                manufacturer_text = ', '.join(manufacturers)
                # Sum quantities for manufacturer count
                summary['value_distribution']['product_mfg'] = {manufacturer_text: total_quantity}

        return summary

    def _create_product_type_section(self, product_type: str, items: List, measure_sheet_data: Dict = None) -> List:
        """Create a complete section for a product type including summary and table"""
        elements = []

        # Section title
        title_text = f"{product_type}"
        title_paragraph = Paragraph(title_text, self.styles['CustomHeadingLeft'])

        # Generate summary with default awareness
        summary = self._generate_product_summary(product_type, items, measure_sheet_data)

        # Add summary paragraphs
        summary_elements = self._create_summary_paragraphs(summary, product_type)

        # Add product-specific table
        table_elements = self._create_product_type_table(product_type, items, measure_sheet_data)
        
        # Keep title, summary, and table together on the same page
        section_content = [
            title_paragraph,
            Spacer(1, 10),
            *summary_elements,
            Spacer(1, 15),
            *table_elements,
            Spacer(1, 15)  # Reduced spacing since we now have proper footer margins
        ]
        elements.append(KeepTogether(section_content))

        return elements

    def _create_summary_paragraphs(self, summary: Dict, product_type: str) -> List:
        """
        Create plain English summary paragraphs following the developer prompt requirements.

        For all product types:
        1. Missing Field Commentary - Report missing critical fields
        2. Consistency Commentary - Note fields where all items are the same
        3. Difference Commentary - Highlight fields with multiple values
        4. Special Commentary - Product-specific notes (e.g., Stucco for Windows)
        """
        elements = []

        summary_style = ParagraphStyle(
            'SummaryParagraph',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            spaceAfter=10,
            alignment=TA_LEFT
        )

        # Field name to plain English mapping
        field_labels = {
            'material_type': 'Material',
            'glass_rating': 'Glass Rating',
            'frame_color': 'Frame Color',
            'frame_depth': 'Frame Depth',
            'track_depth': 'Track Depth',
            'glass_make_up': 'Glass Make-Up',
            'glass_color': 'Glass Color',
            'privacy_glass': 'Privacy Glass',
            'tempered_glass': 'Tempered Glass',
            'decorative_glass': 'Decorative Glass',
            'fin_flange': 'Frame Type',
            'hardware_finish': 'Hardware Finish',
            'door_finish': 'Door Finish',
            'bore_prep': 'Bore Prep',
            'stucco': 'Stucco',
            'unit_type': 'Unit Type',
            'size_code': 'Size Code',
            'cutdown_required': 'Cutdown Required',
            'int_trim': 'Interior Trim',
            'int_casing_pattern': 'Int. Casing Pattern',
            'ext_trim': 'Exterior Trim',
            'ext_casing_pattern': 'Ext. Casing Pattern',
            'grid_type': 'Grid Type',
            'grid_vertical_qty': 'Grid Vertical',
            'grid_horizontal_qty': 'Grid Horizontal',
            'mulled': 'Mulled Units',
            'wocd': 'WOCD',
            'product_mfg': 'Manufacturer'
        }

        # Define critical fields for each product type
        critical_fields_by_type = {
            'Windows': ['material_type', 'frame_color', 'glass_make_up', 'glass_color', 'glass_rating'],
            'Sliding Glass Door': ['material_type', 'frame_color', 'glass_make_up', 'glass_rating'],
            'Swing Door': ['material_type', 'frame_color', 'hardware_finish', 'door_finish', 'glass_rating'],
            'Specialty Door': ['material_type', 'frame_color', 'unit_type', 'glass_rating']
        }

        # Add Summary header
        elements.append(Paragraph("<b>Summary</b>", summary_style))
        
        # Add item count
        count_text = f"Total Items: <b>{summary['count']}</b>"
        elements.append(Paragraph(count_text, summary_style))
        
        # KEY SPECIFICATIONS BREAKDOWN - Show counts for important fields
        # Ordered according to Product Group Attribute Ordering.txt (Canonical)
        key_fields_by_type = {
            'Windows': ['unit_type', 'material_type', 'fin_flange', 'frame_color', 'glass_make_up', 'glass_color', 'glass_rating', 'privacy_glass', 'tempered_glass', 'grid_type', 'int_trim', 'ext_trim', 'int_casing_pattern', 'ext_casing_pattern', 'product_mfg', 'mulled', 'stucco'],
            'Sliding Glass Door': ['unit_type', 'material_type', 'frame_color', 'glass_make_up', 'glass_color', 'glass_rating', 'privacy_glass', 'tempered_glass', 'grid_type', 'hardware_finish', 'door_finish', 'int_trim', 'ext_trim', 'int_casing_pattern', 'ext_casing_pattern', 'product_mfg', 'track_depth'],
            'Swing Door': ['unit_type', 'material_type', 'frame_depth', 'frame_color', 'glass_make_up', 'glass_color', 'glass_rating', 'privacy_glass', 'tempered_glass', 'hardware_finish', 'door_finish', 'int_trim', 'ext_trim', 'int_casing_pattern', 'ext_casing_pattern', 'product_mfg', 'bore_prep'],
            'Specialty Door': ['unit_type', 'material_type', 'frame_depth', 'frame_color', 'glass_make_up', 'glass_color', 'glass_rating', 'privacy_glass', 'tempered_glass', 'hardware_finish', 'door_finish', 'int_trim', 'ext_trim', 'int_casing_pattern', 'ext_casing_pattern', 'product_mfg', 'bore_prep']
        }
        
        key_fields = key_fields_by_type.get(product_type, [])
        breakdown_parts = []
        
        for field_name in key_fields:
            # Ensure field exists in value_distribution (initialize if missing)
            if field_name not in summary['value_distribution']:
                summary['value_distribution'][field_name] = {}
            
            values_dict = summary['value_distribution'].get(field_name, {})
            
            # Calculate items with meaningful values vs. items with no value
            meaningful_values = {k: v for k, v in values_dict.items() if k not in ['', '-', 'N/A', 'None', 'null']}
            
            # Calculate count of items with meaningful values
            meaningful_count = sum(meaningful_values.values())
            
            # Calculate count of items with no/empty values
            empty_count = summary['count'] - meaningful_count
            
            # Always show key fields, even if all values are empty
            if meaningful_values or empty_count > 0:
                field_label = field_labels.get(field_name, field_name.replace('_', ' ').title())
                # Format: "Frame Color: White (10), Bronze (3), None (2)"
                value_parts = [f"{val} ({count})" for val, count in sorted(meaningful_values.items(), key=lambda x: -x[1])]
                
                # Add "None" entry if some items don't have a value for this field
                if empty_count > 0:
                    value_parts.append(f"None ({empty_count})")
                
                # If all values are empty, show "None (total_count)"
                if not value_parts and empty_count > 0:
                    value_parts.append(f"None ({empty_count})")
                
                breakdown_parts.append(f"<b>{field_label}:</b> {', '.join(value_parts)}")
        
        if breakdown_parts:
            breakdown_text = "<br/>".join(breakdown_parts)
            elements.append(Paragraph(breakdown_text, summary_style))
            elements.append(Spacer(1, 8))

        # RULE 1: MISSING FIELD COMMENTARY
        # Check for critical missing fields based on product type
        critical_fields = critical_fields_by_type.get(product_type, [])
        if critical_fields:
            missing_fields = []

            for field_name in critical_fields:
                # Check if field is missing or has no values
                actual_values = summary['value_distribution'].get(field_name, {})
                # Consider field missing if there are no values or only empty/dash values
                if not actual_values or (len(actual_values) == 1 and list(actual_values.keys())[0] in ['', '-', 'N/A']):
                    missing_fields.append(field_labels.get(field_name, field_name.replace('_', ' ')))

            if missing_fields:
                missing_text = f"<b>Missing Fields:</b> No values listed for {', '.join(missing_fields)}. These details are very important."
                elements.append(Paragraph(missing_text, summary_style))

        # Helper function to convert numbers to ordinals (1st, 2nd, 3rd, etc.)
        def to_ordinal(value):
            """Convert numeric floor values to ordinal strings (1st, 2nd, 3rd, etc.)"""
            try:
                num = int(value)
                if 10 <= num % 100 <= 20:
                    suffix = 'th'
                else:
                    suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(num % 10, 'th')
                return f"{num}{suffix}"
            except (ValueError, TypeError):
                return value

        # RULE 2: CONSISTENCY COMMENTARY
        # Report fields where ALL items have the same value
        consistency_parts = []
        # Boolean fields that should display as Yes/No
        boolean_fields = ['wocd', 'mulled', 'lift_scaffold', 'pool_screen', 'roof_access', 'cutdown_required', 'oriel_sash']

        for field_name, values_dict in summary['value_distribution'].items():
            # Field is consistent if only one unique value across all items
            if len(values_dict) == 1 and summary['count'] > 0:
                # Get the single value and its count
                single_value = list(values_dict.keys())[0]
                value_count = list(values_dict.values())[0]

                # Only report if all items have this value (not just some)
                if value_count == summary['count'] and single_value not in ['', '-', 'N/A']:
                    field_label = field_labels.get(field_name, field_name.replace('_', ' '))

                    # Format boolean values as Yes/No
                    display_value = single_value
                    if field_name in boolean_fields:
                        if str(single_value) in ['1', 'True', 'true', 1, True]:
                            display_value = 'Yes'
                        elif str(single_value) in ['0', 'False', 'false', 0, False]:
                            display_value = 'No'

                    # Format floor values as ordinals (1st, 2nd, 3rd)
                    if field_name == 'floor':
                        display_value = to_ordinal(single_value)

                    # Store as "value field_label" for natural language
                    consistency_parts.append(f"{display_value} {field_label.lower()}")

        if consistency_parts:
            # Join parts with commas and "and" for the last item
            if len(consistency_parts) == 1:
                joined = consistency_parts[0]
            elif len(consistency_parts) == 2:
                joined = f"{consistency_parts[0]} and {consistency_parts[1]}"
            else:
                joined = ", ".join(consistency_parts[:-1]) + f", and {consistency_parts[-1]}"

            consistency_text = f"<b>Consistency:</b> All items have {joined}."
            elements.append(Paragraph(consistency_text, summary_style))

        # RULE 3: DIFFERENCE COMMENTARY
        # Report fields where values vary
        variation_parts = []
        # Boolean fields that should display as Yes/No
        boolean_fields = ['wocd', 'mulled', 'lift_scaffold', 'pool_screen', 'roof_access', 'cutdown_required', 'oriel_sash']

        for field_name, values_dict in summary['value_distribution'].items():
            # Field varies if more than one unique value
            if len(values_dict) > 1:
                field_label = field_labels.get(field_name, field_name.replace('_', ' '))
                # Format values, converting booleans to Yes/No and floor to ordinals
                formatted_values = []
                for val, count in sorted(values_dict.items(), key=lambda x: -x[1]):
                    display_val = val
                    if field_name in boolean_fields:
                        if str(val) in ['1', 'True', 'true', 1, True]:
                            display_val = 'Yes'
                        elif str(val) in ['0', 'False', 'false', 0, False]:
                            display_val = 'No'
                    elif field_name == 'floor':
                        display_val = to_ordinal(val)
                    formatted_values.append(f"{display_val} ({count})")

                # Format as natural language sentence
                if len(formatted_values) == 2:
                    # "Frame color varies between White (10) and Bronze (3)"
                    variation_text = f"{field_label} varies between {formatted_values[0]} and {formatted_values[1]}"
                else:
                    # "Frame color varies with White (10), Bronze (3), and Tan (2)"
                    joined_values = ", ".join(formatted_values[:-1]) + f", and {formatted_values[-1]}"
                    variation_text = f"{field_label} varies with {joined_values}"

                variation_parts.append(variation_text)

        if variation_parts:
            # Join all variation sentences with periods
            variations_sentence = ". ".join(variation_parts) + "."
            variation_text = f"<b>Variations:</b> {variations_sentence}"
            elements.append(Paragraph(variation_text, summary_style))

        # RULE 4: SPECIAL COMMENTARY - Product-specific notes
        self._add_special_commentary(elements, summary, product_type, field_labels, summary_style)

        elements.append(Spacer(1, 5))

        return elements

    def _add_special_commentary(self, elements: List, summary: Dict, product_type: str,
                               field_labels: Dict, summary_style: ParagraphStyle) -> None:
        """
        Add product-specific special commentary.

        Windows: Stucco pattern commentary
        Sliding Glass Door: Cutdown requirements commentary
        Swing Door: Bore prep and hardware commentary
        Specialty Door: Unit type commentary
        """
        if product_type == 'Windows':
            # STUCCO COMMENTARY - Always mention Stucco if present
            stucco_values = summary['value_distribution'].get('stucco', {})
            if stucco_values:
                # Remove empty/dash values for meaningful commentary
                meaningful_stucco = {k: v for k, v in stucco_values.items() if k not in ['', '-', 'N/A']}

                if meaningful_stucco:
                    if len(meaningful_stucco) == 1:
                        # All same stucco type
                        stucco_type = list(meaningful_stucco.keys())[0]
                        stucco_text = f"<b>Stucco:</b> Stucco pattern is {stucco_type}; verify compatibility with Fin type."
                    else:
                        # Multiple stucco types
                        stucco_parts = [f"{val} ({count})" for val, count in sorted(meaningful_stucco.items())]
                        stucco_text = f"<b>Stucco:</b> Stucco pattern varies: {', '.join(stucco_parts)}. Verify compatibility with Fin type."
                    elements.append(Paragraph(stucco_text, summary_style))

        elif product_type == 'Sliding Glass Door':
            # Cutdown removed from Sliding Glass Door - no commentary needed
            pass

        elif product_type == 'Swing Door':
            # BORE PREP COMMENTARY - Mention bore prep if present
            bore_values = summary['value_distribution'].get('bore_prep', {})
            if bore_values:
                meaningful_bore = {k: v for k, v in bore_values.items() if k not in ['', '-', 'N/A']}

                if meaningful_bore:
                    if len(meaningful_bore) == 1:
                        bore_type = list(meaningful_bore.keys())[0]
                        bore_text = f"<b>Bore Prep:</b> {bore_type} bore prep. Verify hardware compatibility."
                    else:
                        bore_parts = [f"{val} ({count})" for val, count in sorted(meaningful_bore.items())]
                        bore_text = f"<b>Bore Prep:</b> Bore prep varies: {', '.join(bore_parts)}. Verify hardware compatibility for each type."
                    elements.append(Paragraph(bore_text, summary_style))

        elif product_type == 'Specialty Door':
            # UNIT TYPE COMMENTARY - Mention unit types if present
            unit_values = summary['value_distribution'].get('unit_type', {})
            if unit_values:
                meaningful_units = {k: v for k, v in unit_values.items() if k not in ['', '-', 'N/A']}

                if meaningful_units:
                    if len(meaningful_units) == 1:
                        unit_type = list(meaningful_units.keys())[0]
                        unit_text = f"<b>Unit Type:</b> {unit_type} type. Verify specifications match requirements."
                    else:
                        unit_parts = [f"{val} ({count})" for val, count in sorted(meaningful_units.items())]
                        unit_text = f"<b>Unit Type:</b> Multiple unit types: {', '.join(unit_parts)}. Review specifications for each type."
                    elements.append(Paragraph(unit_text, summary_style))

    def _get_product_type_fields(self, product_type: str, measure_type: str = 'Initial') -> List[Dict]:
        """Get field definitions for a specific product type and measure type (Initial or Final)"""
        # For Final measurements, use final_ prefix instead of _initial suffix
        # Database uses: final_width, final_height, leg_height_final (inconsistent naming)
        if measure_type == 'Final':
            width_field = 'final_width'
            height_field = 'final_height'
            leg_height_field = 'leg_height_final'  # Exception: uses suffix
            notes_field = 'final_notes'
        else:
            width_field = 'width_initial'
            height_field = 'height_initial'
            leg_height_field = 'leg_height_initial'
            notes_field = 'notes'
        
        # Define field configurations based on validation.js
        # For Final measure sheets, remove Grid V and Grid H, add Buck
        windows_fields = [
            {'name': 'line_item_number', 'header': 'L #', 'width': 0.48},
            {'name': 'room', 'header': 'Rm', 'width': 0.75},
            {'name': 'floor', 'header': 'Fl', 'width': 0.38},
            {'name': 'quantity', 'header': 'Q', 'width': 0.33},
            {'name': 'unit_type', 'header': 'Unit', 'width': 0.65},
            {'name': width_field, 'header': 'W', 'format': 'decimal', 'width': 0.52},
            {'name': height_field, 'header': 'H', 'format': 'decimal', 'width': 0.52},
            {'name': leg_height_field, 'header': 'Leg H', 'format': 'decimal', 'width': 0.52},
            # {'name': 'glass_rating', 'header': 'Glass Rating'},  # Hidden from UI - kept for logic
            {'name': 'glass', 'header': 'Glass', 'width': 0.7},  # Combined Priv/TMP
            {'name': 'grid_type', 'header': 'Grid', 'width': 1.0},  # Expanded width - Grid V/H now concatenated
        ]
        
        # Oriel Sash is now concatenated into unit_type for Windows (Initial only)
        # No separate column needed
        
        windows_fields.extend([
            {'name': 'wocd', 'header': 'WOCD', 'format': 'boolean', 'width': 0.48},
            {'name': 'mulled', 'header': 'Mull', 'format': 'boolean', 'width': 0.38},
            {'name': 'fin_flange', 'header': 'F/F', 'width': 0.65},
            {'name': 'trim', 'header': 'Trim', 'width': 0.8},  # Combined Int/Ext Trim
            {'name': 'stucco', 'header': 'Stu', 'width': 0.48},
        ])
        
        # Add Buck only for Final measure sheets
        if measure_type == 'Final':
            windows_fields.append({'name': 'buck', 'header': 'Buck', 'width': 0.48})
        
        windows_fields.append({'name': notes_field, 'header': 'Notes', 'width': 1.3, 'align': 'LEFT'})
        
        field_configs = {
            'Windows': windows_fields,
            'Sliding Glass Door': [
                {'name': 'line_item_number', 'header': 'L #', 'width': 0.4},
                {'name': 'room', 'header': 'Rm', 'width': 0.63},
                {'name': 'floor', 'header': 'Fl', 'width': 0.35},
                {'name': 'quantity', 'header': 'Q', 'width': 0.26},
                {'name': 'unit_type', 'header': 'Unit', 'width': 0.55},
                {'name': width_field, 'header': 'W', 'format': 'decimal', 'width': 0.5},
                {'name': height_field, 'header': 'H', 'format': 'decimal', 'width': 0.5},
                {'name': 'track_depth', 'header': 'Track Depth', 'format': 'decimal', 'width': 0.6},
                {'name': 'size_code', 'header': 'Size', 'width': 0.5},
                {'name': 'glass', 'header': 'Glass', 'width': 0.7},  # Combined Priv/TMP (TMP only for SGD)
                {'name': 'grid_type', 'header': 'Grid', 'width': 1.0},  # Expanded width - Grid V/H now concatenated
            ] + [
                {'name': 'wocd', 'header': 'WOCD', 'format': 'boolean', 'width': 0.4},
                {'name': 'fin_flange', 'header': 'F/F', 'width': 0.55},
                {'name': 'trim', 'header': 'Trim', 'width': 0.8},  # Combined Int/Ext Trim
                {'name': 'stucco', 'header': 'Stu', 'width': 0.4},
            ] + ([
                {'name': 'buck', 'header': 'Buck', 'width': 0.48},
            ] if measure_type == 'Final' else []) + [
                {'name': notes_field, 'header': 'Notes', 'width': 1.3, 'align': 'LEFT'},
            ],
            'Swing Door': [
                {'name': 'line_item_number', 'header': 'L #', 'width': 0.35},
                {'name': 'room', 'header': 'Rm', 'width': 0.6},
                {'name': 'quantity', 'header': 'Q', 'width': 0.35},
                {'name': 'unit_type', 'header': 'Unit', 'width': 0.6},
                {'name': width_field, 'header': 'W', 'format': 'decimal', 'width': 0.55},
                {'name': height_field, 'header': 'H', 'format': 'decimal', 'width': 0.55},
                {'name': 'frame_depth', 'header': 'Frame Depth', 'format': 'decimal', 'width': 0.6},
                {'name': 'grid_type', 'header': 'Grid', 'width': 1.0},  # Expanded width - Grid V/H now concatenated
            ] + ([
                {'name': 'decorative_glass', 'header': 'Dec Glass', 'width': 0.55},
                {'name': 'glass', 'header': 'Glass', 'width': 0.7},  # Combined Priv/TMP
            ] if measure_type == 'Initial' else []) + [
                {'name': 'hardware_finish', 'header': 'Hardware', 'width': 0.65},
                {'name': 'door_finish', 'header': 'Door Fin', 'width': 0.65},
                {'name': 'bore_prep', 'header': 'Bore Prep', 'width': 0.65},
                {'name': 'int_casing_pattern', 'header': 'I. Ca', 'width': 0.55},
                {'name': 'trim', 'header': 'Trim', 'width': 0.8},  # Combined Int/Ext Trim
                {'name': 'stucco', 'header': 'Stu', 'width': 0.5},
            ] + ([
                {'name': 'buck', 'header': 'Buck', 'width': 0.5},
            ] if measure_type == 'Final' else []) + [
                {'name': notes_field, 'header': 'Notes', 'width': 1.0 if measure_type == 'Initial' else 1.75, 'align': 'LEFT'},
            ],
            'Specialty Door': [
                {'name': 'line_item_number', 'header': 'L #', 'width': 0.35},
                {'name': 'room', 'header': 'Rm', 'width': 0.6},
                {'name': 'floor', 'header': 'Fl', 'width': 0.4},
                {'name': 'quantity', 'header': 'Q', 'width': 0.35},
                {'name': 'unit_type', 'header': 'Unit', 'width': 0.6},
                {'name': width_field, 'header': 'W', 'format': 'decimal', 'width': 0.45},
                {'name': height_field, 'header': 'H', 'format': 'decimal', 'width': 0.45},
                {'name': 'frame_depth', 'header': 'Frame Depth', 'format': 'decimal', 'width': 0.6},
                # {'name': 'material_type', 'header': 'Material'},  # Hidden from UI
                # {'name': 'frame_color', 'header': 'Frame Color'},  # Hidden from UI
                # {'name': 'glass_make_up', 'header': 'Glass Make-Up'},  # Hidden from UI
                # {'name': 'glass_rating', 'header': 'Glass Rating'},  # Hidden from UI
                # {'name': 'glass_color', 'header': 'Glass Color'},  # Hidden from UI
                {'name': 'grid_type', 'header': 'Grid', 'width': 1.0},  # Expanded width - Grid V/H now concatenated
            ] + ([
                {'name': 'glass', 'header': 'Glass', 'width': 0.7},  # Combined Priv/TMP
            ] if measure_type == 'Initial' else []) + [
                {'name': 'hardware_finish', 'header': 'Hardware', 'width': 0.65},
                {'name': 'door_finish', 'header': 'Door Fin', 'width': 0.65},
                {'name': 'int_casing_pattern', 'header': 'I. Ca', 'width': 0.55},
                {'name': 'trim', 'header': 'Trim', 'width': 0.8},  # Combined Int/Ext Trim
                {'name': 'stucco', 'header': 'Stu', 'width': 0.5},
            ] + ([
                {'name': 'buck', 'header': 'Buck', 'width': 0.5},
            ] if measure_type == 'Final' else []) + [
                {'name': notes_field, 'header': 'Notes', 'width': 1.75, 'align': 'LEFT'},
            ]
        }

        return field_configs.get(product_type, [])

    def _create_product_type_table(self, product_type: str, items: List, measure_sheet_data: Dict = None) -> List:
        """Create a table for a specific product type with only relevant fields"""
        print(f"🔍 PDF Debug - _create_product_type_table called: product_type='{product_type}', items_count={len(items)}", flush=True)
        elements = []
        
        # Map product type to prefix for default field names
        product_prefix_map = {
            'Windows': 'window',
            'Sliding Glass Door': 'sgd',
            'Swing Door': 'swing_door',
            'Specialty Door': 'spec_door'
        }
        prefix = product_prefix_map.get(product_type, '')

        # Get field configuration for this product type
        field_configs = self._get_product_type_fields(product_type)

        if not field_configs:
            return elements

        # Build headers (exclude oriel_sash for Windows and Grid V/H for all as they're concatenated)
        headers = []
        filtered_field_configs = []
        for config in field_configs:
            if config['name'] == 'oriel_sash' and product_type == 'Windows':
                continue  # Skip oriel_sash header for Windows (concatenated into unit_type)
            if config['name'] in ['grid_vertical_qty', 'grid_horizontal_qty']:
                continue  # Skip Grid V and Grid H headers (concatenated into grid_type)
            headers.append(config['header'])
            filtered_field_configs.append(config)

        # Build data rows
        data_rows = []
        for item in items:
            row = []
            for config in filtered_field_configs:
                field_name = config['name']
                
                # Special handling: Concatenate Oriel Sash into Unit Type for Windows (Initial only)
                if field_name == 'unit_type' and product_type == 'Windows':
                    unit_type_value = item.get('unit_type', '')
                    oriel_sash_value = item.get('oriel_sash')
                    # Debug logging
                    print(f"🔍 PDF Debug - Windows unit_type: '{unit_type_value}', oriel_sash: {oriel_sash_value} (type: {type(oriel_sash_value)})", flush=True)
                    # Only concatenate if unit_type is SH (Single Hung) or Combination and oriel_sash is True
                    # unit_type is stored as abbreviation (SH) not full name (Single Hung)
                    # Check for truthy values: any non-zero, non-empty, non-false value
                    is_oriel_sash = bool(oriel_sash_value) and oriel_sash_value not in [0, '0', False, '', 'False', 'false', None]
                    
                    if unit_type_value in ['SH', 'Combination'] and is_oriel_sash:
                        value = f"{unit_type_value} (Oriel Sash)"
                        print(f"✅ PDF Debug - CONCATENATED: '{value}'", flush=True)
                    else:
                        value = unit_type_value
                        if unit_type_value in ['SH', 'Combination']:
                            print(f"❌ PDF Debug - NOT concatenated, unit_type='{unit_type_value}', oriel_sash={oriel_sash_value}, is_oriel_sash={is_oriel_sash}", flush=True)
                # Special handling: Concatenate Grid V and Grid H into Grid Type for all product types
                elif field_name == 'grid_type':
                    grid_type_value = item.get('grid_type', '')
                    grid_v_value = item.get('grid_vertical_qty')
                    grid_h_value = item.get('grid_horizontal_qty')
                    
                    # Convert to integers, defaulting to 0 if None/empty
                    grid_v = int(grid_v_value) if grid_v_value not in [None, '', '0', 0] else 0
                    grid_h = int(grid_h_value) if grid_h_value not in [None, '', '0', 0] else 0
                    
                    # Build the concatenated value
                    if grid_type_value and grid_type_value.strip() and grid_type_value.lower() != 'none':
                        # Grid type exists, add V/H values if they exist
                        if grid_v > 0 or grid_h > 0:
                            value = f"{grid_type_value} {grid_v}V/{grid_h}H"
                        else:
                            value = grid_type_value
                    else:
                        # No grid type - show None
                        value = 'None'
                # Special handling: Combine Interior and Exterior Trim into single Trim column
                elif field_name == 'trim':
                    int_trim_value = item.get('int_trim', '')
                    ext_trim_value = item.get('ext_trim', '')
                    # Format empty/None values
                    int_trim = str(int_trim_value) if int_trim_value and int_trim_value not in [None, '', 'None'] else 'None'
                    ext_trim = str(ext_trim_value) if ext_trim_value and ext_trim_value not in [None, '', 'None'] else 'None'
                    # Combine with line breaks for PDF cell
                    value = f"Int: {int_trim}<br/>Ext: {ext_trim}"
                # Special handling: Combine Privacy Glass and Tempered Glass into single Glass column
                elif field_name == 'glass':
                    privacy_glass_value = item.get('privacy_glass', '')
                    tempered_glass_value = item.get('tempered_glass', '')
                    
                    # Apply defaults if values are missing and measure_sheet_data is available
                    if measure_sheet_data and prefix:
                        # Check for privacy_glass default if missing
                        if not privacy_glass_value or privacy_glass_value in [None, '', 'None']:
                            privacy_toggle = measure_sheet_data.get(f"{prefix}_same_privacy_glass", False)
                            privacy_default = measure_sheet_data.get(f"default_{prefix}_same_privacy_glass", '')
                            if privacy_toggle in [True, 1, '1', 'Yes', 'yes'] and privacy_default and privacy_default.strip():
                                privacy_glass_value = privacy_default
                        
                        # Check for tempered_glass default if missing
                        if not tempered_glass_value or tempered_glass_value in [None, '', 'None']:
                            tempered_toggle = measure_sheet_data.get(f"{prefix}_same_tempered_glass", False)
                            tempered_default = measure_sheet_data.get(f"default_{prefix}_same_tempered_glass", '')
                            if tempered_toggle in [True, 1, '1', 'Yes', 'yes'] and tempered_default and tempered_default.strip():
                                tempered_glass_value = tempered_default
                    
                    # Format empty/None values - handle boolean values (Yes/No, 1/0, True/False)
                    if privacy_glass_value in [1, '1', True, 'Yes', 'yes']:
                        privacy_glass = 'Yes'
                    elif privacy_glass_value in [0, '0', False, 'No', 'no', None, '']:
                        privacy_glass = 'None'
                    else:
                        privacy_glass = str(privacy_glass_value) if privacy_glass_value and privacy_glass_value not in [None, '', 'None'] else 'None'
                    
                    if tempered_glass_value in [1, '1', True, 'Yes', 'yes']:
                        tempered_glass = 'Yes'
                    elif tempered_glass_value in [0, '0', False, 'No', 'no', None, '']:
                        tempered_glass = 'None'
                    else:
                        tempered_glass = str(tempered_glass_value) if tempered_glass_value and tempered_glass_value not in [None, '', 'None'] else 'None'
                    
                    # Combine with line breaks for PDF cell
                    value = f"Priv: {privacy_glass}<br/>TMP: {tempered_glass}"
                else:
                    value = item.get(field_name)

                # Format value based on field type
                if config.get('format') == 'decimal':
                    formatted_value = f"{float(value):.2f}" if value is not None and value != '' else '-'
                elif config.get('format') == 'boolean':
                    formatted_value = 'Yes' if value in [1, '1', True] else 'No' if value in [0, '0', False] else '-'
                else:
                    # For text fields, preserve HTML line breaks for PDF rendering
                    formatted_value = str(value) if value is not None and value != '' else '-'

                row.append(formatted_value)

            data_rows.append(row)

        # Check if custom widths are defined for this product type
        custom_widths = []
        if product_type in ['Windows', 'Sliding Glass Door', 'Swing Door', 'Specialty Door']:
            # Use custom widths for Windows, SGD, Swing Door, and Specialty Door tables
            # Use filtered_field_configs to match the headers and data rows
            try:
                custom_widths = [config.get('width', 0.3) for config in filtered_field_configs]
            except Exception as e:
                pass  # Silently handle custom width retrieval errors
                custom_widths = []
        
        # Create table with dynamic layout
        elements.extend(self._create_initial_table_with_dynamic_layout(
            headers=headers,
            data_rows=data_rows,
            table_title=None,  # No title, already have section header
            left_align_columns=[len(headers)-1] if 'notes' in [c['name'].lower() for c in field_configs] else [],
            custom_widths=custom_widths if custom_widths else None
        ))

        return elements

    def _create_initial_measurements_table(self, data: Dict) -> List:
        """Create initial measurements table organized by product type with summaries"""
        line_items = data.get('line_items', [])
        print(f"🔍 PDF Debug - _create_initial_measurements_table: total_line_items={len(line_items)}", flush=True)
        windows_items = [item for item in line_items if item.get('product_type') == 'Windows']
        print(f"🔍 PDF Debug - Windows items count: {len(windows_items)}", flush=True)
        if windows_items:
            print(f"🔍 PDF Debug - First Windows item: unit_type='{windows_items[0].get('unit_type')}', oriel_sash={windows_items[0].get('oriel_sash')}", flush=True)
        elements = []

        # Group line items by product type
        product_groups = self._group_line_items_by_product_type(line_items)

        # Define product types in display order
        product_types = ['Windows', 'Sliding Glass Door', 'Swing Door', 'Specialty Door']

        for product_type in product_types:
            # Check if this product type has items
            if product_type in product_groups and product_groups[product_type]:
                # Add spacing before each product section (except first)
                if elements:
                    elements.append(Spacer(1, 20))

                # Create section for this product type with measure sheet data for defaults
                elements.extend(self._create_product_type_section(
                    product_type,
                    product_groups[product_type],
                    data  # Pass full data for accessing defaults
                ))
            else:
                # Add spacing before empty sections
                if elements:
                    elements.append(Spacer(1, 20))
                # Create "no items" placeholder
                elements.extend(self._create_no_items_section(product_type))

        return elements

    def _prepare_initial_measure_data(self, data: Dict) -> List[List]:
        """Prepare all data rows for Initial Measure Sheet with all fields"""
        data_rows = []
        lines = data.get('line_items', [])
        
        for line in lines:
            # Safely handle numeric values
            width_initial = line.get('width_initial')
            height_initial = line.get('height_initial')
            quantity = line.get('quantity')
            floor = line.get('floor')
            
            # Format numeric values
            width_str = f"{width_initial:.2f}" if width_initial is not None else "0.00"
            height_str = f"{height_initial:.2f}" if height_initial is not None else "0.00"
            quantity_str = str(quantity) if quantity is not None and quantity != 0 else "1"
            floor_str = str(floor) if floor is not None and floor != "" else "1"
            
            # Helper function to format values
            def format_value(value):
                if value is None or value == '':
                    return '-'
                return str(value)
            
            # Handle grid quantities
            grid_vert_qty = line.get('grid_vertical_qty')
            grid_horiz_qty = line.get('grid_horizontal_qty')
            
            # Create complete row with all fields
            row = [
                str(line.get('line_item_number', 'N/A')),  # Line #
                format_value(line.get('unit_type')),  # Unit Type
                format_value(line.get('room')),  # Room
                floor_str,  # Floor
                quantity_str,  # Qty
                format_value(line.get('size_code')),  # Size Code
                width_str,  # Width
                height_str,  # Height
                format_value(line.get('unit_type')),  # Unit Type (Installation)
                format_value(line.get('material_type')),  # Material Type
                format_value(line.get('frame_color')),  # Frame Color
                format_value(line.get('fin_flange')),  # Fin/Flange
                # Combined Trim (Int/Ext)
                (f"Int: {format_value(line.get('int_trim')) or 'None'}<br/>Ext: {format_value(line.get('ext_trim')) or 'None'}"),
                format_value(line.get('ext_casing_pattern')),  # Ext. Casing Pattern
                format_value(line.get('stucco')),  # Stucco
                format_value(line.get('glass_make_up')),  # Glass Make-Up
                format_value(line.get('glass_rating')),  # Glass Rating
                format_value(line.get('glass_color')),  # Glass Color
                format_value(line.get('decorative_glass') if line.get('decorative_glass') else line.get('privacy_glass')),  # Decorative Glass (Swing Door) or Privacy Glass (Others)
                format_value(line.get('grid_type')),  # Grid Type
                str(grid_vert_qty) if grid_vert_qty is not None else '0',  # Grid Vert Qty
                str(grid_horiz_qty) if grid_horiz_qty is not None else '0',  # Grid Horiz Qty
                format_value(line.get('hardware_finish')),  # Hardware Finish
                format_value(line.get('door_finish')),  # Door Finish
                format_value(line.get('bore_prep')),  # Bore Prep
                format_value(line.get('wocd')),  # WOCD
                format_value(line.get('mulled')),  # Mulled
                format_value(line.get('product_mfg')),  # Manufacturer
                format_value(line.get('notes'))  # Notes
            ]
            data_rows.append(row)
        
        return data_rows

    def _create_hybrid_table_groups(self, all_headers: List[str], all_data_rows: List[List], 
                                  split_points: List[str], table_titles: List[str],
                                  max_columns: int = 10, available_width: float = 8.5*inch) -> List[List]:
        """
        Create table groups using hybrid splitting logic with preferred split points
        Ensures Line # column is always present in every split for context.
        
        Args:
            all_headers: Complete list of all headers
            all_data_rows: Complete data rows with all fields
            split_points: List of column names where splits should occur
            table_titles: Titles for each table group
            max_columns: Maximum columns per table (for auto-splitting within groups)
            available_width: Available width for tables
            
        Returns:
            List of table groups (each group is a list of table elements)
        """
        table_groups = []
        current_start = 0
        
        for i, split_point in enumerate(split_points):
            # Find the split point in headers
            try:
                split_index = all_headers.index(split_point) + 1  # +1 to include the split point
            except ValueError:
                # If split point not found, continue to next
                continue
            
            # Create table group from current_start to split_index
            # Always include Line # (index 0) in every group
            if current_start == 0:
                # First group: include Line # + all columns up to split point
                group_headers = all_headers[current_start:split_index]
                group_data_rows = []
                for row in all_data_rows:
                    group_row = row[current_start:split_index]
                    group_data_rows.append(group_row)
            else:
                # Subsequent groups: include Line # + columns from current_start to split_index
                group_headers = [all_headers[0]] + all_headers[current_start:split_index]
                group_data_rows = []
                for row in all_data_rows:
                    group_row = [row[0]] + row[current_start:split_index]  # Line # + remaining columns
                    group_data_rows.append(group_row)
            
            # Create table(s) for this group using the Initial-specific splitting logic
            group_tables = self._create_initial_table_with_dynamic_layout(
                headers=group_headers,
                data_rows=group_data_rows,
                table_title=table_titles[i] if i < len(table_titles) else f"Table {i+1}",
                max_columns=max_columns,
                left_align_columns=[len(group_headers)-1] if 'Notes' in group_headers else [],  # Left-align Notes if present
                available_width=available_width
            )
            
            table_groups.append(group_tables)
            current_start = split_index
        
        # Handle remaining columns (after last split point)
        if current_start < len(all_headers):
            # Include Line # + remaining columns
            remaining_headers = [all_headers[0]] + all_headers[current_start:]
            remaining_data_rows = []
            
            for row in all_data_rows:
                remaining_row = [row[0]] + row[current_start:]  # Line # + remaining columns
                remaining_data_rows.append(remaining_row)
            
            remaining_tables = self._create_initial_table_with_dynamic_layout(
                headers=remaining_headers,
                data_rows=remaining_data_rows,
                table_title=table_titles[-1] if len(table_titles) > len(split_points) else f"Table {len(split_points)+1}",
                max_columns=max_columns,
                left_align_columns=[len(remaining_headers)-1] if 'Notes' in remaining_headers else [],
                available_width=available_width
            )
            
            table_groups.append(remaining_tables)
        
        return table_groups

    def _prepare_final_measure_data(self, data: Dict, final_to_initial: Dict) -> List[List]:
        """Prepare all data rows for Final Measure Sheet with all fields"""
        data_rows = []
        lines = data.get('lines', [])
        
        for line in lines:
            if line.get('measure_type') == 'Final' and line.get('final_width') and line.get('final_height'):
                # Get initial values for comparison
                line_num = line.get('line_item_number')
                initial_line = final_to_initial.get(line_num, {})
                initial_width = initial_line.get('width_initial')
                initial_height = initial_line.get('height_initial')
                initial_leg_height = initial_line.get('leg_height_initial')
                initial_lift_scaffold = initial_line.get('lift_scaffold')
                initial_stucco = initial_line.get('stucco')
                initial_fin_flange = initial_line.get('fin_flange')
                
                # Check for significant differences (> 0.5 inches)
                final_width = line.get('final_width', 0)
                final_height = line.get('final_height', 0)
                final_leg_height = line.get('leg_height_final', 0)
                
                width_diff = abs(float(final_width) - float(initial_width)) if initial_width else 0
                height_diff = abs(float(final_height) - float(initial_height)) if initial_height else 0
                leg_height_diff = abs(float(final_leg_height) - float(initial_leg_height)) if initial_leg_height else 0
                
                # Create cell content with potential red highlighting
                width_cell = f"{final_width:.2f}"
                height_cell = f"{final_height:.2f}"
                leg_height_cell = f"{final_leg_height:.2f}" if final_leg_height else "0.00"
                
                # Check installation conditions for differences
                final_lift_scaffold = line.get('lift_scaffold', '')
                final_stucco = line.get('stucco', '')
                final_fin_flange = line.get('fin_flange', '')
                
                # Format lift/scaffold
                if final_lift_scaffold == '1':
                    lift_scaffold = 'Yes'
                elif final_lift_scaffold == '0':
                    lift_scaffold = 'No'
                else:
                    lift_scaffold = 'N/A'
                
                # Format stucco and fin_flange
                stucco = final_stucco or 'N/A'
                fin_flange = final_fin_flange or 'N/A'
                
                # Create complete row with all fields
                row = [
                    str(line.get('line_item_number', 'N/A')),  # Line #
                    line.get('room', 'N/A'),  # Room
                    line.get('unit_type', 'N/A'),  # Type
                    f"<font color='red'>{width_cell}</font>" if width_diff > 0.5 else width_cell,  # Width
                    f"<font color='red'>{height_cell}</font>" if height_diff > 0.5 else height_cell,  # Height
                    f"<font color='red'>{leg_height_cell}</font>" if leg_height_diff > 0.5 else leg_height_cell,  # Leg Height
                    str(line.get('quantity', 0)),  # Qty
                    f"<font color='red'>{lift_scaffold}</font>" if (initial_lift_scaffold and final_lift_scaffold != initial_lift_scaffold) else lift_scaffold,  # Lift/Scaffold
                    f"<font color='red'>{stucco}</font>" if (initial_stucco and final_stucco != initial_stucco) else stucco,  # Stucco
                    f"<font color='red'>{fin_flange}</font>" if (initial_fin_flange and final_fin_flange != initial_fin_flange) else fin_flange,  # Fin/Flange
                    line.get('final_notes', '')  # Notes
                ]
                data_rows.append(row)
        
        return data_rows

    def _create_final_product_type_section(self, product_type: str, product_lines: List[Dict], initial_lines: Dict, data: Dict) -> List:
        """
        Create a product type section for Final Measure PDF (matching Initial PDF structure)
        with red highlighting for differences from initial measurements
        """
        elements = []
        
        # Add product type title (matching Initial PDF)
        title = Paragraph(product_type, self.styles['CustomHeadingLeft'])
        
        # Prepare table data with comparison logic
        table_data_rows = []
        
        for line in product_lines:
            line_num = line.get('line_item_number')
            initial_line = initial_lines.get(line_num, {})
            
            # Build row data with red highlighting for changes
            row_data = self._build_final_row_with_comparison(line, initial_line, product_type)
            table_data_rows.append(row_data)
        
        # Get field configuration for this product type
        field_config = self._get_product_type_fields(product_type, measure_type='Final')
        
        # Get custom widths from field config (in inches, but NOT multiplied yet - the table method will do that)
        custom_widths = [field.get('width', 0.5) for field in field_config]
        
        # Create table using the Initial table method (which supports custom widths)
        table_elements = self._create_initial_table_with_dynamic_layout(
            headers=[field['header'] for field in field_config],
            data_rows=table_data_rows,
            table_title=None,  # No title, we use the heading instead
            left_align_columns=[i for i, field in enumerate(field_config) if field.get('align') == 'LEFT'],
            custom_widths=custom_widths
        )
        
        # Generate and create summary for this product type
        summary = self._generate_product_summary(product_type, product_lines, data)
        summary_paragraphs = self._create_summary_paragraphs(summary, product_type)
        
        # Add spacing before section
        elements.append(Spacer(1, 20))
        
        # Add title and summary (without KeepTogether to allow natural flow)
        elements.append(title)
        elements.append(Spacer(1, 10))
        elements.extend(summary_paragraphs)
        elements.append(Spacer(1, 15))
        
        # Add table elements (can break across pages)
        elements.extend(table_elements)
        elements.append(Spacer(1, 15))  # After table
        
        return elements
    
    def _format_cell_value(self, value, format_type: str = 'text') -> str:
        """
        Format a cell value based on its format type
        """
        if value is None or value == '':
            return '-'
        
        if format_type == 'decimal':
            try:
                return f"{float(value):.2f}"
            except (ValueError, TypeError):
                return str(value) if value else '-'
        elif format_type == 'boolean':
            if value in [1, '1', True, 'Yes']:
                return 'Yes'
            elif value in [0, '0', False, 'No']:
                return 'No'
            else:
                return '-'
        else:
            return str(value) if value else '-'
    
    def _build_final_row_with_comparison(self, final_line: Dict, initial_line: Dict, product_type: str) -> List:
        """
        Build a table row for a final measurement line, with red highlighting for differences
        """
        # Get field configuration for this product type
        field_config = self._get_product_type_fields(product_type, measure_type='Final')
        
        row = []
        for field in field_config:
            field_name = field['name']
            final_value = final_line.get(field_name, '')
            
            # Special handling: Concatenate Oriel Sash into Unit Type for Windows (Final PDFs too)
            if field_name == 'unit_type' and product_type == 'Windows':
                unit_type_value = final_value or initial_line.get('unit_type', '')
                # Get oriel_sash from initial line (it's an initial measurement detail)
                oriel_sash_value = initial_line.get('oriel_sash')
                # Check for truthy values: 1, '1', True, or any non-zero/non-empty value that's not explicitly False/0/'0'
                is_oriel_sash = (
                    oriel_sash_value in [1, '1', True] or
                    (oriel_sash_value is not None and 
                     oriel_sash_value not in [0, '0', False, '', 'False', 'false'] and
                     str(oriel_sash_value).strip() != '')
                )
                # Only concatenate if unit_type is SH (Single Hung) or Combination and oriel_sash is True
                if unit_type_value in ['SH', 'Combination'] and is_oriel_sash:
                    final_value = f"{unit_type_value} (Oriel Sash)"
                else:
                    final_value = unit_type_value
            
            # Special handling: Concatenate Grid V and Grid H into Grid Type for all product types (Final PDFs)
            elif field_name == 'grid_type':
                grid_type_value = final_value or initial_line.get('grid_type', '')
                # Get Grid V and Grid H from initial line (they're initial measurement details)
                grid_v_value = initial_line.get('grid_vertical_qty')
                grid_h_value = initial_line.get('grid_horizontal_qty')
                
                # Convert to integers, defaulting to 0 if None/empty
                grid_v = int(grid_v_value) if grid_v_value not in [None, '', '0', 0] else 0
                grid_h = int(grid_h_value) if grid_h_value not in [None, '', '0', 0] else 0
                
                # Build the concatenated value
                if grid_type_value and grid_type_value.strip() and grid_type_value.lower() != 'none':
                    # Grid type exists, add V/H values if they exist
                    if grid_v > 0 or grid_h > 0:
                        final_value = f"{grid_type_value} {grid_v}V/{grid_h}H"
                    else:
                        final_value = grid_type_value
                else:
                    # No grid type - show None
                    final_value = 'None'
            
            # Special handling: Combine Interior and Exterior Trim into single Trim column (Final PDFs)
            elif field_name == 'trim':
                # Get trim values from both final and initial lines (prefer final if exists)
                int_trim_final = final_line.get('int_trim', '')
                ext_trim_final = final_line.get('ext_trim', '')
                int_trim_initial = initial_line.get('int_trim', '')
                ext_trim_initial = initial_line.get('ext_trim', '')
                
                # Use final values if they exist, otherwise use initial values
                int_trim_value = int_trim_final if int_trim_final and int_trim_final not in [None, '', 'None'] else int_trim_initial
                ext_trim_value = ext_trim_final if ext_trim_final and ext_trim_final not in [None, '', 'None'] else ext_trim_initial
                
                # Format empty/None values
                int_trim = str(int_trim_value) if int_trim_value and int_trim_value not in [None, '', 'None'] else 'None'
                ext_trim = str(ext_trim_value) if ext_trim_value and ext_trim_value not in [None, '', 'None'] else 'None'
                
                # Combine with line breaks for PDF cell
                final_value = f"Int: {int_trim}<br/>Ext: {ext_trim}"
            
            # Special handling: Combine Privacy Glass and Tempered Glass into single Glass column (Final PDFs)
            elif field_name == 'glass':
                # Get glass values from both final and initial lines (prefer final if exists)
                privacy_glass_final = final_line.get('privacy_glass', '')
                tempered_glass_final = final_line.get('tempered_glass', '')
                privacy_glass_initial = initial_line.get('privacy_glass', '')
                tempered_glass_initial = initial_line.get('tempered_glass', '')
                
                # Use final values if they exist, otherwise use initial values
                privacy_glass_value = privacy_glass_final if privacy_glass_final not in [None, '', 'None', 0, '0', False] else privacy_glass_initial
                tempered_glass_value = tempered_glass_final if tempered_glass_final not in [None, '', 'None', 0, '0', False] else tempered_glass_initial
                
                # Format empty/None values - handle boolean values (Yes/No, 1/0, True/False)
                if privacy_glass_value in [1, '1', True, 'Yes', 'yes']:
                    privacy_glass = 'Yes'
                elif privacy_glass_value in [0, '0', False, 'No', 'no', None, '']:
                    privacy_glass = 'None'
                else:
                    privacy_glass = str(privacy_glass_value) if privacy_glass_value and privacy_glass_value not in [None, '', 'None'] else 'None'
                
                if tempered_glass_value in [1, '1', True, 'Yes', 'yes']:
                    tempered_glass = 'Yes'
                elif tempered_glass_value in [0, '0', False, 'No', 'no', None, '']:
                    tempered_glass = 'None'
                else:
                    tempered_glass = str(tempered_glass_value) if tempered_glass_value and tempered_glass_value not in [None, '', 'None'] else 'None'
                
                # Combine with line breaks for PDF cell
                final_value = f"Priv: {privacy_glass}<br/>TMP: {tempered_glass}"
            
            # Map final field names to initial field names
            # Handle inconsistent naming: final_width -> width_initial, leg_height_final -> leg_height_initial
            if field_name == 'final_width':
                initial_field_name = 'width_initial'
            elif field_name == 'final_height':
                initial_field_name = 'height_initial'
            elif field_name == 'leg_height_final':
                initial_field_name = 'leg_height_initial'
            elif field_name == 'final_notes':
                initial_field_name = 'notes'
            else:
                # For other fields, they should be the same in both initial and final
                initial_field_name = field_name
            
            initial_value = initial_line.get(initial_field_name, '')
            
            # Format the value
            formatted_value = self._format_cell_value(final_value, field.get('format', 'text'))
            
            # Check if value changed (for red highlighting)
            is_different = False
            if field.get('format') == 'decimal':
                # For numeric fields, require both values and check if difference > 0.5
                if initial_value and final_value:
                    try:
                        diff = abs(float(final_value) - float(initial_value))
                        is_different = diff > 0.5
                    except (ValueError, TypeError):
                        is_different = str(final_value) != str(initial_value)
            elif field_name == 'final_notes':
                # For notes, highlight if either side has content and they differ
                initial_str = str(initial_value).strip() if initial_value else ''
                final_str = str(final_value).strip() if final_value else ''
                if initial_str or final_str:
                    is_different = initial_str != final_str
            else:
                # For other text fields, require both values and check exact match
                if initial_value and final_value:
                    is_different = str(final_value) != str(initial_value)
            
            # Apply red highlighting if different
            if is_different:
                formatted_value = f'<font color="red">{formatted_value}</font>'
            
            row.append(formatted_value)
        
        return row

    def _create_final_measure_tables(self, data: Dict, final_to_initial: Dict) -> List:
        """Create Final Measure Sheet tables with dedicated logic"""
        elements = []
        lines = data.get('lines', [])
        
        # Prepare data for both tables
        core_data_rows = []
        install_data_rows = []
        
        for line in lines:
            if line.get('measure_type') == 'Final' and line.get('final_width') and line.get('final_height'):
                # Get initial values for comparison
                line_num = line.get('line_item_number')
                initial_line = final_to_initial.get(line_num, {})
                initial_width = initial_line.get('width_initial')
                initial_height = initial_line.get('height_initial')
                initial_leg_height = initial_line.get('leg_height_initial')
                initial_lift_scaffold = initial_line.get('lift_scaffold')
                initial_stucco = initial_line.get('stucco')
                initial_fin_flange = initial_line.get('fin_flange')
                
                # Check for significant differences (> 0.5 inches)
                final_width = line.get('final_width', 0)
                final_height = line.get('final_height', 0)
                final_leg_height = line.get('leg_height_final', 0)
                
                width_diff = abs(float(final_width) - float(initial_width)) if initial_width else 0
                height_diff = abs(float(final_height) - float(initial_height)) if initial_height else 0
                leg_height_diff = abs(float(final_leg_height) - float(initial_leg_height)) if initial_leg_height else 0
                
                # Create cell content with potential red highlighting
                width_cell = f"{final_width:.2f}"
                height_cell = f"{final_height:.2f}"
                leg_height_cell = f"{final_leg_height:.2f}" if final_leg_height else "0.00"
                
                # Check installation conditions for differences
                final_lift_scaffold = line.get('lift_scaffold', '')
                final_stucco = line.get('stucco', '')
                final_fin_flange = line.get('fin_flange', '')
                
                # Format lift/scaffold
                if final_lift_scaffold == '1':
                    lift_scaffold = 'Yes'
                elif final_lift_scaffold == '0':
                    lift_scaffold = 'No'
                else:
                    lift_scaffold = 'N/A'
                
                # Format stucco and fin_flange
                stucco = final_stucco or 'N/A'
                fin_flange = final_fin_flange or 'N/A'
                
                # Core Measurements table row
                core_row = [
                    str(line.get('line_item_number', 'N/A')),
                    line.get('room', 'N/A'),
                    line.get('unit_type', 'N/A'),
                    f"<font color='red'>{width_cell}</font>" if width_diff > 0.5 else width_cell,
                    f"<font color='red'>{height_cell}</font>" if height_diff > 0.5 else height_cell,
                    f"<font color='red'>{leg_height_cell}</font>" if leg_height_diff > 0.5 else leg_height_cell,
                    str(line.get('quantity', 0))
                ]
                core_data_rows.append(core_row)
                
                # Installation & Notes table row
                install_row = [
                    str(line.get('line_item_number', 'N/A')),
                    f"<font color='red'>{lift_scaffold}</font>" if (initial_lift_scaffold and final_lift_scaffold != initial_lift_scaffold) else lift_scaffold,
                    f"<font color='red'>{stucco}</font>" if (initial_stucco and final_stucco != initial_stucco) else stucco,
                    f"<font color='red'>{fin_flange}</font>" if (initial_fin_flange and final_fin_flange != initial_fin_flange) else fin_flange,
                    line.get('final_notes', '')
                ]
                install_data_rows.append(install_row)
        
        # Core Measurements table
        core_headers = ['Line #', 'Room', 'Type', 'Width', 'Height', 'Leg Height', 'Qty']
        elements.extend(self._create_final_table_with_dynamic_layout(
            headers=core_headers,
            data_rows=core_data_rows,
            table_title="Line Items - Core Measurements",
            max_columns=7,  # All 7 columns in one table
            left_align_columns=[]  # All columns center-aligned
        ))

        # Add spacing between tables
        elements.append(Spacer(1, 20))

        # Installation & Notes table
        install_headers = ['Line #', 'Lift/Scaffold', 'Stucco', 'Fin/Flange', 'Notes']
        elements.extend(self._create_final_table_with_dynamic_layout(
            headers=install_headers,
            data_rows=install_data_rows,
            table_title="Line Items - Installation & Notes",
            max_columns=5,  # All 5 columns in one table
            left_align_columns=[4]  # Notes column (index 4) left-aligned
        ))
        
        return elements



    def _create_initial_summary_section(self, data: Dict) -> List:
        """Create completion section with summary data and approval signature"""
        elements = []
        
        # Summary heading
        summary_heading = Paragraph("Summary", self.styles['CustomHeadingLeft'])
        
        # Summary data table
        # Try both 'line_items' (used by initial PDF) and 'lines' (used by other contexts)
        lines = data.get('line_items', data.get('lines', []))
        # Initial PDFs already filter for Initial type, so we count all lines
        # But check if measure_type exists and filter if needed
        if lines and len(lines) > 0 and isinstance(lines[0], dict) and 'measure_type' in lines[0]:
            initial_lines = [line for line in lines if line.get('measure_type') == 'Initial']
        else:
            initial_lines = lines  # Already filtered or empty
        
        # Total Line Items should sum all quantities, not count lines
        # Convert quantity to int, defaulting to 1 if None or 0
        initial_count = sum(int(line.get('quantity') or 1) for line in initial_lines)
        print(f"🔍 DEBUG Summary Total Line Items: initial_lines_count={len(initial_lines)}, initial_count={initial_count}")
        print(f"🔍 DEBUG Summary Quantities: {[line.get('quantity') for line in initial_lines]}")
        
        # Get the actual status value we'll display (use measure_status for Initial PDF)
        status_to_display = data.get('measure_status', 'Draft')

        summary_info = [
            ["Total Line Items:", str(initial_count)],
            ["Status:", status_to_display],
            ["Generated:", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        summary_table = Table(summary_info, colWidths=[2.5*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E2E8F0')),  # Light gray background for labels
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2D3748')),  # Dark gray text
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),  # Bold labels
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),  # Regular values
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('LINEABOVE', (0, 0), (-1, 0), 1, colors.HexColor('#CBD5E0')),  # Top border
            ('LINEBELOW', (0, -1), (-1, -1), 1, colors.HexColor('#CBD5E0')),  # Bottom border
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#E2E8F0')),  # Row separators
        ]))
        summary_table.hAlign = 'LEFT'
        
        # Approval heading and paragraph
        approval_heading = Paragraph("Approval Section", self.styles['CustomHeadingLeft'])
        approval_text = """
        _________________________________<br/>
        Estimator Signature<br/><br/>
        _________________________________<br/>
        Date
        """
        approval_paragraph = Paragraph(approval_text, self.styles['Normal'])
        
        # Keep entire section together on one page
        section_content = [
            summary_heading,
            Spacer(1, 10),
            summary_table,
            Spacer(1, 30),
            approval_heading,
            Spacer(1, 10),
            approval_paragraph
        ]
        elements.append(KeepTogether(section_content))
        
        return elements

def test_pdf_generation():
    """Test PDF generation"""
    pdf_generator = MeasureSheetPDF()
    
    # Sample data
    sample_data = {
        'measure_sheet_id': '1008',
        'customer_name': 'Jonathan Hoffman',
        'address': '123 Main St, Anytown, ST 12345',
        'lines': [
            {
                'room': 'Living Room',
                'window_type': 'Double Hung',
                'final_width': 56.12,
                'final_height': 76.25,
                'final_quantity': 2,
                'final_notes': 'Standard installation'
            },
            {
                'room': 'Kitchen',
                'window_type': 'Casement',
                'final_width': 36.32,
                'final_height': 41.66,
                'final_quantity': 4,
                'final_notes': 'Above sink'
            }
        ]
    }
    
    # Generate PDF
    output_path = "measure_sheet_1008.pdf"
    success = pdf_generator.generate_measure_sheet_pdf(sample_data, output_path)
    
    if success:
        print(f"✅ PDF generated successfully: {output_path}")
    else:
        print("❌ Failed to generate PDF")

if __name__ == "__main__":
    test_pdf_generation() 