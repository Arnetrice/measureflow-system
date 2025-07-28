import pymssql

# Connection parameters
server = 'localhost\\SQLEXPRESS'
database = 'STH_ERP'
username = 'sa'
password = ''

try:
    # Try connecting directly with pymssql
    conn = pymssql.connect(
        server=server,
        database=database,
        user=username,
        password=password
    )
    
    print("Successfully connected!")
    
    # Test query
    cursor = conn.cursor()
    cursor.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'")
    tables = cursor.fetchall()
    
    print("\nFound tables:")
    for table in tables:
        print(f"- {table[0]}")
        
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"Error: {str(e)}") 