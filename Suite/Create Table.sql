USE SuiteMaster 
GO

CREATE TABLE dbo.customers (
	CustomerID INT IDENTITY(1,1) PRIMARY KEY,
	CustomerName VARCHAR(255) NOT NULL,
	CustomerPrimaryPhoneNumber VARCHAR(50),
	CustomerPrimaryEmail VARCHAR(255),
	CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
	UpdatedAt DATETIME2 NULL
);

CREATE TABLE  dbo.customer_contacts (
    ContactID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    ContactName VARCHAR(255) NOT NULL,
    ContactPhoneNumber VARCHAR(50),
    ContactEmail VARCHAR(255),
    ContactRole VARCHAR(100), -- (optional, ex: Project Manager, Billing Contact)
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    UpdatedAt DATETIME2 NULL,
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID)
);

CREATE TABLE  dbo.customer_addresses (
    CustomerAddressID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    AddressType VARCHAR(50) NOT NULL, -- Billing, Shipping, Service, etc.
    AddressLine1 VARCHAR(255) NOT NULL,
    AddressLine2 VARCHAR(255), -- optional
    City VARCHAR(100) NOT NULL,
    State VARCHAR(50) NOT NULL,
    PostalCode VARCHAR(20) NOT NULL,
    Country VARCHAR(100) NOT NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    UpdatedAt DATETIME2 NULL,
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID)
);


CREATE TABLE  dbo.customer_types (
    CustomerTypeID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerTypeName VARCHAR(100) NOT NULL
);


CREATE TABLE  dbo.customer_customer_types (
    CustomerCustomerTypeID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    CustomerTypeID INT NOT NULL,
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID),
    FOREIGN KEY (CustomerTypeID) REFERENCES dbo.customer_types(CustomerTypeID)
);


CREATE TABLE  dbo.clients (
    ClientID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    ClientName VARCHAR(255) NOT NULL,
    PhoneNumber VARCHAR(50),
    Email VARCHAR(255),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    UpdatedAt DATETIME2 NULL,
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID)
);


CREATE TABLE  dbo.client_addresses (
    ClientAddressID INT IDENTITY(1,1) PRIMARY KEY,
    ClientID INT NOT NULL,
    AddressType VARCHAR(50) NOT NULL, -- Example: Job Site, Billing, Shipping
    AddressLine1 VARCHAR(255) NOT NULL,
    AddressLine2 VARCHAR(255), -- Optional
    City VARCHAR(100) NOT NULL,
    State VARCHAR(50) NOT NULL,
    PostalCode VARCHAR(20) NOT NULL,
    Country VARCHAR(100) NOT NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    UpdatedAt DATETIME2 NULL,
    FOREIGN KEY (ClientID) REFERENCES dbo.clients(ClientID)
);


CREATE TABLE  dbo.client_customers (
    ClientCustomerID INT IDENTITY(1,1) PRIMARY KEY,
    ClientID INT NOT NULL,
    CustomerName VARCHAR(255) NOT NULL,
    PhoneNumber VARCHAR(50),
    Email VARCHAR(255),
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    FOREIGN KEY (ClientID) REFERENCES dbo.clients(ClientID)
);

CREATE TABLE  dbo.client_types (
    ClientTypeID INT IDENTITY(1,1) PRIMARY KEY,
    ClientTypeName VARCHAR(100) NOT NULL
);


CREATE TABLE dbo.client_client_types (
    ClientClientTypeID INT IDENTITY(1,1) PRIMARY KEY,
    ClientID INT NOT NULL,
    ClientTypeID INT NOT NULL,
    FOREIGN KEY (ClientID) REFERENCES dbo.clients(ClientID),
    FOREIGN KEY (ClientTypeID) REFERENCES dbo.client_types(ClientTypeID)
);

