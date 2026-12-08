CREATE TABLE [dbo].[ProductPricing] (
    [ProductId]     INT             NOT NULL,
    [ProductName]   NVARCHAR (100)  NOT NULL,
    [Category]      NVARCHAR (50)   NOT NULL,
    [Price]         DECIMAL (10, 2) NOT NULL,
    [Status]        NVARCHAR (20)   DEFAULT ('Active') NOT NULL,
    [Comment]       NVARCHAR (400)  NULL,
    [LastUpdatedAt] DATETIME2 (7)   DEFAULT (sysutcdatetime()) NOT NULL,
    PRIMARY KEY CLUSTERED ([ProductId] ASC)
);


GO

