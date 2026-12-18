## Decisions
- Download one day at a time because: a one-week export came back unusable (probably size but not confirmed), and one day is a small unit that can be retried and counted on its own.
- Raw table keeps all 15 source columns as text using snake_case names, plus three additional metadata columns: source_file, source_day, and loaded_at.

## Load decisions
- Every column read as text using dtype=str so raw stays authentic to the source.
- Each file is loaded with delete then insert inside one transaction to prevent duplicates. 
- Each load writes a row to audit.load_log (failed loads are not logged as yet, planned for #14).

## Fraud category mapping
- Decided to create tiers because when reviewing the data one sub issue "Information belongs to someone else" was about 35% of the sample so it was easier to sort them into tiers since the definition changes the numbers. 
- Tier 1 is the headline number because it's the clearest signal: the complaint itself says fraud or unauthorized activity. Tiers 2 and 3 are shown separately.
- "Information belongs to someone else" is Tier 3 only because it can mean identity theft, but it can also be mixed-up credit files or errors.
- Disputed-charge handling (534 complaints) is excluded because this is related to how the company handled the complaint and doesn't clarify what the fraud charge was. 
- The mapping lives in a CSV seed (`dbt_project/seeds/fraud_category_map.csv`) rather than a SQL CASE statement. This separates business logic from code and makes updates safer and cleaner. This also allows anyone to read or review the CSV without knowing SQL, and Git will keep track of who changed each rule and when.
- Changes to the mapping are business-rule changes and should be reviewed, not edited quietly.

## Data
- The raw layer keeps source values as text because the raw file is the source of truth. All cleaning and typing happens in staging.
- After loading, the staging table showed 158,764 rows but only 99,552 distinct complaint_id values. This was due to the extract.py sending date_received_max = day + 1 and the API included the end date so each file held two days. I changed both download_day and get_source_count to use the same date for min and max. After re-running, total_rows and distinct_complaints were both 65,331, and each file held only its own date.

## Modeling
- The fact table grain is one consumer complaint, identified by complaint_id.
- v1.0 has three dimensions: dim_company, dim_date, dim_issue. Product, state and submitted_via stay as plain columns on the fact table to keep the first version small; more dimensions can be added later.
- dim_issue holds the fraud category and tier from the seed. It uses a left join so issues not in the seed stay in the table as "Not fraud-related".

Link to dashboard: https://public.tableau.com/app/profile/jessica.jones3149/viz/CFPBFraudComplaintInsights/Dashboard1