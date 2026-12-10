## Decisions
- Download one day at a time because: a one-week export came back unusable (probably size but not confirmed), and one day is a small unit that can be retried and counted on its own.
- Raw table keeps all 15 source columns as text using snake_case names, plus three additional metadata columns: source_file, source_day, and loaded_at.

## Load decisions
- Every column is read as a text using dtype=str so raw stays authentic to the source.
- Each file is loaded with delete then insert inside one transaction to prevent duplicates. 
- Each load writes a row to audit.load_log (failed loads are not logged as yet, planned for #14).

## Fraud category mapping
- Decided to create tiers because when reviewing the data one sub issue "Information belongs to someone else" was about 35% of the sample so it was easier to sort them into tiers since the definition changes the numbers. 
- Tier 1 is the headline number because it's the clearest signal: the complaint itself says fraud or unauthorized activity. Tiers 2 and 3 are shown separately.
- "Information belongs to someone else" is Tier 3 only because it can mean identity theft, but it can also be mixed-up credit files or errors.
- Disputed-charge handling (534 complaints) is excluded because this is related to how the company handled the complaint and doesn't clarify what the fraud charge was. 
- The mapping lives in a CSV seed (`dbt_project/seeds/fraud_category_map.csv`) rather than a SQL CASE statement. This separates business logic from code and makes updates safer and cleaner. This also allows anyone to read or review the CSV without knowing SQL, and Git will track keep track of who changed each rule and when.
- Changes to the mapping are business-rule changes and should be reviewed, not edited quietly.

## Data
- The raw layer keeps source values as text because the raw file is the source of truth. All cleaning and typing happens in staging.
- Loads are delete-then-insert per file inside one transaction to make sure all rows are loaded correctly and not load incompletely due to a crash.