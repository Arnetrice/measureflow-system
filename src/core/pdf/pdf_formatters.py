#!/usr/bin/env python3
"""
PDF Formatters for Initial and Final Measure Sheets

This module contains separate formatting configurations for initial and final PDFs,
allowing for independent styling and layout customization.
"""

from reportlab.lib import colors
from reportlab.lib.units import inch
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class TableStyleConfig:
    """Configuration for table styling"""
    header_bg_color: colors.Color
    header_text_color: colors.Color
    cell_bg_color: colors.Color
    cell_text_color: colors.Color
    alternating_row_color: colors.Color
    header_font_size: int
    cell_font_size: int
    header_padding: int
    grid_color: colors.Color
    grid_width: int


@dataclass
class PageLayoutConfig:
    """Configuration for page layout"""
    top_margin: float
    left_margin: float
    right_margin: float
    bottom_margin: float
    available_width: float
    max_columns: int
    min_column_width: float


class PDFFormatter:
    """Base formatter class with common functionality"""

    def __init__(self):
        self.table_style_config = self._get_table_style_config()
        self.page_layout_config = self._get_page_layout_config()

    def _get_table_style_config(self) -> TableStyleConfig:
        """Override in subclasses to provide specific styling"""
        raise NotImplementedError

    def _get_page_layout_config(self) -> PageLayoutConfig:
        """Override in subclasses to provide specific layout"""
        raise NotImplementedError

    def get_table_style(self) -> List[Tuple]:
        """Generate ReportLab TableStyle commands from config"""
        config = self.table_style_config

        return [
            ('BACKGROUND', (0, 0), (-1, 0), config.header_bg_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), config.header_text_color),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), config.header_font_size),
            ('BOTTOMPADDING', (0, 0), (-1, 0), config.header_padding),
            ('TOPPADDING', (0, 0), (-1, 0), config.header_padding),
            ('BACKGROUND', (0, 1), (-1, -1), config.cell_bg_color),
            ('TEXTCOLOR', (0, 1), (-1, -1), config.cell_text_color),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), config.cell_font_size),
            ('GRID', (0, 0), (-1, -1), config.grid_width, config.grid_color),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('WORDWRAP', (0, 0), (-1, -1), True),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [config.cell_bg_color, config.alternating_row_color])
        ]

    def get_page_margins(self) -> dict:
        """Get page margins as a dictionary"""
        config = self.page_layout_config
        return {
            'topMargin': config.top_margin,
            'leftMargin': config.left_margin,
            'rightMargin': config.right_margin,
            'bottomMargin': config.bottom_margin
        }

    def get_available_width(self) -> float:
        """Get available width for tables"""
        return self.page_layout_config.available_width

    def get_max_columns(self) -> int:
        """Get maximum columns per table"""
        return self.page_layout_config.max_columns

    def get_min_column_width(self) -> float:
        """Get minimum column width"""
        return self.page_layout_config.min_column_width


class InitialPDFFormatter(PDFFormatter):
    """Formatter for Initial Measure Sheet PDFs"""

    def _get_table_style_config(self) -> TableStyleConfig:
        """Initial PDF table styling - using modern slate gray theme"""
        return TableStyleConfig(
            header_bg_color=colors.HexColor('#4A5568'),  # Modern slate gray
            header_text_color=colors.white,
            cell_bg_color=colors.white,
            cell_text_color=colors.HexColor('#2D3748'),  # Dark gray
            alternating_row_color=colors.HexColor('#F7FAFC'),  # Light gray
            header_font_size=7,  # Testing 7 point font size
            cell_font_size=8,    # Reverted back to 8
            header_padding=10,   # Kept reduced from 12 to 10
            grid_color=colors.black,
            grid_width=1
        )

    def _get_page_layout_config(self) -> PageLayoutConfig:
        """Initial PDF page layout - wider for all product tables"""
        return PageLayoutConfig(
            top_margin=0.5*inch,
            left_margin=0.15*inch,  # Reduced margins
            right_margin=0.15*inch,  # Reduced margins
            bottom_margin=0.4*inch,
            available_width=9.2*inch,  # Increased to accommodate all columns
            max_columns=25,  # Increased to accommodate Swing Door table (23 columns)
            min_column_width=0.25*inch  # Reduced minimum for better fit
        )


class FinalPDFFormatter(PDFFormatter):
    """Formatter for Final Measure Sheet PDFs"""

    def _get_table_style_config(self) -> TableStyleConfig:
        """Final PDF table styling - using modern slate gray theme (same as initial)"""
        return TableStyleConfig(
            header_bg_color=colors.HexColor('#4A5568'),  # Modern slate gray
            header_text_color=colors.white,
            cell_bg_color=colors.white,
            cell_text_color=colors.HexColor('#2D3748'),  # Dark gray
            alternating_row_color=colors.HexColor('#F7FAFC'),  # Light gray
            header_font_size=9,
            cell_font_size=8,
            header_padding=12,
            grid_color=colors.black,
            grid_width=1
        )

    def _get_page_layout_config(self) -> PageLayoutConfig:
        """Final PDF page layout - more space for readability"""
        return PageLayoutConfig(
            top_margin=0.4*inch,
            left_margin=0.25*inch,
            right_margin=0.25*inch,
            bottom_margin=0.4*inch,
            available_width=9.0*inch,  # Wider for final measurements
            max_columns=7,  # Fewer columns for cleaner final view
            min_column_width=0.4*inch  # Larger minimum for better readability
        )
