USE SuiteMaster
GO

CREATE TABLE dbo.customer_notes (
    NoteID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,
    NoteDate DATETIME2 NOT NULL DEFAULT GETDATE(),
    NoteText TEXT NOT NULL,
    CreatedBy VARCHAR(100), -- Optional: who added the note
    IsPinned BIT DEFAULT 0, -- Optional: for displaying key notes prominently
    FOREIGN KEY (CustomerID) REFERENCES dbo.customers(CustomerID)
);
