# Nashville Housing Data Cleaning in Python

This folder rebuilds my SQL Server cleaning project, as a Jupyter notebook, (`SQL-Data cleaning portfolio.sql`, one folder up) in Python with pandas. It uses the same Nashville housing dataset of 56,477 property sales.

## What the script does

| Step | SQL version | Python version |
|---|---|---|
| Standardize sale date | `CONVERT(Date, SaleDate)` | `pd.to_datetime()` |
| Fill missing property addresses | Self-join on `ParcelID` + `ISNULL()` | `groupby("ParcelID")` + `fillna()` |
| Split addresses into street, city, state | `SUBSTRING` / `CHARINDEX` / `PARSENAME` | `str.split(",", expand=True)` |
| Change Y/N to Yes/No | `CASE WHEN` | `replace()` |
| Remove duplicate sales | `ROW_NUMBER() OVER (PARTITION BY ...)` | `drop_duplicates(subset=...)` |
| Drop unused columns | `ALTER TABLE ... DROP COLUMN` | `drop(columns=...)` |

## Results

| | Before | After |
|---|---|---|
| Rows | 56,477 | 56,373 (104 duplicates removed) |
| Missing property addresses | 29 | 0 |
| SoldAsVacant values | N, No, Y, Yes | No, Yes |

Median sale prices rose every year, from $180,000 in 2013 to $229,535 in 2016. Two sales are dated 2019, outside the dataset's 2013–2016 range. They are probably date errors, so the chart leaves them out.

![Median sale price by year](output/median_price_by_year.png)

## Files

- **[Nashville_Housing_Data_Cleaning.ipynb](Nashville_Housing_Data_Cleaning.ipynb):** Jupyter notebook that runs one cleaning step per cell, with results shown under each step
- **clean_nashville_housing.py:** the same cleaning as a script that runs in one go: `python clean_nashville_housing.py`

Both read the Excel file in the folder above. Install the libraries with `pip install -r requirements.txt`.

## Tools

Python, pandas, matplotlib, Jupyter Notebook
