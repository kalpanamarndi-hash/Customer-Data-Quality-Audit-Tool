Project 20 – Customer Data Quality Audit Tool

1. Database Information

- Database Name: customers.db
- Database Type: SQLite

2. Database Tables

Table 1: customers

Column| Data Type
customer_id| TEXT
name| TEXT
email| TEXT
phone| TEXT
status| TEXT
registration_date| TEXT
audit_id| INTEGER

Purpose: Stores customer records uploaded for auditing, along with their associated audit ID.

Table 2: audit_history

Column| Data Type
id| INTEGER
filename| TEXT
total_records| INTEGER
quality_score| REAL
audit_date| TIMESTAMP

Purpose: Stores audit history and summary information.

Table 3: audit_runs

Column| Data Type
id| INTEGER
filename| TEXT
total_records| INTEGER
quality_score| REAL
audit_date| TIMESTAMP

Purpose: Stores individual audit execution details and results.

Table 4: audit_issues

Column| Data Type
id| INTEGER
audit_id| INTEGER
row_reference| TEXT
field_name| TEXT
issue_code| TEXT
issue_description| TEXT

Purpose: Stores individual data quality issues identified during an audit.

SQLite System Table: sqlite_sequence

SQLite system-managed table used to maintain automatic integer ID sequences for tables using AUTOINCREMENT.

3. Database Relationships

- audit_runs.id is associated with audit_issues.audit_id.
- audit_runs.id is associated with customers.audit_id.
- audit_history stores audit summary information separately.

4. ER Diagram

erDiagram
    AUDIT_RUNS ||--o{ AUDIT_ISSUES : identifies
    AUDIT_RUNS ||--o{ CUSTOMERS : stores

    AUDIT_RUNS {
        INTEGER id
        TEXT filename
        INTEGER total_records
        REAL quality_score
        TIMESTAMP audit_date
    }

    AUDIT_ISSUES {
        INTEGER id
        INTEGER audit_id
        TEXT row_reference
        TEXT field_name
        TEXT issue_code
        TEXT issue_description
    }

    CUSTOMERS {
        TEXT customer_id
        TEXT name
        TEXT email
        TEXT phone
        TEXT status
        TEXT registration_date
        INTEGER audit_id
    }

    AUDIT_HISTORY {
        INTEGER id
        TEXT filename
        INTEGER total_records
        REAL quality_score
        TIMESTAMP audit_date
    }

5. Database Verification

The database connection and tables were verified using Python and SQLite.

Verified tables:

- customers
- audit_history
- audit_runs
- audit_issues

The database was tested for storing customer records, audit runs and issue-level audit results.

6. Conclusion

SQLite is used to maintain customer records, audit history, audit execution details and identified data quality issues.