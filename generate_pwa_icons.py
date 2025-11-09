#!/usr/bin/env python3
"""
Generate PWA icons from the existing logo.
This script creates all required icon sizes for the Progressive Web App.
"""

from PIL import Image, ImageDraw
import os
from pathlib import Path

# Define the source logo and output directory
LOGO_PATH = Path(__file__).parent / "static" / "images" / "logo.png"
ICONS_DIR = Path(__file__).parent / "static" / "icons"

# Icon sizes to generate
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# Maskable icon sizes (with safe zone)
MASKABLE_SIZES = [192, 512]

def create_icons_directory():
    """Create the icons directory if it doesn't exist."""
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[OK] Icons directory created at: {ICONS_DIR}")

def generate_standard_icons():
    """Generate standard PWA icons from the logo."""
    print("\nGenerating standard icons...")

    # Open the source logo
    logo = Image.open(LOGO_PATH)

    for size in ICON_SIZES:
        # Create a square canvas with white background
        icon = Image.new('RGB', (size, size), 'white')

        # Resize logo maintaining aspect ratio
        logo_resized = logo.copy()
        logo_resized.thumbnail((int(size * 0.8), int(size * 0.8)), Image.Resampling.LANCZOS)

        # Center the logo on the canvas
        x = (size - logo_resized.width) // 2
        y = (size - logo_resized.height) // 2

        # Paste logo (handling transparency if present)
        if logo_resized.mode == 'RGBA':
            icon.paste(logo_resized, (x, y), logo_resized)
        else:
            icon.paste(logo_resized, (x, y))

        # Save the icon
        output_path = ICONS_DIR / f"icon-{size}x{size}.png"
        icon.save(output_path, "PNG", optimize=True)
        print(f"  [OK] Generated {size}x{size} icon")

def generate_maskable_icons():
    """Generate maskable PWA icons with safe zone padding."""
    print("\nGenerating maskable icons...")

    # Open the source logo
    logo = Image.open(LOGO_PATH)

    for size in MASKABLE_SIZES:
        # Create a square canvas with white background
        icon = Image.new('RGB', (size, size), 'white')

        # For maskable icons, use 60% of the canvas (40% safe zone)
        logo_resized = logo.copy()
        logo_resized.thumbnail((int(size * 0.6), int(size * 0.6)), Image.Resampling.LANCZOS)

        # Center the logo on the canvas
        x = (size - logo_resized.width) // 2
        y = (size - logo_resized.height) // 2

        # Paste logo (handling transparency if present)
        if logo_resized.mode == 'RGBA':
            icon.paste(logo_resized, (x, y), logo_resized)
        else:
            icon.paste(logo_resized, (x, y))

        # Save the maskable icon
        output_path = ICONS_DIR / f"icon-maskable-{size}x{size}.png"
        icon.save(output_path, "PNG", optimize=True)
        print(f"  [OK] Generated {size}x{size} maskable icon")

def generate_favicon():
    """Generate favicon.ico for browser tabs."""
    print("\nGenerating favicon...")

    logo = Image.open(LOGO_PATH)

    # Create 32x32 favicon
    favicon = Image.new('RGB', (32, 32), 'white')
    logo_resized = logo.copy()
    logo_resized.thumbnail((28, 28), Image.Resampling.LANCZOS)

    x = (32 - logo_resized.width) // 2
    y = (32 - logo_resized.height) // 2

    if logo_resized.mode == 'RGBA':
        favicon.paste(logo_resized, (x, y), logo_resized)
    else:
        favicon.paste(logo_resized, (x, y))

    # Save as ICO
    favicon_path = Path(__file__).parent / "static" / "favicon.ico"
    favicon.save(favicon_path, format='ICO', sizes=[(32, 32)])
    print(f"  [OK] Generated favicon.ico")

    # Also save as PNG for modern browsers
    favicon_png_path = Path(__file__).parent / "static" / "icons" / "favicon-32x32.png"
    favicon.save(favicon_png_path, "PNG", optimize=True)
    print(f"  [OK] Generated favicon-32x32.png")

def main():
    """Main function to generate all PWA icons."""
    print("=" * 60)
    print("PWA Icon Generator for STH ERP")
    print("=" * 60)

    # Check if logo exists
    if not LOGO_PATH.exists():
        print(f"[ERROR] Logo not found at {LOGO_PATH}")
        return

    print(f"[OK] Source logo found: {LOGO_PATH}")

    # Create icons directory
    create_icons_directory()

    # Generate all icon types
    generate_standard_icons()
    generate_maskable_icons()
    generate_favicon()

    print("\n" + "=" * 60)
    print("[SUCCESS] All PWA icons generated successfully!")
    print("=" * 60)
    print(f"\nIcons saved to: {ICONS_DIR}")
    print(f"Total icons generated: {len(ICON_SIZES) + len(MASKABLE_SIZES) + 2}")
    print("\nNext steps:")
    print("1. Review the generated icons")
    print("2. Add manifest.json link to your HTML templates")
    print("3. Register the service worker")
    print("4. Test the PWA installation")

if __name__ == "__main__":
    main()
