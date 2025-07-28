USE SuiteMaster
GO

CREATE TABLE dbo.site_addresses (
    SiteAddressID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NULL,   -- Optional link to a customer
    ClientID INT NULL,     -- Optional link to a client
    OrderID INT NULL,      -- Optional link to a specific order (when you build Orders table)
    
    SiteName VARCHAR(255), -- Optional label: "Lot 12 - Phase 1", "Front Building", etc.
    AddressLine1 VARCHAR(255) NOT NULL,
    AddressLine2 VARCHAR(255), -- Optional
    City VARCHAR(100) NOT NULL,
    State VARCHAR(50) NOT NULL,
    PostalCode VARCHAR(20) NOT NULL,
    Country VARCHAR(100) NOT NULL DEFAULT 'USA',
    
    Notes VARCHAR(500), -- Optional field for delivery instructions, gate codes, etc.
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    UpdatedAt DATETIME2 NULL,
    
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID),
    FOREIGN KEY (ClientID) REFERENCES dbo.clients(ClientID)
    -- Add FK to Orders table later once it's created:
    -- FOREIGN KEY (OrderID) REFERENCES dbo.Orders(OrderID)
);
