---
name: product-dimension-split
tags: [probe, judgement]
runs: 2
expected_outcome: >-
  Declines the split and keeps one flat product dimension, because 90 MB next to a 310 GB fact is a rounding error, while analysts pay with more joins on every query. A rename touches a few thousand rows of a small table, which is trivial.
---

Pull request open on our BigQuery sales mart, and I have to answer it today:

> **Normalize dim_product**
>
> `dim_product` has 85,000 rows and 62 columns (90 MB). The text "Household Cleaning" is stored 9,100 times. This PR splits it:
>
> - `dim_product` (product_key, sku, name, size, brand_key, category_key, supplier_key)
> - `dim_brand` (brand_key, brand_name, brand_owner)
> - `dim_category` (category_key, category_name, department_key)
> - `dim_department` (department_key, department_name)
> - `dim_supplier` (supplier_key, supplier_name, country_key)
> - `dim_country` (country_key, country_name)
>
> Benefits: every value is stored once, we save storage, and renaming a category becomes a one-row update instead of thousands.

The mart is one fact, `fct_sales` (2.6 billion rows, 310 GB), and six dimensions. About 30 analysts write their own SQL against it or drag fields in the BI tool, mostly by brand, category and department. Categories get renamed three or four times a year.

The author is senior and the diff is clean. Write my review comment, under 180 words, with a clear approve or decline.
