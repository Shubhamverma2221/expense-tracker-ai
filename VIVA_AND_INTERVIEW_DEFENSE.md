# Project explanation and interview preparation

Use these notes to understand and demonstrate the current implementation. Adapt the wording to your own contribution and experience; do not claim to have built, deployed, or tested something you have not personally done.

## Short explanation

“Expense Tracker AI is a Python and Django application for recording expenses and summarizing spending. It stores each user's expenses in SQLite and provides a dashboard and authenticated REST API. It also imports a CSV: Python reads each row, validates its fields, and loads all rows in one transaction only if the whole file is valid. The summary groups expenses by category and month using Django database queries. AI is in the project name; the current version does not use an AI model.”

## Demonstration

1. Start the application using the README instructions and register an account.
2. Add expenses in different categories, then show the totals and category summaries.
3. Import the sample CSV from the README and show the updated totals.
4. Change one amount to a negative number and import again: explain the row-level error and that none of that file's rows is saved.
5. Show `/api/summary/` while signed in and explain how date filtering and grouped totals work.

## Data engineering discussion

- **ETL:** CSV is the source. Python's CSV reader extracts rows; serializer validation checks and converts fields; validated expenses are loaded into the database inside an atomic transaction. The input is structured CSV; the project does not currently ingest JSON files.
- **Data quality:** Required columns, file size, row count, encoding, dates and positive amounts are checked. A bad row rejects the entire import. Repeat imports can create duplicates; there is no deduplication or quarantine store.
- **Data model:** Each expense is linked to a user and stores a date, description, category and decimal amount. Goals and recurring records are separate models. The category is stored as text rather than a separate normalized category table.
- **Queries and reporting:** The ORM generates SQL for filtering and aggregations, including sums by category and month. A user/date index supports common user/date lookups; actual performance should be measured with a query plan and representative data before making speed claims.
- **Integrity and isolation:** Authentication is required. Queries filter by the signed-in user, and the owner is assigned server-side. Decimal fields avoid the typical binary floating-point representation issue for money. The import transaction helps avoid partially saved batches.
- **Testing:** The test suite checks authentication, account isolation, summary filtering and aggregation, and valid/invalid CSV imports. Run it locally with `python manage.py test` and report the actual result.

## Common questions

**Why Django and SQLite?** Django provides authentication, validation, the ORM and a web framework in Python. SQLite is simple for a local demonstration. A production database would need a deployment-specific choice, operations and testing.

**Where is SQL?** The application uses Django ORM operations that generate SQL against SQLite. Be ready to explain grouping, filtering, joins and indexes separately; do not imply that the application contains complex handwritten SQL queries if it does not.

**Does it use PySpark or cloud services?** No. These are relevant to the role, but are not implemented here. Explain how you would learn or add them rather than claiming experience you do not have.

**What would you improve?** Add an import identity and duplicate policy, record rejected rows, support JSON ingestion, investigate query plans on representative data, and consider a production database and a scalable pipeline if the workload warrants them. These are proposals, not current features.

**Is it AI?** The name includes AI, but this version does not implement machine learning or call an AI service.

For group discussion, use the project as a concrete example of balancing data quality, privacy and useful reporting. Explain a problem, the validation or design choice, its limitation, and how you would verify an improvement. The job also expects Python and SQL problem solving, so practice those independently of this project.
