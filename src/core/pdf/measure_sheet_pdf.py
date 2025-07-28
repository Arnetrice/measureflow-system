#!/usr/bin/env python3
"""
PDF Generation Service for Measure Sheets
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import os
import glob
from datetime import datetime
from typing import Dict, List

class MeasureSheetPDF:
    """Generate professional PDF measure sheets"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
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
            pattern = f"{temp_dir}/{measure_sheet_id}_{pdf_type}_*.pdf"
            old_pdfs = glob.glob(pattern)
            
            # Delete old PDFs
            for pdf_file in old_pdfs:
                try:
                    os.remove(pdf_file)
                    print(f"🗑️ Deleted old PDF: {pdf_file}")
                except Exception as e:
                    print(f"⚠️ Could not delete {pdf_file}: {e}")
                    
        except Exception as e:
            print(f"⚠️ Error during PDF cleanup: {e}")
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#B22222')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.HexColor('#B22222')
        ))
    
    def generate_measure_sheet_pdf(self, measure_sheet_data: Dict, output_path: str) -> bool:
        """
        Generate a professional PDF measure sheet
        
        Args:
            measure_sheet_data: Complete measure sheet data
            output_path: Where to save the PDF file
        """
        try:
            # Clean up old PDFs for this measure sheet
            measure_sheet_id = str(measure_sheet_data.get('measure_sheet_id', ''))
            if measure_sheet_id:
                self._cleanup_old_pdfs(measure_sheet_id, "final")
            
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            
            # Add header
            story.append(Paragraph("STH Windows & Doors", self.styles['CustomTitle']))
            story.append(Paragraph("Final Measure Sheet", self.styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Add customer information
            story.extend(self._create_customer_section(measure_sheet_data))
            story.append(Spacer(1, 20))
            
            # Add measurements table
            story.extend(self._create_measurements_table(measure_sheet_data))
            story.append(Spacer(1, 20))
            
            # Add summary section
            story.extend(self._create_summary_section(measure_sheet_data))
            
            # Build PDF
            doc.build(story)
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {str(e)}")
            return False
    
    def _create_customer_section(self, data: Dict) -> List:
        """Create customer information section"""
        elements = []
        
        elements.append(Paragraph("Customer Information", self.styles['CustomHeading']))
        
        customer_info = [
            ["Customer Name:", data.get('customer_name', 'N/A')],
            ["Measure Sheet ID:", str(data.get('measure_sheet_id', 'N/A'))],
            ["Address:", data.get('address', 'N/A')],
            ["Date:", datetime.now().strftime('%Y-%m-%d')],
            ["Time:", datetime.now().strftime('%H:%M:%S')]
        ]
        
        customer_table = Table(customer_info, colWidths=[2*inch, 4*inch])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#B22222')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ]))
        
        elements.append(customer_table)
        return elements
    
    def _create_measurements_table(self, data: Dict) -> List:
        """Create measurements table"""
        elements = []
        
        elements.append(Paragraph("Final Measurements", self.styles['CustomHeading']))
        
        # Table headers
        headers = ['Line #', 'Room', 'Type', 'Width (")', 'Height (")', 'Quantity', 'Notes']
        
        # Table data
        table_data = [headers]
        lines = data.get('lines', [])
        
        for line in lines:
            if line.get('measure_type') == 'Final' and line.get('final_width') and line.get('final_height'):
                row = [
                    str(line.get('line_item_number', 'N/A')),
                    line.get('room', 'N/A'),
                    line.get('window_type', 'N/A'),
                    f"{line.get('final_width', 0):.2f}",
                    f"{line.get('final_height', 0):.2f}",
                    str(line.get('final_quantity', 0)),
                    line.get('final_notes', '')
                ]
                table_data.append(row)
        
        if len(table_data) == 1:  # Only headers
            table_data.append(['No measurements completed', '', '', '', '', '', ''])
        
        # Create table
        measurements_table = Table(table_data, colWidths=[0.5*inch, 1.2*inch, 1.2*inch, 0.8*inch, 0.8*inch, 0.6*inch, 1.5*inch])
        measurements_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#B22222')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (6, 1), (6, -1), 'LEFT'),  # Notes column left-aligned
        ]))
        
        elements.append(measurements_table)
        return elements
    
    def _create_summary_section(self, data: Dict) -> List:
        """Create summary section"""
        elements = []
        
        elements.append(Paragraph("Summary", self.styles['CustomHeading']))
        
        lines = data.get('lines', [])
        final_lines = [line for line in lines if line.get('measure_type') == 'Final']
        completed_count = sum(1 for line in final_lines if line.get('final_width') and line.get('final_height'))
        total_count = len(final_lines)
        
        summary_info = [
            ["Total Measurements:", str(total_count)],
            ["Completed:", str(completed_count)],
            ["Completion Rate:", f"{(completed_count/total_count*100):.1f}%"],
            ["Generated:", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        summary_table = Table(summary_info, colWidths=[2*inch, 1*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#B22222')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        # Add approval section
        approval_text = """
        <b>Approval Section:</b><br/>
        I certify that the above measurements are accurate and complete.<br/>
        _________________________________<br/>
        Installer Signature & Date
        """
        elements.append(Paragraph(approval_text, self.styles['Normal']))
        
        return elements

    def generate_initial_measure_sheet_pdf(self, measure_sheet_id: str) -> str:
        """
        Generate PDF for initial measure sheet
        
        Args:
            measure_sheet_id: ID of the measure sheet
            
        Returns:
            Path to the generated PDF file
        """
        try:
            # Clean up old PDFs for this measure sheet
            self._cleanup_old_pdfs(measure_sheet_id, "initial")
            
            # Import here to avoid circular imports
            from src.core.database.measure_sheet_db import MeasureSheetDB
            db = MeasureSheetDB()
            
            # Get measure sheet data
            measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
            if not measure_sheet_data:
                raise Exception(f"Measure sheet {measure_sheet_id} not found")
            

            
            # Create output directory if it doesn't exist
            output_dir = "pdfs"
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
        Generate initial measure sheet PDF content
        
        Args:
            measure_sheet_data: Complete measure sheet data
            output_path: Where to save the PDF file
        """
        try:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
            story = []
            
            # Add header
            story.append(Paragraph("STH Windows & Doors", self.styles['CustomTitle']))
            story.append(Paragraph("Initial Measure Sheet", self.styles['CustomTitle']))
            story.append(Spacer(1, 20))
            
            # Add customer information
            story.extend(self._create_initial_customer_section(measure_sheet_data))
            story.append(Spacer(1, 20))
            
            # Add project specifications
            story.extend(self._create_project_specifications_section(measure_sheet_data))
            story.append(Spacer(1, 20))
            
            # Add measurements table
            story.extend(self._create_initial_measurements_table(measure_sheet_data))
            story.append(Spacer(1, 20))
            
            # Add summary section
            story.extend(self._create_initial_summary_section(measure_sheet_data))
            
            # Build PDF
            doc.build(story)
            return True
            
        except Exception as e:
            print(f"Error generating initial measure sheet PDF: {str(e)}")
            return False

    def _create_initial_customer_section(self, data: Dict) -> List:
        """Create customer information section for initial measure sheet"""
        elements = []
        
        elements.append(Paragraph("Customer Information", self.styles['CustomHeading']))
        

        
        customer_info = [
            ["Customer Name:", data.get('customer_name', 'N/A')],
            ["Measure Sheet ID:", str(data.get('measure_sheet_id', 'N/A'))],
            ["Email:", data.get('email', 'N/A')],
            ["Phone:", data.get('phone', 'N/A')],
            ["Address:", data.get('address', 'N/A')],
            ["Created By:", data.get('created_by', 'N/A')],
            ["Date:", datetime.now().strftime('%Y-%m-%d')],
            ["Time:", datetime.now().strftime('%H:%M:%S')]
        ]
        
        customer_table = Table(customer_info, colWidths=[2*inch, 4*inch])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#B22222')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ]))
        
        elements.append(customer_table)
        return elements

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
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#B22222')),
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

    def _create_initial_measurements_table(self, data: Dict) -> List:
        """Create initial measurements table"""
        elements = []
        
        elements.append(Paragraph("Initial Measurements", self.styles['CustomHeading']))
        
        # Table headers
        headers = ['Line #', 'Room', 'Floor', 'Type', 'Width (")', 'Height (")', 'Quantity', 'Notes']
        
        # Table data
        table_data = [headers]
        lines = data.get('lines', [])
        
        for line in lines:
            if line.get('measure_type') == 'Initial':  # Changed back to 'Initial' to match database
                row = [
                    str(line.get('line_item_number', 'N/A')),
                    line.get('room', 'N/A'),
                    str(line.get('floor', 'N/A')),
                    line.get('window_type', 'N/A'),  # Changed from 'type' to 'window_type'
                    f"{line.get('initial_width', 0):.2f}",  # Changed from 'width_initial' to 'initial_width'
                    f"{line.get('initial_height', 0):.2f}",  # Changed from 'height_initial' to 'initial_height'
                    str(line.get('initial_quantity', 0)),  # Changed from 'quantity' to 'initial_quantity'
                    line.get('initial_notes', '')  # Changed from 'notes' to 'initial_notes'
                ]
                table_data.append(row)
        
        if len(table_data) == 1:  # Only headers
            table_data.append(['No initial measurements', '', '', '', '', '', '', ''])
        
        # Create table
        measurements_table = Table(table_data, colWidths=[0.5*inch, 1.2*inch, 0.6*inch, 1.2*inch, 0.8*inch, 0.8*inch, 0.6*inch, 1.5*inch])
        measurements_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#B22222')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (7, 1), (7, -1), 'LEFT'),  # Notes column left-aligned
        ]))
        
        elements.append(measurements_table)
        return elements

    def _create_initial_summary_section(self, data: Dict) -> List:
        """Create summary section for initial measure sheet"""
        elements = []
        
        elements.append(Paragraph("Summary", self.styles['CustomHeading']))
        
        lines = data.get('lines', [])
        initial_count = sum(1 for line in lines if line.get('measure_type') == 'Initial')  # Changed back to 'Initial' to match database
        
        summary_info = [
            ["Total Line Items:", str(initial_count)],
            ["Status:", "Draft"],
            ["Generated:", datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
        ]
        
        summary_table = Table(summary_info, colWidths=[2*inch, 1*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#B22222')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (1, 0), (1, -1), colors.white),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        # Add notes section
        notes_text = f"""
        <b>Notes:</b><br/>
        {data.get('notes', 'No additional notes')}
        """
        elements.append(Paragraph(notes_text, self.styles['Normal']))
        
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