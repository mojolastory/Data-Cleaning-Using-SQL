# Data Cleaning Using SQL: Nashville Housing Data

Cleaning a raw real-estate dataset in **Microsoft SQL Server** so it is consistent, complete and ready for analysis.

**Tools:** SQL Server, SQL Server Management Studio (T-SQL)

## Data

`Nashville Housing Data for Data Cleaning.xlsx`: public Nashville, Tennessee property sales records (parcel ID,
property and owner addresses, sale date, sale price, legal reference, "sold as vacant" flag and more), imported into a
SQL Server table called `Nashvillehousing`.

## Cleaning steps

All queries are in `SQL-Data cleaning portfolio.sql`, in this order:

| Step | Problem | What the query does | SQL used |
| --- | --- | --- | --- |
| 1 | Sale dates stored as date-time text | Converts `SaleDate` to a standard `DATE` column (`SaleDateConvert`) | `CONVERT`, `ALTER TABLE`, `UPDATE` |
| 2 | Missing property addresses | Fills blanks using another record with the same `ParcelID` | Self `JOIN`, `ISNULL` |
| 3 | Property address in one combined field | Splits it into separate address and city columns | `SUBSTRING`, `CHARINDEX` |
| 4 | Owner address in one combined field | Splits it into address, city and state columns | `PARSENAME`, `REPLACE` |
| 5 | "Sold as vacant" recorded as Y, N, Yes and No | Standardizes every value to Yes or No | `CASE WHEN` |
| 6 | Duplicate sales records | Finds and removes rows with the same parcel, address, price, date and legal reference | CTE, `ROW_NUMBER() OVER (PARTITION BY …)` |
| 7 | Columns no longer needed after cleaning | Drops the original combined and unused columns | `ALTER TABLE … DROP COLUMN` |

## Result

A cleaner table with standardized dates, no missing property addresses, separate address, city and state fields,
consistent Yes/No values and no duplicate sales, ready for reporting and analysis.

## Skills shown

Data cleaning and validation · handling missing values · string parsing · standardizing categories ·
de-duplication with window functions · table restructuring in SQL Server

## How to run

1. Import `Nashville Housing Data for Data Cleaning.xlsx` into a SQL Server database (the script uses a database
   named `Porfolio Project` and a table named `Nashvillehousing`).
2. Open `SQL-Data cleaning portfolio.sql` in SQL Server Management Studio and run each section in order.

## Author

Mojolaoluwa Olaiya: [LinkedIn](https://www.linkedin.com/in/mojolaoluwa-olaiya/) ·
[Portfolio](https://mojolastory.github.io/mojolaporfolio1.github.io/)
