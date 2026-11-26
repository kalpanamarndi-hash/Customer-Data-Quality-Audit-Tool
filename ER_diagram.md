ENTITY RELATIONSHIP DIAGRAM
Project 20 – Customer Data Quality Audit Tool

1. CUSTOMERS
-------------------------
customer_id (TEXT)
name (TEXT)
email (TEXT)
phone (TEXT)
status (TEXT)
registration_date (TEXT)
audit_id (INTEGER)

2. AUDIT_RUNS
-------------------------
id (INTEGER)
filename (TEXT)
total_records (INTEGER)
quality_score (REAL)
audit_date (TIMESTAMP)

3. AUDIT_ISSUES
-------------------------
id (INTEGER)
audit_id (INTEGER)
row_reference (INTEGER)
field_name (TEXT)
issue_code (TEXT)
issue_description (TEXT)

4. AUDIT_HISTORY
-------------------------
id (INTEGER)
filename (TEXT)
total_records (INTEGER)
quality_score (REAL)
audit_date (TIMESTAMP)

RELATIONSHIPS
-------------------------
- One audit run can have multiple issue records.
- audit_id is used to associate issues with an audit run.
- customers may also contain an audit_id.
- No direct foreign-key constraints are currently defined.

DATABASE: SQLite