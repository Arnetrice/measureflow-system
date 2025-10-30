"""Add 60 diverse line items to measure sheet 1080 for stress testing"""
from src.core.database.db import db_manager
from sqlalchemy import text
import random

# First, clear existing data
with db_manager.get_session() as session:
    # Delete existing line items
    session.execute(text("""
        DELETE FROM measure_lines WHERE measure_sheet_id = 1080
    """))
    session.commit()
    print("Cleared existing line items")

# Product configurations
windows_configs = [
    {'product_type': 'Windows', 'unit_type': 'Single Hung', 'material_type': 'Vinyl'},
    {'product_type': 'Windows', 'unit_type': 'Double Hung', 'material_type': 'Vinyl'},
    {'product_type': 'Windows', 'unit_type': 'Casement', 'material_type': 'Vinyl'},
    {'product_type': 'Windows', 'unit_type': 'Awning', 'material_type': 'Vinyl'},
    {'product_type': 'Windows', 'unit_type': 'Slider', 'material_type': 'Vinyl'},
    {'product_type': 'Windows', 'unit_type': 'Picture', 'material_type': 'Vinyl'},
]

sliding_glass_configs = [
    {'product_type': 'Sliding Glass Door', 'unit_type': '2 Panel', 'material_type': 'Vinyl'},
    {'product_type': 'Sliding Glass Door', 'unit_type': '3 Panel', 'material_type': 'Vinyl'},
    {'product_type': 'Sliding Glass Door', 'unit_type': '4 Panel', 'material_type': 'Vinyl'},
]

swing_door_configs = [
    {'product_type': 'Swing Door', 'unit_type': 'Inswing', 'material_type': 'Fiberglass'},
    {'product_type': 'Swing Door', 'unit_type': 'Outswing', 'material_type': 'Fiberglass'},
    {'product_type': 'Swing Door', 'unit_type': 'French Door', 'material_type': 'Fiberglass'},
]

specialty_door_configs = [
    {'product_type': 'Specialty Door', 'unit_type': 'Bifold', 'material_type': 'Vinyl'},
    {'product_type': 'Specialty Door', 'unit_type': 'Multi-Slide', 'material_type': 'Vinyl'},
]

# Common options
frame_colors = ['White', 'Tan', 'Bronze', 'Black', 'Almond']
glass_types = ['Clear', 'Low-E', 'Tempered', 'Laminated', 'Obscure']
glass_ratings = ['Standard', 'Energy Star', 'Impact', 'Hurricane']
grid_types = ['None', 'Colonial', 'Prairie', 'Farmhouse', 'Custom']
hardware_finishes = ['Satin Nickel', 'Oil Rubbed Bronze', 'Polished Brass', 'Chrome', 'Black']
door_finishes = ['Smooth White', 'Textured Oak', 'Cherry', 'Mahogany', 'Walnut']
swing_handings = ['Left Hand Inswing', 'Right Hand Inswing', 'Left Hand Outswing', 'Right Hand Outswing']
decorative_glass = ['None', 'Reed', 'Rain', 'Glue Chip', 'Frosted']
# Cutdown heights as numeric values (since DB column is DECIMAL)
cutdown_heights = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0]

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

line_items = []
line_number = 1

# Add 20 Windows (various types, some mulled)
for i in range(20):
    config = random.choice(windows_configs)
    size = random.choice(window_sizes)
    is_mulled = random.choice([0, 1]) if i % 5 == 0 else 0  # 20% chance of mulled

    item = {
        'line_number': line_number,
        'product_type': config['product_type'],
        'unit_type': config['unit_type'],
        'material_type': config['material_type'],
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 4),
        'floor': random.randint(1, 3),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'glass_rating': random.choice(glass_ratings),
        'grid_type': random.choice(grid_types),
        'grid_vertical_qty': random.randint(0, 3) if random.random() > 0.5 else 0,
        'grid_horizontal_qty': random.randint(0, 3) if random.random() > 0.5 else 0,
        'mulled': is_mulled,
        'notes': f'Mulled unit - {i+1}' if is_mulled else ''
    }
    line_items.append(item)
    line_number += 1

# Add 20 Sliding Glass Doors (with cutdown variations)
for i in range(20):
    config = random.choice(sliding_glass_configs)
    size = random.choice(door_sizes)
    needs_cutdown = random.choice([0, 1]) if i % 3 == 0 else 0  # 33% chance of cutdown

    item = {
        'line_number': line_number,
        'product_type': config['product_type'],
        'unit_type': config['unit_type'],
        'material_type': config['material_type'],
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 2),
        'floor': random.randint(1, 2),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'glass_rating': random.choice(glass_ratings),
        'hardware_finish': random.choice(hardware_finishes),
        'track_depth': random.choice([3.5, 4.5, 5.5]),
        'cutdown_required': needs_cutdown,
        'cutdown_height': random.choice(cutdown_heights) if needs_cutdown else None,
        'notes': f'Cutdown required' if needs_cutdown else ''
    }
    line_items.append(item)
    line_number += 1

# Add 10 Swing Doors (with various handing and decorative glass)
for i in range(10):
    config = random.choice(swing_door_configs)
    size = random.choice([(36, 80), (48, 80), (60, 80), (72, 80)])

    item = {
        'line_number': line_number,
        'product_type': config['product_type'],
        'unit_type': config['unit_type'],
        'material_type': config['material_type'],
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 2),
        'floor': random.randint(1, 2),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'door_finish': random.choice(door_finishes),
        'hardware_finish': random.choice(hardware_finishes),
        'swing_handing': random.choice(swing_handings),
        'decorative_glass': random.choice(decorative_glass),
        'bore_prep': random.choice(['Standard', 'Custom', 'Pre-hung']),
        'frame_depth': random.choice([4.5, 5.5, 6.5]),
        'notes': f'Swing door {i+1}'
    }
    line_items.append(item)
    line_number += 1

# Add 10 Specialty Doors
for i in range(10):
    config = random.choice(specialty_door_configs)
    size = random.choice(door_sizes)

    item = {
        'line_number': line_number,
        'product_type': config['product_type'],
        'unit_type': config['unit_type'],
        'material_type': config['material_type'],
        'width': size[0],
        'height': size[1],
        'quantity': random.randint(1, 2),
        'floor': random.randint(1, 2),
        'frame_color': random.choice(frame_colors),
        'glass_make_up': random.choice(glass_types),
        'hardware_finish': random.choice(hardware_finishes),
        'frame_depth': random.choice([4.5, 5.5, 6.5]),
        'notes': f'Specialty door {i+1}'
    }
    line_items.append(item)
    line_number += 1

# Insert all line items
print(f"\nInserting {len(line_items)} line items...")

with db_manager.get_session() as session:
    for item in line_items:
        sql = text("""
            INSERT INTO measure_lines (
                measure_sheet_id, line_item_number, product_type, unit_type, material_type,
                width_initial, height_initial, quantity, floor, frame_color,
                glass_make_up, glass_rating, grid_type, grid_vertical_qty, grid_horizontal_qty,
                hardware_finish, door_finish, swing_handing, decorative_glass, bore_prep,
                frame_depth, track_depth, cutdown_required, cutdown_height, mulled, notes
            ) VALUES (
                1080, :line_number, :product_type, :unit_type, :material_type,
                :width, :height, :quantity, :floor, :frame_color,
                :glass_make_up, :glass_rating, :grid_type, :grid_vertical_qty, :grid_horizontal_qty,
                :hardware_finish, :door_finish, :swing_handing, :decorative_glass, :bore_prep,
                :frame_depth, :track_depth, :cutdown_required, :cutdown_height, :mulled, :notes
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
            'frame_color': item.get('frame_color'),
            'glass_make_up': item.get('glass_make_up'),
            'glass_rating': item.get('glass_rating'),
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
            'cutdown_required': item.get('cutdown_required'),
            'cutdown_height': item.get('cutdown_height'),
            'mulled': item.get('mulled', 0),
            'notes': item.get('notes', '')
        })

    session.commit()

print(f"\nSuccessfully inserted {len(line_items)} line items to measure sheet 1080")
print(f"\nBreakdown:")
print(f"  - 20 Windows (various types, some mulled)")
print(f"  - 20 Sliding Glass Doors (some with cutdown)")
print(f"  - 10 Swing Doors (with handing and decorative glass)")
print(f"  - 10 Specialty Doors")
print(f"\nTotal: {len(line_items)} line items")
