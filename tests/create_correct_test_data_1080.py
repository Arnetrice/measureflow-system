"""
Create test data for measure sheet 1080 with CORRECT current field values
that match the frontend dropdown options
"""
from src.core.database.db import db_manager
from sqlalchemy import text
import random

# Clear existing data
with db_manager.get_session() as session:
    # Delete all line items
    session.execute(text("DELETE FROM measure_lines WHERE measure_sheet_id = 1080"))
    session.commit()
    print("Cleared existing line items for measure sheet 1080")

# CURRENT VALID VALUES from frontend dropdowns
window_unit_types = [
    # Standard Windows
    'SH', 'DH', 'CA', 'AW', 'PW',
    # Horizontal Roller
    'HR-XO', 'HR-OX', 'HR-XOX',
    # Specialty Windows
    'CA2', 'AW2', 'FCA', 'Shape', 'SH-Radius'
]

sgd_unit_types = [
    # 2-Panel
    'XO', 'OX',
    # 3-Panel
    'XOX', 'OXX', 'XXO',
    # 4-Panel
    'OXXO', 'XXOO', 'OOXX', 'XOOX', 'OXOX',
    # Pocket (if material_type supports it)
    '2-Panel-P', '3-Panel-P', '4-Panel-P'
]

swing_door_unit_types = [
    'Single', 'Snl L-Sidelite', 'Snl w/Transom', 'Snl R-Sidelite',
    'Snl 2-Sidelites', 'Snl 2-Sidelites w/Transom',
    'Double', 'Dbl L-Sidelite', 'Dbl R-Sidelite', 'Dbl 2-Sidelites'
]

specialty_door_unit_types = ['Bi-Fold', 'Pivot']

# Common valid dropdown values
material_types = ['Vinyl', 'Aluminum', 'Fiberglass', 'Wood']
frame_colors = ['White', 'Tan', 'Bronze', 'Black', 'Almond']
glass_types = ['Clear', 'Low-E', 'Tempered', 'Laminated', 'Obscure']
glass_ratings = ['Standard', 'Energy Star', 'Impact', 'Hurricane']
glass_colors = ['Clear', 'Bronze', 'Gray', 'Green']
privacy_glass_options = ['None', 'Obscure', 'Rain', 'Reed', 'Glue Chip', 'Frosted']
grid_types = ['None', 'Colonial', 'Prairie', 'Farmhouse', 'Custom']
hardware_finishes = ['Satin Nickel', 'Oil Rubbed Bronze', 'Polished Brass', 'Chrome', 'Black']
door_finishes = ['Smooth White', 'Textured Oak', 'Cherry', 'Mahogany', 'Walnut']
swing_handings = ['LHIS', 'RHOS', 'LHOS', 'RHIS']
decorative_glass = ['None', 'Reed', 'Rain', 'Glue Chip', 'Frosted']
fin_flange_options = ['Fin', 'Flange', 'Fin/Flange', 'Box', 'None']
bore_prep_options = ['Standard', 'Custom', 'Pre-hung']
int_trim_options = ['Yes', 'No']
ext_trim_options = ['Yes', 'No']

# Window sizes (WxH)
window_sizes = [
    (24, 36), (30, 36), (36, 36), (36, 48), (48, 48), (60, 48),
    (24, 60), (30, 60), (36, 60), (48, 60), (60, 60), (72, 60)
]

# Door sizes (WxH)
door_sizes = [
    (36, 80), (48, 80), (60, 80), (72, 80), (96, 80),
    (72, 96), (96, 96), (108, 96), (144, 96)
]

rooms = ['Living Room', 'Kitchen', 'Master Bedroom', 'Guest Bedroom', 'Dining Room', 'Office', 'Bathroom', 'Hallway', 'Loft', 'Den']

line_items = []
line_number = 1

print("\nGenerating test line items with CURRENT valid values...\n")

# Add 20 Windows (various types, some mulled)
print("Creating 20 Windows...")
for i in range(20):
    unit_type = random.choice(window_unit_types)
    size = random.choice(window_sizes)
    is_mulled = 1 if (i % 5 == 0 and random.randint(1, 4) > 1) else 0  # Some mulled units
    has_grids = random.choice([True, False])
    grid_type = random.choice([g for g in grid_types if g != 'None']) if has_grids else 'None'

    item = {
        'line_number': line_number,
        'product_type': 'Windows',
        'unit_type': unit_type,
        'material_type': random.choice(material_types),
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 4),
        'floor': random.randint(1, 3),
        'room': random.choice(rooms),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'glass_rating': random.choice(glass_ratings),
        'glass_color': random.choice(glass_colors),
        'privacy_glass': random.choice(privacy_glass_options),
        'grid_type': grid_type,
        'grid_vertical_qty': random.randint(1, 3) if has_grids else 0,
        'grid_horizontal_qty': random.randint(1, 3) if has_grids else 0,
        'fin_flange': random.choice(fin_flange_options),
        'mulled': is_mulled,
        'notes': f'Mulled unit {line_number}' if is_mulled else '',
        'leg_height_initial': 12.0 if unit_type in ['Shape', 'SH-Radius'] else None
    }
    line_items.append(item)
    line_number += 1

# Add 20 Sliding Glass Doors (with cutdown variations)
print("Creating 20 Sliding Glass Doors...")
for i in range(20):
    unit_type = random.choice(sgd_unit_types)
    size = random.choice(door_sizes)
    needs_cutdown = 1 if i % 3 == 0 else 0  # Some with cutdown
    has_grids = random.choice([True, False])
    grid_type = random.choice([g for g in grid_types if g != 'None']) if has_grids else 'None'

    item = {
        'line_number': line_number,
        'product_type': 'Sliding Glass Door',
        'unit_type': unit_type,
        'material_type': random.choice(material_types),
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 2),
        'floor': random.randint(1, 2),
        'room': random.choice(rooms),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'glass_rating': random.choice(glass_ratings),
        'glass_color': random.choice(glass_colors),
        'privacy_glass': random.choice(privacy_glass_options),
        'grid_type': grid_type,
        'grid_vertical_qty': random.randint(1, 3) if has_grids else 0,
        'grid_horizontal_qty': random.randint(1, 3) if has_grids else 0,
        'hardware_finish': random.choice(hardware_finishes),
        'track_depth': random.choice([3.5, 4.5, 5.5]),
        'fin_flange': random.choice(fin_flange_options),
        'cutdown_required': needs_cutdown,
        'cutdown_height': random.choice([0.25, 0.5, 0.75, 1.0, 1.25, 1.5]) if needs_cutdown else None,
        'notes': f'Cutdown required - line {line_number}' if needs_cutdown else ''
    }
    line_items.append(item)
    line_number += 1

# Add 10 Swing Doors (with various handing and decorative glass)
print("Creating 10 Swing Doors...")
for i in range(10):
    unit_type = random.choice(swing_door_unit_types)
    size = random.choice([(36, 80), (48, 80), (60, 80), (72, 80)])
    has_grids = random.choice([True, False])
    grid_type = random.choice([g for g in grid_types if g != 'None']) if has_grids else 'None'

    item = {
        'line_number': line_number,
        'product_type': 'Swing Door',
        'unit_type': unit_type,
        'material_type': random.choice(['Fiberglass', 'Wood', 'Steel']),
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 2),
        'floor': random.randint(1, 2),
        'room': random.choice(rooms),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'glass_rating': random.choice(glass_ratings),
        'glass_color': random.choice(glass_colors),
        'privacy_glass': random.choice(privacy_glass_options),
        'grid_type': grid_type,
        'grid_vertical_qty': random.randint(1, 3) if has_grids else 0,
        'grid_horizontal_qty': random.randint(1, 3) if has_grids else 0,
        'door_finish': random.choice(door_finishes),
        'hardware_finish': random.choice(hardware_finishes),
        'swing_handing': random.choice(swing_handings),
        'decorative_glass': random.choice(decorative_glass),
        'bore_prep': random.choice(bore_prep_options),
        'frame_depth': random.choice([4.5, 5.5, 6.5]),
        'int_trim': random.choice(int_trim_options),
        'notes': f'Swing door - line {line_number}'
    }
    line_items.append(item)
    line_number += 1

# Add 10 Specialty Doors
print("Creating 10 Specialty Doors...")
for i in range(10):
    unit_type = random.choice(specialty_door_unit_types)
    size = random.choice(door_sizes)
    has_grids = random.choice([True, False])
    grid_type = random.choice([g for g in grid_types if g != 'None']) if has_grids else 'None'

    item = {
        'line_number': line_number,
        'product_type': 'Specialty Door',
        'unit_type': unit_type,
        'material_type': random.choice(material_types),
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 2),
        'floor': random.randint(1, 2),
        'room': random.choice(rooms),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'glass_rating': random.choice(glass_ratings),
        'glass_color': random.choice(glass_colors),
        'privacy_glass': random.choice(privacy_glass_options),
        'grid_type': grid_type,
        'grid_vertical_qty': random.randint(1, 3) if has_grids else 0,
        'grid_horizontal_qty': random.randint(1, 3) if has_grids else 0,
        'hardware_finish': random.choice(hardware_finishes),
        'frame_depth': random.choice([4.5, 5.5, 6.5]),
        'int_trim': random.choice(int_trim_options),
        'notes': f'Specialty door - line {line_number}'
    }
    line_items.append(item)
    line_number += 1

# Insert all line items
print(f"\nInserting {len(line_items)} line items to database...")

with db_manager.get_session() as session:
    for item in line_items:
        sql = text("""
            INSERT INTO measure_lines (
                measure_sheet_id, line_item_number, measure_type, product_type, unit_type, material_type,
                width_initial, height_initial, quantity, floor, room, frame_color,
                glass_make_up, glass_rating, glass_color, privacy_glass,
                grid_type, grid_vertical_qty, grid_horizontal_qty,
                hardware_finish, door_finish, swing_handing, decorative_glass, bore_prep,
                frame_depth, track_depth, fin_flange, int_trim,
                cutdown_required, cutdown_height, mulled, notes, leg_height_initial
            ) VALUES (
                1080, :line_number, 'Initial', :product_type, :unit_type, :material_type,
                :width, :height, :quantity, :floor, :room, :frame_color,
                :glass_make_up, :glass_rating, :glass_color, :privacy_glass,
                :grid_type, :grid_vertical_qty, :grid_horizontal_qty,
                :hardware_finish, :door_finish, :swing_handing, :decorative_glass, :bore_prep,
                :frame_depth, :track_depth, :fin_flange, :int_trim,
                :cutdown_required, :cutdown_height, :mulled, :notes, :leg_height_initial
            )
        """)

        session.execute(sql, {
            'line_number': item['line_number'],
            'product_type': item['product_type'],
            'unit_type': item.get('unit_type'),
            'material_type': item.get('material_type'),
            'width': item['width'],
            'height': item['height'],
            'quantity': item['quantity'],
            'floor': item['floor'],
            'room': item.get('room'),
            'frame_color': item.get('frame_color'),
            'glass_make_up': item.get('glass_make_up'),
            'glass_rating': item.get('glass_rating'),
            'glass_color': item.get('glass_color'),
            'privacy_glass': item.get('privacy_glass'),
            'grid_type': item.get('grid_type'),
            'grid_vertical_qty': item.get('grid_vertical_qty'),
            'grid_horizontal_qty': item.get('grid_horizontal_qty'),
            'hardware_finish': item.get('hardware_finish'),
            'door_finish': item.get('door_finish'),
            'swing_handing': item.get('swing_handing'),
            'decorative_glass': item.get('decorative_glass'),
            'bore_prep': item.get('bore_prep'),
            'frame_depth': item.get('frame_depth'),
            'track_depth': item.get('track_depth'),
            'fin_flange': item.get('fin_flange'),
            'int_trim': item.get('int_trim'),
            'cutdown_required': item.get('cutdown_required'),
            'cutdown_height': item.get('cutdown_height'),
            'mulled': item.get('mulled', 0),
            'notes': item.get('notes', ''),
            'leg_height_initial': item.get('leg_height_initial')
        })

    session.commit()

print(f"\n{'='*60}")
print(f"SUCCESS! Created {len(line_items)} line items for measure sheet 1080")
print(f"{'='*60}")
print(f"\nBreakdown:")
print(f"  - 20 Windows (various types, some mulled, some with grids)")
print(f"  - 20 Sliding Glass Doors (some with cutdown, some with grids)")
print(f"  - 10 Swing Doors (with handing, decorative glass, some with grids)")
print(f"  - 10 Specialty Doors (with various configurations, some with grids)")
print(f"\nAll values use CURRENT valid dropdown options from the frontend!")
print(f"Ready for testing validation and submission.")
