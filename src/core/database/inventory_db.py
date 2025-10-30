#!/usr/bin/env python3
"""
Inventory database operations for STH_ERP_V2
Handles product catalog, stock management, and inventory tracking
"""

from sqlalchemy import text
from typing import List, Dict, Optional
import logging
from .db import db_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InventoryDB:
    """Database operations for Inventory management"""
    
    def __init__(self):
        self.engine = db_manager.get_engine()
    
    def test_connection(self) -> bool:
        """Test database connection"""
        return db_manager.test_connection()
    
    def get_all_products(self) -> List[Dict]:
        """Get all products with basic information"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    product_id,
                    product_name,
                    product_code,
                    category,
                    description,
                    unit_price,
                    stock_quantity,
                    reorder_level,
                    supplier_id,
                    created_at
                FROM products
                ORDER BY product_name
                """)
                
                results = connection.execute(query).fetchall()
                
                products = []
                for row in results:
                    products.append({
                        'product_id': row[0],
                        'product_name': row[1],
                        'product_code': row[2],
                        'category': row[3],
                        'description': row[4],
                        'unit_price': float(row[5]) if row[5] else 0.0,
                        'stock_quantity': row[6] or 0,
                        'reorder_level': row[7] or 0,
                        'supplier_id': row[8],
                        'created_at': row[9],
                        'status': 'In Stock' if (row[6] or 0) > 0 else 'Out of Stock',
                        'low_stock': (row[6] or 0) <= (row[7] or 0) if row[6] and row[7] else False
                    })
                
                return products
                
        except Exception as e:
            logger.error(f"Error getting products: {str(e)}")
            return []
    
    def get_product_by_id(self, product_id: str) -> Optional[Dict]:
        """Get product details by ID"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    p.product_id,
                    p.product_name,
                    p.product_code,
                    p.category,
                    p.description,
                    p.unit_price,
                    p.stock_quantity,
                    p.reorder_level,
                    p.supplier_id,
                    p.created_at,
                    s.supplier_name
                FROM products p
                LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
                WHERE p.product_id = :product_id
                """)
                
                result = connection.execute(query, {"product_id": product_id}).fetchone()
                
                if not result:
                    return None
                
                return {
                    'product_id': result[0],
                    'product_name': result[1],
                    'product_code': result[2],
                    'category': result[3],
                    'description': result[4],
                    'unit_price': float(result[5]) if result[5] else 0.0,
                    'stock_quantity': result[6] or 0,
                    'reorder_level': result[7] or 0,
                    'supplier_id': result[8],
                    'created_at': result[9],
                    'supplier_name': result[10],
                    'status': 'In Stock' if (result[6] or 0) > 0 else 'Out of Stock',
                    'low_stock': (result[6] or 0) <= (result[7] or 0) if result[6] and result[7] else False
                }
                
        except Exception as e:
            logger.error(f"Error getting product: {str(e)}")
            return None
    
    def create_product(self, product_data: Dict) -> Optional[str]:
        """Create a new product"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                INSERT INTO products (
                    product_name, product_code, category, description,
                    unit_price, stock_quantity, reorder_level, supplier_id
                ) VALUES (
                    :product_name, :product_code, :category, :description,
                    :unit_price, :stock_quantity, :reorder_level, :supplier_id
                )
                """)
                
                result = connection.execute(query, product_data)
                product_id = result.lastrowid
                
                logger.info(f"✅ Created product: {product_id}")
                return str(product_id)
                
        except Exception as e:
            logger.error(f"Error creating product: {str(e)}")
            return None
    
    def update_product(self, product_id: str, product_data: Dict) -> bool:
        """Update product information"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                UPDATE products SET
                    product_name = :product_name,
                    product_code = :product_code,
                    category = :category,
                    description = :description,
                    unit_price = :unit_price,
                    stock_quantity = :stock_quantity,
                    reorder_level = :reorder_level,
                    supplier_id = :supplier_id
                WHERE product_id = :product_id
                """)
                
                product_data['product_id'] = product_id
                result = connection.execute(query, product_data)
                
                success = result.rowcount > 0
                if success:
                    logger.info(f"✅ Updated product: {product_id}")
                else:
                    logger.warning(f"⚠️ No product found with ID: {product_id}")
                
                return success
                
        except Exception as e:
            logger.error(f"Error updating product: {str(e)}")
            return False
    
    def update_stock_quantity(self, product_id: str, new_quantity: int) -> bool:
        """Update product stock quantity"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                                UPDATE products
                SET stock_quantity = :new_quantity
                WHERE product_id = :product_id
                """)
                
                result = connection.execute(query, {
                    "product_id": product_id,
                    "new_quantity": new_quantity
                })
                
                success = result.rowcount > 0
                if success:
                    logger.info(f"✅ Updated stock for product {product_id}: {new_quantity}")
                else:
                    logger.warning(f"⚠️ No product found with ID: {product_id}")
                
                return success
                
        except Exception as e:
            logger.error(f"Error updating stock: {str(e)}")
            return False
    
    def search_products(self, search_term: str) -> List[Dict]:
        """Search products by name, code, or category"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    product_id,
                    product_name,
                    product_code,
                    category,
                    unit_price,
                    stock_quantity,
                    reorder_level
                FROM products
                WHERE 
                    product_name LIKE :search_term OR
                    product_code LIKE :search_term OR
                    category LIKE :search_term
                ORDER BY product_name
                """)
                
                search_pattern = f"%{search_term}%"
                results = connection.execute(query, {"search_term": search_pattern}).fetchall()
                
                products = []
                for row in results:
                    products.append({
                        'product_id': row[0],
                        'product_name': row[1],
                        'product_code': row[2],
                        'category': row[3],
                        'unit_price': float(row[4]) if row[4] else 0.0,
                        'stock_quantity': row[5] or 0,
                        'reorder_level': row[6] or 0,
                        'status': 'In Stock' if (row[5] or 0) > 0 else 'Out of Stock',
                        'low_stock': (row[5] or 0) <= (row[6] or 0) if row[5] and row[6] else False
                    })
                
                return products
                
        except Exception as e:
            logger.error(f"Error searching products: {str(e)}")
            return []
    
    def get_low_stock_products(self) -> List[Dict]:
        """Get products that are low on stock"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                SELECT 
                    product_id,
                    product_name,
                    product_code,
                    category,
                    stock_quantity,
                    reorder_level
                FROM products
                WHERE stock_quantity <= reorder_level
                ORDER BY stock_quantity ASC
                """)
                
                results = connection.execute(query).fetchall()
                
                products = []
                for row in results:
                    products.append({
                        'product_id': row[0],
                        'product_name': row[1],
                        'product_code': row[2],
                        'category': row[3],
                        'stock_quantity': row[4] or 0,
                        'reorder_level': row[5] or 0,
                        'needed_quantity': (row[5] or 0) - (row[4] or 0)
                    })
                
                return products
                
        except Exception as e:
            logger.error(f"Error getting low stock products: {str(e)}")
            return []
    
    def get_inventory_stats(self) -> Dict:
        """Get inventory statistics"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Total products
                result = connection.execute(text("SELECT COUNT(*) FROM products"))
                total_products = result.fetchone()[0]
                
                # Products in stock
                result = connection.execute(text("SELECT COUNT(*) FROM products WHERE stock_quantity > 0"))
                products_in_stock = result.fetchone()[0]
                
                # Low stock products
                result = connection.execute(text("SELECT COUNT(*) FROM products WHERE stock_quantity <= reorder_level"))
                low_stock_products = result.fetchone()[0]
                
                # Out of stock products
                result = connection.execute(text("SELECT COUNT(*) FROM products WHERE stock_quantity = 0"))
                out_of_stock_products = result.fetchone()[0]
                
                # Total inventory value
                result = connection.execute(text("SELECT SUM(stock_quantity * unit_price) FROM products WHERE stock_quantity > 0"))
                total_value = result.fetchone()[0] or 0.0
                
                return {
                    'total_products': total_products,
                    'products_in_stock': products_in_stock,
                    'low_stock_products': low_stock_products,
                    'out_of_stock_products': out_of_stock_products,
                    'total_inventory_value': float(total_value)
                }
                
        except Exception as e:
            logger.error(f"Error getting inventory stats: {str(e)}")
            return {}

def test_inventory_db():
    """Test the Inventory database operations"""
    db = InventoryDB()
    
    print("🔍 Testing Inventory Database...")
    print("=" * 50)
    
    # Test connection
    if not db.test_connection():
        print("❌ Database connection failed!")
        return
    
    print("✅ Database connection successful!")
    
    # Get inventory stats
    stats = db.get_inventory_stats()
    print(f"\n📊 Inventory Statistics:")
    print(f"   Total Products: {stats.get('total_products', 0)}")
    print(f"   In Stock: {stats.get('products_in_stock', 0)}")
    print(f"   Low Stock: {stats.get('low_stock_products', 0)}")
    print(f"   Out of Stock: {stats.get('out_of_stock_products', 0)}")
    print(f"   Total Value: ${stats.get('total_inventory_value', 0):.2f}")
    
    # Get all products
    products = db.get_all_products()
    print(f"\n📋 Found {len(products)} products:")
    
    for i, product in enumerate(products[:5], 1):  # Show first 5
        print(f"   {i}. {product['product_name']} - {product['stock_quantity']} in stock")
    
    if len(products) > 5:
        print(f"   ... and {len(products) - 5} more")
    
    # Get low stock products
    low_stock = db.get_low_stock_products()
    if low_stock:
        print(f"\n⚠️ Low Stock Products ({len(low_stock)}):")
        for product in low_stock[:3]:  # Show first 3
            print(f"   - {product['product_name']}: {product['stock_quantity']} (need {product['needed_quantity']})")

if __name__ == "__main__":
    test_inventory_db() 