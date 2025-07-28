"""
Database operations for Measure Sheet feature
Handles customer data, measure sheets, and measure lines
"""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from typing import List, Dict, Optional, Tuple
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MeasureSheetDB:
    """Database operations for Measure Sheet feature"""
    
    def __init__(self):
        self.mysql_user = os.getenv("MYSQLUSER")
        self.mysql_password = os.getenv("MYSQLPASSWORD")
        self.mysql_host = os.getenv("MYSQLHOST")
        self.mysql_port = os.getenv("MYSQLPORT", "3306")
        self.mysql_database = os.getenv("MYSQLDATABASE")
        self.engine = self._create_engine()
        
    def _create_engine(self):
        """Create SQLAlchemy engine for MySQL"""
        # Use MySQL with PyMySQL
        connection_string = f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"
        return create_engine(connection_string)
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            logger.info("Database connection successful!")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {str(e)}")
            return False
    
    def get_measure_sheet_by_id(self, measure_id: str) -> Optional[Dict]:
        """Get measure sheet details by ID"""
        try:
            with self.engine.connect() as connection:
                # Get measure sheet details
                query = text("""
                SELECT 
                    ms.measure_sheet_id,
                    ms.customer_id,
                    ms.created_at,
                    ms.status,
                    CONCAT(c.first_name, ' ', c.last_name) as customer_name,
                    CONCAT(c.address, ', ', c.city, ', ', c.state, ' ', c.zip) as full_address,
                    c.primary_phone,
                    c.email,
                    ms.glass_type,
                    ms.frame_color,
                    ms.glass_color,
                    ms.frame_type,
                    ms.lift_scaffold,
                    ms.pool_screen,
                    ms.roof_access,
                    ms.finance
                FROM MeasureSheets ms
                JOIN Customers c ON ms.customer_id = c.customer_id
                WHERE ms.measure_sheet_id = :measure_id
                """)
                
                result = connection.execute(query, {"measure_id": measure_id}).fetchone()
                
                if not result:
                    return None
                    
                # Convert boolean values back to readable strings
                lift_scaffold = 'Yes' if result[12] == 1 else 'No' if result[12] == 0 else 'To be determined'
                pool_screen = 'Yes' if result[13] == 1 else 'No' if result[13] == 0 else 'To be determined'
                finance = 'Cash' if result[15] == 1 else 'Other' if result[15] == 0 else 'To be determined'
                
                measure_sheet = {
                    'measure_sheet_id': result[0],
                    'customer_id': result[1],
                    'measure_date': result[2],
                    'status': result[3],
                    'customer_name': result[4],
                    'address': result[5],
                    'phone': result[6],
                    'email': result[7],
                    # Project specifications from database
                    'glass_type': result[8] or 'To be determined',
                    'frame_color': result[9] or 'To be determined',
                    'glass_color': result[10] or 'To be determined',
                    'frame_type': result[11] or 'To be determined',
                    'lift_scaffold': lift_scaffold,
                    'pool_screen': pool_screen,
                    'roof_access': result[14] or 'To be determined',
                    'finance': finance
                }
                
                # Get measure lines
                lines_query = text("""
                SELECT 
                    ml.line_id,
                    ml.line_item_number,
                    ml.room,
                    ml.type,
                    ml.width_initial,
                    ml.height_initial,
                    ml.quantity,
                    ml.notes,
                    ml.width_final,
                    ml.height_final,
                    ml.quantity,
                    ml.notes,
                    ml.measure_type,
                    CASE WHEN ml.width_final IS NOT NULL AND ml.height_final IS NOT NULL THEN 1 ELSE 0 END as is_final_complete
                FROM MeasureLines ml
                WHERE ml.measure_sheet_id = :measure_id
                ORDER BY ml.line_item_number, ml.measure_type
                """)
                
                lines = connection.execute(lines_query, {"measure_id": measure_id}).fetchall()
                
                measure_sheet['lines'] = []
                for line in lines:
                    measure_sheet['lines'].append({
                        'line_id': line[0],
                        'line_item_number': line[1],
                        'room': line[2],
                        'window_type': line[3],
                        'initial_width': line[4],
                        'initial_height': line[5],
                        'initial_quantity': line[6],
                        'initial_notes': line[7],
                        'final_width': line[8],
                        'final_height': line[9],
                        'final_quantity': line[10],
                        'final_notes': line[11],
                        'measure_type': line[12],
                        'is_final_complete': line[13]
                    })
                
                return measure_sheet
                
        except Exception as e:
            logger.error(f"Error getting measure sheet: {str(e)}")
            return None
    
    def get_all_measure_sheets(self) -> List[Dict]:
        """Get all measure sheets with basic info"""
        try:
            with self.engine.connect() as connection:
                query = text("""
                SELECT 
                    ms.measure_sheet_id,
                    ms.customer_id,
                    ms.created_at,
                    ms.status,
                    CONCAT(c.first_name, ' ', c.last_name) as customer_name,
                    CONCAT(c.address, ', ', c.city, ', ', c.state, ' ', c.zip) as full_address
                FROM MeasureSheets ms
                JOIN Customers c ON ms.customer_id = c.customer_id
                ORDER BY ms.created_at DESC
                """)
                
                results = connection.execute(query).fetchall()
                
                measure_sheets = []
                for row in results:
                    measure_sheets.append({
                        'measure_sheet_id': row[0],
                        'customer_id': row[1],
                        'measure_date': row[2],
                        'status': row[3],
                        'customer_name': row[4],
                        'address': row[5]
                    })
                
                return measure_sheets
                
        except Exception as e:
            logger.error(f"Error getting measure sheets: {str(e)}")
            return []
    
    def update_final_measurements(self, measure_id: str, line_id: int, 
                                final_width: float, final_height: float, 
                                final_quantity: int, final_notes: str) -> bool:
        """Update final measurements for a specific line"""
        try:
            print(f"🔍 Updating line {line_id} with data: width={final_width}, height={final_height}, qty={final_quantity}, notes='{final_notes}'")
            
            with self.engine.connect() as connection:
                query = text("""
                UPDATE MeasureLines 
                SET 
                    width_final = :final_width,
                    height_final = :final_height,
                    quantity = :final_quantity,
                    notes = :final_notes
                WHERE measure_sheet_id = :measure_id AND line_id = :line_id
                """)
                
                params = {
                    "final_width": final_width,
                    "final_height": final_height,
                    "final_quantity": final_quantity,
                    "final_notes": final_notes,
                    "measure_id": measure_id,
                    "line_id": line_id
                }
                print(f"📝 Executing query with params: {params}")
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                print(f"📊 Rows affected: {rows_affected}")
                
                if rows_affected == 0:
                    print(f"⚠️ No rows were updated for line {line_id}")
                    # Let's check if the line exists
                    check_query = text("SELECT line_id FROM MeasureLines WHERE measure_sheet_id = :measure_id AND line_id = :line_id")
                    result = connection.execute(check_query, {"measure_id": measure_id, "line_id": line_id}).fetchone()
                    if not result:
                        print(f"❌ Line {line_id} does not exist in measure sheet {measure_id}")
                    else:
                        print(f"✅ Line {line_id} exists but no update occurred")
                
                success = rows_affected > 0
                print(f"✅ Update {'successful' if success else 'failed'} for line {line_id}")
                return success
                
        except Exception as e:
            print(f"❌ Error updating final measurements: {str(e)}")
            logger.error(f"Error updating final measurements: {str(e)}")
            return False
    
    def create_initial_measure_sheet(self, payload: dict) -> dict:
        """Create a new initial measure sheet with customer and measure lines"""
        try:
            with self.engine.connect() as connection:
                # Extract data from payload
                customer_info = payload.get('customer_info', {})
                sheet_metadata = payload.get('sheet_metadata', {})
                measurements = payload.get('line_items', [])  # Changed from 'measurements' to 'line_items'
                
                # Insert customer if not exists
                customer_id = self._get_or_create_customer(connection, customer_info)
                
                # Create measure sheet
                measure_sheet_id = self._create_measure_sheet(connection, customer_id, sheet_metadata)
                
                # Create measure lines
                for i, measurement in enumerate(measurements, 1):
                    self._create_measure_line(connection, measure_sheet_id, measurement, i)
                
                connection.commit()
                
                logger.info(f"✅ Created initial measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "measure_sheet_id": measure_sheet_id,
                    "customer_id": customer_id,
                    "message": "Initial measure sheet created successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error creating initial measure sheet: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create initial measure sheet"
            }
    
    def _get_or_create_customer(self, connection, customer_info: dict) -> str:
        """Get existing customer ID or create new customer"""
        # Check if customer exists by phone or email
        phone = customer_info.get('phone', '')
        email = customer_info.get('email', '')
        
        if phone:
            result = connection.execute(
                text("SELECT customer_id FROM Customers WHERE primary_phone = :phone"), 
                {"phone": phone}
            ).fetchone()
            if result:
                return result[0]
        
        if email:
            result = connection.execute(
                text("SELECT customer_id FROM Customers WHERE email = :email"), 
                {"email": email}
            ).fetchone()
            if result:
                return result[0]
        
        # Create new customer
        connection.execute(text("""
            INSERT INTO Customers (first_name, last_name, address, city, state, zip, primary_phone, email, country)
            VALUES (:first_name, :last_name, :address, :city, :state, :zip, :phone, :email, :country)
        """), {
            "first_name": customer_info.get('first_name', ''),
            "last_name": customer_info.get('last_name', ''),
            "address": customer_info.get('address', ''),
            "city": customer_info.get('city', ''),
            "state": customer_info.get('state', ''),
            "zip": customer_info.get('zip', ''),
            "phone": customer_info.get('phone', ''),
            "email": customer_info.get('email', ''),
            "country": 'USA'  # Default country
        })
        
        # Get the new customer ID (MySQL syntax)
        result = connection.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
        return str(result[0])
    
    def _create_measure_sheet(self, connection, customer_id: str, sheet_metadata: dict) -> str:
        """Create a new measure sheet record"""
        connection.execute(text("""
            INSERT INTO MeasureSheets (customer_id, status, created_at, created_by)
            VALUES (:customer_id, :status, NOW(), :created_by)
        """), {
            "customer_id": customer_id,
            "status": 'initial',
            "created_by": sheet_metadata.get('created_by', 'Unknown')
        })
        
        # Get the new measure sheet ID (MySQL syntax)
        result = connection.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
        measure_sheet_id = str(result[0])
        
        # Store project specifications in the MeasureSheets table
        # Handle boolean fields properly (bit type in SQL Server)
        lift_scaffold = 1 if sheet_metadata.get('lift_scaffold', '').lower() == 'yes' else 0
        pool_screen = 1 if sheet_metadata.get('pool_screen', '').lower() == 'yes' else 0
        finance = 1 if sheet_metadata.get('finance', '').lower() == 'cash' else 0
        
        connection.execute(text("""
            UPDATE MeasureSheets 
            SET glass_type = :glass_type, frame_color = :frame_color, glass_color = :glass_color, frame_type = :frame_type,
                lift_scaffold = :lift_scaffold, pool_screen = :pool_screen, roof_access = :roof_access, finance = :finance
            WHERE measure_sheet_id = :measure_sheet_id
        """), {
            "glass_type": sheet_metadata.get('glass_type', ''),
            "frame_color": sheet_metadata.get('frame_color', ''),
            "glass_color": sheet_metadata.get('glass_color', ''),
            "frame_type": sheet_metadata.get('frame_type', ''),
            "lift_scaffold": lift_scaffold,  # Boolean: 1 for Yes, 0 for No
            "pool_screen": pool_screen,    # Boolean: 1 for Yes, 0 for No
            "roof_access": sheet_metadata.get('roof_access', ''),
            "finance": finance,        # Boolean: 1 for Cash, 0 for other
            "measure_sheet_id": measure_sheet_id
        })
        
        return measure_sheet_id
    
    def _create_measure_line(self, connection, measure_sheet_id: str, measurement: dict, line_item_number: int):
        """Create both Initial and Final measure line records"""
        
        # Create Initial measure line
        connection.execute(text("""
            INSERT INTO MeasureLines (
                measure_sheet_id, line_item_number, room, type, width_initial, height_initial, 
                quantity, notes, measure_type
            )
            VALUES (:measure_sheet_id, :line_item_number, :room, :type, :width, :height, :quantity, :notes, :measure_type)
        """), {
            "measure_sheet_id": measure_sheet_id,
            "line_item_number": line_item_number,
            "room": measurement.get('room', ''),
            "type": measurement.get('type', ''),
            "width": measurement.get('width', 0.0),
            "height": measurement.get('height', 0.0),
            "quantity": measurement.get('quantity', 1),
            "notes": measurement.get('notes', ''),
            "measure_type": 'Initial'  # measure_type for initial measure
        })
        
        # Create Final measure line (with NULL final measurements)
        connection.execute(text("""
            INSERT INTO MeasureLines (
                measure_sheet_id, line_item_number, room, type, width_initial, height_initial, 
                quantity, notes, measure_type
            )
            VALUES (:measure_sheet_id, :line_item_number, :room, :type, :width, :height, :quantity, :notes, :measure_type)
        """), {
            "measure_sheet_id": measure_sheet_id,
            "line_item_number": line_item_number,
            "room": measurement.get('room', ''),
            "type": measurement.get('type', ''),
            "width": measurement.get('width', 0.0),
            "height": measurement.get('height', 0.0),
            "quantity": measurement.get('quantity', 1),
            "notes": measurement.get('notes', ''),
            "measure_type": 'Final'  # measure_type for final measure
        })

    def get_database_stats(self) -> Dict:
        """Get database statistics for testing"""
        try:
            with self.engine.connect() as connection:
                # Count customers
                result = connection.execute(text("SELECT COUNT(*) FROM Customers"))
                customer_count = result.fetchone()[0]
                
                # Count measure sheets
                result = connection.execute(text("SELECT COUNT(*) FROM MeasureSheets"))
                measure_sheet_count = result.fetchone()[0]
                
                # Count measure lines
                result = connection.execute(text("SELECT COUNT(*) FROM MeasureLines"))
                measure_line_count = result.fetchone()[0]
                
                # Count completed final measures
                result = connection.execute(text("SELECT COUNT(*) FROM MeasureLines WHERE width_final IS NOT NULL AND height_final IS NOT NULL"))
                completed_finals = result.fetchone()[0]
                
                return {
                    'customers': customer_count,
                    'measure_sheets': measure_sheet_count,
                    'measure_lines': measure_line_count,
                    'completed_finals': completed_finals,
                    'pending_finals': measure_line_count - completed_finals
                }
                
        except Exception as e:
            logger.error(f"Error getting database stats: {str(e)}")
            return {}

def test_measure_sheet_db():
    """Test the Measure Sheet database operations"""
    db = MeasureSheetDB()
    
    print("🔍 Testing Measure Sheet Database...")
    print("=" * 50)
    
    # Test connection
    if not db.test_connection():
        print("❌ Database connection failed!")
        return
    
    print("✅ Database connection successful!")
    
    # Get database stats
    stats = db.get_database_stats()
    print(f"\n📊 Database Statistics:")
    print(f"   Customers: {stats.get('customers', 0)}")
    print(f"   Measure Sheets: {stats.get('measure_sheets', 0)}")
    print(f"   Measure Lines: {stats.get('measure_lines', 0)}")
    print(f"   Completed Finals: {stats.get('completed_finals', 0)}")
    print(f"   Pending Finals: {stats.get('pending_finals', 0)}")
    
    # Get all measure sheets
    measure_sheets = db.get_all_measure_sheets()
    print(f"\n📋 Found {len(measure_sheets)} measure sheets:")
    
    for i, sheet in enumerate(measure_sheets[:5], 1):  # Show first 5
        print(f"   {i}. {sheet['measure_sheet_id']} - {sheet['customer_name']} ({sheet['status']})")
    
    if len(measure_sheets) > 5:
        print(f"   ... and {len(measure_sheets) - 5} more")
    
    # Test getting a specific measure sheet
    if measure_sheets:
        first_sheet = measure_sheets[0]['measure_sheet_id']
        print(f"\n🔍 Testing get_measure_sheet_by_id for: {first_sheet}")
        
        sheet_details = db.get_measure_sheet_by_id(first_sheet)
        if sheet_details:
            print(f"✅ Found measure sheet with {len(sheet_details['lines'])} lines")
            print(f"   Customer: {sheet_details['customer_name']}")
            print(f"   Address: {sheet_details['address']}")
            print(f"   Status: {sheet_details['status']}")
        else:
            print("❌ Could not retrieve measure sheet details")

if __name__ == "__main__":
    test_measure_sheet_db() 