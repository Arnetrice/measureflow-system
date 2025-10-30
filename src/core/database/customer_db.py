#!/usr/bin/env python3
"""
Customer database operations for STH_ERP_V2
Handles customer management, profiles, and contact information
"""

from sqlalchemy import text
from typing import List, Dict, Optional
import logging
from .db import db_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CustomerDB:
    """Database operations for Customer management"""
    
    def __init__(self):
        self.engine = db_manager.get_engine()
    
    def test_connection(self) -> bool:
        """Test database connection"""
        return db_manager.test_connection()
    
    def get_all_customers(self) -> List[Dict]:
        """Get all customers with basic information"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    customer_id,
                    first_name,
                    last_name,
                    email,
                    primary_phone,
                    address,
                    city,
                    state,
                    zip,
                    created_at
                FROM customers
                ORDER BY created_at DESC
                """)
                
                results = connection.execute(query).fetchall()
                
                customers = []
                for row in results:
                    customers.append({
                        'customer_id': row[0],
                        'first_name': row[1],
                        'last_name': row[2],
                        'email': row[3],
                        'primary_phone': row[4],
                        'address': row[5],
                        'city': row[6],
                        'state': row[7],
                        'zip': row[8],
                        'created_at': row[9],
                        'full_name': f"{row[1]} {row[2]}",
                        'full_address': f"{row[5]}, {row[6]}, {row[7]} {row[8]}"
                    })
                
                return customers
                
        except Exception as e:
            logger.error(f"Error getting customers: {str(e)}")
            return []
    
    def get_customer_by_id(self, customer_id: str) -> Optional[Dict]:
        """Get customer details by ID"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    customer_id,
                    first_name,
                    last_name,
                    email,
                    primary_phone,
                    secondary_phone,
                    address,
                    city,
                    state,
                    zip,
                    created_at,
                    notes
                FROM customers
                WHERE customer_id = :customer_id
                """)
                
                result = connection.execute(query, {"customer_id": customer_id}).fetchone()
                
                if not result:
                    return None
                
                return {
                    'customer_id': result[0],
                    'first_name': result[1],
                    'last_name': result[2],
                    'email': result[3],
                    'primary_phone': result[4],
                    'secondary_phone': result[5],
                    'address': result[6],
                    'city': result[7],
                    'state': result[8],
                    'zip': result[9],
                    'created_at': result[10],
                    'notes': result[11],
                    'full_name': f"{result[1]} {result[2]}",
                    'full_address': f"{result[6]}, {result[7]}, {result[8]} {result[9]}"
                }
                
        except Exception as e:
            logger.error(f"Error getting customer: {str(e)}")
            return None
    
    def create_customer(self, customer_data: Dict) -> Optional[str]:
        """Create a new customer"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                INSERT INTO customers (
                    first_name, last_name, email, primary_phone, secondary_phone,
                    address, city, state, zip, notes
                ) VALUES (
                    :first_name, :last_name, :email, :primary_phone, :secondary_phone,
                    :address, :city, :state, :zip, :notes
                )
                """)
                
                result = connection.execute(query, customer_data)
                customer_id = result.lastrowid
                
                logger.info(f"✅ Created customer: {customer_id}")
                return str(customer_id)
                
        except Exception as e:
            logger.error(f"Error creating customer: {str(e)}")
            return None
    
    def update_customer(self, customer_id: str, customer_data: Dict) -> bool:
        """Update customer information"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                UPDATE customers SET
                    first_name = :first_name,
                    last_name = :last_name,
                    email = :email,
                    primary_phone = :primary_phone,
                    secondary_phone = :secondary_phone,
                    address = :address,
                    city = :city,
                    state = :state,
                    zip = :zip,
                    notes = :notes
                WHERE customer_id = :customer_id
                """)
                
                customer_data['customer_id'] = customer_id
                result = connection.execute(query, customer_data)
                
                success = result.rowcount > 0
                if success:
                    logger.info(f"✅ Updated customer: {customer_id}")
                else:
                    logger.warning(f"⚠️ No customer found with ID: {customer_id}")
                
                return success
                
        except Exception as e:
            logger.error(f"Error updating customer: {str(e)}")
            return False
    
    def delete_customer(self, customer_id: str) -> bool:
        """Delete a customer (soft delete or hard delete)"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Check if customer has associated measure sheets
                check_query = text("SELECT COUNT(*) FROM measure_sheets WHERE customer_id = :customer_id")
                result = connection.execute(check_query, {"customer_id": customer_id}).fetchone()
                
                if result[0] > 0:
                    logger.warning(f"⚠️ Cannot delete customer {customer_id} - has {result[0]} measure sheets")
                    return False
                
                # Delete customer
                query = text("DELETE FROM customers WHERE customer_id = :customer_id")
                result = connection.execute(query, {"customer_id": customer_id})
                
                success = result.rowcount > 0
                if success:
                    logger.info(f"✅ Deleted customer: {customer_id}")
                else:
                    logger.warning(f"⚠️ No customer found with ID: {customer_id}")
                
                return success
                
        except Exception as e:
            logger.error(f"Error deleting customer: {str(e)}")
            return False
    
    def search_customers(self, search_term: str) -> List[Dict]:
        """Search customers by name, email, or phone"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    customer_id,
                    first_name,
                    last_name,
                    email,
                    primary_phone,
                    address,
                    city,
                    state,
                    zip
                FROM customers
                WHERE 
                    first_name LIKE :search_term OR
                    last_name LIKE :search_term OR
                    email LIKE :search_term OR
                    primary_phone LIKE :search_term
                ORDER BY last_name, first_name
                """)
                
                search_pattern = f"%{search_term}%"
                results = connection.execute(query, {"search_term": search_pattern}).fetchall()
                
                customers = []
                for row in results:
                    customers.append({
                        'customer_id': row[0],
                        'first_name': row[1],
                        'last_name': row[2],
                        'email': row[3],
                        'primary_phone': row[4],
                        'address': row[5],
                        'city': row[6],
                        'state': row[7],
                        'zip': row[8],
                        'full_name': f"{row[1]} {row[2]}",
                        'full_address': f"{row[5]}, {row[6]}, {row[7]} {row[8]}"
                    })
                
                return customers
                
        except Exception as e:
            logger.error(f"Error searching customers: {str(e)}")
            return []
    
    def get_customer_stats(self) -> Dict:
        """Get customer statistics"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Total customers
                result = connection.execute(text("SELECT COUNT(*) FROM customers"))
                total_customers = result.fetchone()[0]
                
                # Customers with measure sheets
                result = connection.execute(text("SELECT COUNT(DISTINCT customer_id) FROM measure_sheets"))
                customers_with_measures = result.fetchone()[0]
                
                # Recent customers (last 30 days)
                result = connection.execute(text("SELECT COUNT(*) FROM customers WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)"))
                recent_customers = result.fetchone()[0]
                
                return {
                    'total_customers': total_customers,
                    'customers_with_measures': customers_with_measures,
                    'recent_customers': recent_customers,
                    'customers_without_measures': total_customers - customers_with_measures
                }
                
        except Exception as e:
            logger.error(f"Error getting customer stats: {str(e)}")
            return {}

def test_customer_db():
    """Test the Customer database operations"""
    db = CustomerDB()
    
    print("🔍 Testing Customer Database...")
    print("=" * 50)
    
    # Test connection
    if not db.test_connection():
        print("❌ Database connection failed!")
        return
    
    print("✅ Database connection successful!")
    
    # Get customer stats
    stats = db.get_customer_stats()
    print(f"\n📊 Customer Statistics:")
    print(f"   Total Customers: {stats.get('total_customers', 0)}")
    print(f"   With Measure Sheets: {stats.get('customers_with_measures', 0)}")
    print(f"   Recent (30 days): {stats.get('recent_customers', 0)}")
    
    # Get all customers
    customers = db.get_all_customers()
    print(f"\n📋 Found {len(customers)} customers:")
    
    for i, customer in enumerate(customers[:5], 1):  # Show first 5
        print(f"   {i}. {customer['full_name']} - {customer['email']}")
    
    if len(customers) > 5:
        print(f"   ... and {len(customers) - 5} more")

if __name__ == "__main__":
    test_customer_db() 