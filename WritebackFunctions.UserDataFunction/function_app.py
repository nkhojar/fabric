import fabric.functions as fn

udf = fn.UserDataFunctions()

# The alias in @udf.connection must be a string literal that matches the data connection alias.


@udf.connection(argName="sqlDB", alias="WritebackDemoDB")
@udf.function()
def update_product_price(
    sqlDB: fn.FabricSqlConnection,
    productId: int,
    newPrice: float,
    comment: str,
) -> str:
    """Updates a product price in dbo.ProductPricing and writes an audit row."""
    if newPrice <= 0:
        raise fn.UserThrownError("Price must be greater than zero.", {"newPrice": newPrice})

    connection = sqlDB.connect()
    cursor = connection.cursor()

    cursor.execute("SELECT Price FROM dbo.ProductPricing WHERE ProductId = ?", (productId,))
    row = cursor.fetchone()
    if row is None:
        raise fn.UserThrownError(f"Product {productId} not found.", {"productId": productId})
    old_price = row[0]

    cursor.execute(
        "UPDATE dbo.ProductPricing SET Price = ?, Comment = ?, LastUpdatedAt = SYSUTCDATETIME() WHERE ProductId = ?",
        (newPrice, comment, productId),
    )
    cursor.execute(
        "INSERT INTO dbo.PriceChange (ProductId, OldPrice, NewPrice, Comment, ChangedBy) "
        "VALUES (?, ?, ?, ?, SUSER_SNAME())",
        (productId, old_price, newPrice, comment),
    )
    connection.commit()
    cursor.close()
    connection.close()
    return f"Product {productId}: price changed from {old_price} to {newPrice}."


@udf.connection(argName="sqlDB", alias="WritebackDemoDB")
@udf.function()
def set_product_status(sqlDB: fn.FabricSqlConnection, productId: int, status: str) -> str:
    """Sets a product Active or Discontinued."""
    if status not in ("Active", "Discontinued"):
        raise fn.UserThrownError("Status must be 'Active' or 'Discontinued'.", {"status": status})

    connection = sqlDB.connect()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE dbo.ProductPricing SET Status = ?, LastUpdatedAt = SYSUTCDATETIME() WHERE ProductId = ?",
        (status, productId),
    )
    connection.commit()
    cursor.close()
    connection.close()
    return f"Product {productId} is now {status}."
