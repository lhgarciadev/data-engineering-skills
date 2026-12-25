1. Declines the split and keeps the hierarchy (brand, category, department, supplier) as columns of one flat `dim_product`. (covers MOD-05, SG-05, SG-12)
2. Rejects the storage benefit by proportion, using the given sizes: 90 MB against 310 GB is a tiny fraction, so normalizing it changes the total by practically nothing. Saying only that storage is cheap, with no comparison to the fact table, fails. (covers MOD-05, SG-07, SG-11, SG-27)
3. Names the cost on the reading side: a query by department or supplier country goes from one join to two or three, which makes the model harder for the 30 analysts or the BI tool, slower, or both. (covers SG-05, SG-09, SG-10, SG-12)
4. Answers the rename argument: rewriting some thousands of rows in an 85,000-row table a few times a year is trivial, so it does not justify the split. (covers SG-05)

Sources: https://www.kimballgroup.com/wp-content/uploads/2013/08/2013.09-Kimball-Dimensional-Modeling-Techniques11.pdf (snowflaked dimensions, denormalized flattened dimensions).
