# Nashville Housing Data Cleaning: SQL and Python

This project cleans a dataset of 56,477 Nashville property sales so it's ready for analysis. I did the cleaning twice, with the same steps:

- **SQL Server:** `SQL-Data cleaning portfolio.sql`
- **Python (pandas, Jupyter Notebook):** [`python/Nashville_Housing_Data_Cleaning.ipynb`](python/Nashville_Housing_Data_Cleaning.ipynb). The [`python/`](python/) folder also has a before-and-after data quality report and a chart of median sale price by year

Both versions standardize sale dates, fill missing property addresses using ParcelID, split addresses into separate columns, change Y/N to Yes/No, remove duplicate sales and drop unused columns.
