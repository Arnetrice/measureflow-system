USE SuiteMaster
GO

CREATE TABLE dbo.customer_contact_history (
    ContactHistoryID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    ContactID INT NULL, -- Optional: if you want to tie to a specific person
    ContactDate DATETIME2 NOT NULL DEFAULT GETDATE(),
    Method VARCHAR(50), -- Call, Email, Visit, etc.
    Summary VARCHAR(500), -- Short description
    Notes TEXT, -- Detailed notes
    CreatedBy VARCHAR(100), -- Optional: who logged it
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID),
    FOREIGN KEY (ContactID) REFERENCES dbo.customer_contacts(ContactID)
);
