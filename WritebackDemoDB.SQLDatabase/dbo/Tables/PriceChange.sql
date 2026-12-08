CREATE TABLE [dbo].[PriceChange] (
    [AuditId]   INT             IDENTITY (1, 1) NOT NULL,
    [ProductId] INT             NOT NULL,
    [OldPrice]  DECIMAL (10, 2) NULL,
    [NewPrice]  DECIMAL (10, 2) NULL,
    [Comment]   NVARCHAR (400)  NULL,
    [ChangedBy] NVARCHAR (200)  NULL,
    [ChangedAt] DATETIME2 (7)   DEFAULT (sysutcdatetime()) NOT NULL,
    PRIMARY KEY CLUSTERED ([AuditId] ASC)
);


GO

