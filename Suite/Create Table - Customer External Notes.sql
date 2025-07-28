USE SuiteMaster
GO

CREATE TABLE dbo.customer_external_notes (
    ExternalNoteID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    Source VARCHAR(50), -- e.g., "Order Form", "Portal", "Email", "Phone Call"
    SubmittedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    SubmittedBy VARCHAR(255), -- Optional: "John Smith" or "Customer Portal"
    NoteText TEXT NOT NULL,
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID)
);

