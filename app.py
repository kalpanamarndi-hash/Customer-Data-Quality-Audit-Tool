import os
import re
import sqlite3
import shutil
from datetime import datetime
from werkzeug.utils import secure_filename
import pandas as pd
from flask import Flask, render_template, request, send_file

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

DATABASE = "customers.db"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# --------------------------------------------------
# AUTOMATIC CUSTOMER COLUMN MAPPING
# --------------------------------------------------

def standardize_columns(df):

    column_mapping = {
        "customer_id": [
            "customer_id",
            "customer id",
            "id",
            "customer number"
        ],
        "name": [
            "name",
            "customer name",
            "full name",
            "fullname"
        ],
        "email": [
            "email",
            "email address",
            "customer email",
            "e-mail"
        ],
        "phone": [
            "phone",
            "phone number",
            "mobile",
            "mobile number",
            "contact number"
        ],
        "status": [
            "status",
            "customer status",
            "account status"
        ],
        "registration_date": [
            "registration date",
            "registration_date",
            "registered date",
            "date registered",
            "signup date"
        ]
    }

    rename_columns = {}

    for original_column in df.columns:

        normalized = re.sub(
            r"[^a-z0-9]",
            "",
            str(original_column).lower()
        )

        for standard_name, aliases in column_mapping.items():

            normalized_aliases = [
                re.sub(r"[^a-z0-9]", "", alias.lower())
                for alias in aliases
            ]

            if normalized in normalized_aliases:
                rename_columns[original_column] = standard_name
                break

    return df.rename(columns=rename_columns)


# --------------------------------------------------
# DATABASE SETUP
# --------------------------------------------------

def create_database():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT,
            name TEXT,
            email TEXT,
            phone TEXT,
            status TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            total_records INTEGER,
            quality_score REAL,
            audit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            total_records INTEGER,
            quality_score REAL,
            audit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            audit_id INTEGER,
            row_reference INTEGER,
            field_name TEXT,
            issue_code TEXT,
            issue_description TEXT
        )
    """)

    # Add new columns safely to an existing customers table
    columns = [
        row[1] for row in
        conn.execute("PRAGMA table_info(customers)").fetchall()
    ]

    if "registration_date" not in columns:
        conn.execute(
            "ALTER TABLE customers ADD COLUMN registration_date TEXT"
        )

    if "audit_id" not in columns:
        conn.execute(
            "ALTER TABLE customers ADD COLUMN audit_id INTEGER"
        )

    conn.commit()
    conn.close()


create_database()


# --------------------------------------------------
# DOWNLOAD CLEANED CSV
# --------------------------------------------------

@app.route("/download")
def download_cleaned_file():
    filepath = os.path.join(
        UPLOAD_FOLDER,
        "cleaned_customers.csv"
    )

    if not os.path.exists(filepath):
        return "No cleaned file available yet."

    return send_file(
        filepath,
        as_attachment=True,
        download_name="cleaned_customers.csv"
    )

# --------------------------------------------------
# APPROVE CORRECTED COPY
# --------------------------------------------------

@app.route("/approve-corrections", methods=["POST"])
def approve_corrections():

    cleaned_filepath = os.path.join(
        UPLOAD_FOLDER,
        "cleaned_customers.csv"
    )

    approved_filepath = os.path.join(
        UPLOAD_FOLDER,
        "approved_customers.csv"
    )

    if not os.path.exists(cleaned_filepath):
        return "No proposed corrected copy available. Please upload a file first."

    shutil.copy2(cleaned_filepath, approved_filepath)

    return send_file(
        approved_filepath,
        as_attachment=True,
        download_name="approved_customers.csv"
    )
@app.route("/download-issues")
def download_issues():
    filepath = os.path.join(
        UPLOAD_FOLDER,
        "audit_issues.csv"
    )

    if not os.path.exists(filepath):
        return "No issue report available yet."

    return send_file(
        filepath,
        as_attachment=True,
        download_name="audit_issues.csv"
    )


# --------------------------------------------------
# DOWNLOAD DUPLICATE REPORT
# --------------------------------------------------

@app.route("/download-duplicates")
def download_duplicates():
    filepath = os.path.join(
        UPLOAD_FOLDER,
        "duplicate_review.csv"
    )

    if not os.path.exists(filepath):
        return "No duplicate report available yet."

    return send_file(
        filepath,
        as_attachment=True,
        download_name="duplicate_review.csv"
    )
@app.route("/download-missing-fields")
def download_missing_fields():
    filepath = os.path.join(UPLOAD_FOLDER, "missing_fields.csv")
    if not os.path.exists(filepath):
        return "Report not available yet."
    return send_file(filepath, as_attachment=True, download_name="missing_fields.csv")


@app.route("/download-invalid-email")
def download_invalid_email():
    filepath = os.path.join(UPLOAD_FOLDER, "invalid_email.csv")
    if not os.path.exists(filepath):
        return "Report not available yet."
    return send_file(filepath, as_attachment=True, download_name="invalid_email.csv")


@app.route("/download-invalid-phone")
def download_invalid_phone():
    filepath = os.path.join(UPLOAD_FOLDER, "invalid_phone.csv")
    if not os.path.exists(filepath):
        return "Report not available yet."
    return send_file(filepath, as_attachment=True, download_name="invalid_phone.csv")


@app.route("/download-invalid-date-status")
def download_invalid_date_status():
    filepath = os.path.join(UPLOAD_FOLDER, "invalid_date_status.csv")
    if not os.path.exists(filepath):
        return "Report not available yet."
    return send_file(filepath, as_attachment=True, download_name="invalid_date_status.csv")


# --------------------------------------------------
# MAIN PAGE AND FILE AUDIT
# --------------------------------------------------

@app.route("/", methods=["GET", "POST"])
def home():

    message = ""
    records = []
    row_issues = []
    proposed_records = []
    duplicate_rows = []
    total_records = 0

    missing_emails = 0
    invalid_emails = 0
    invalid_phones = 0
    missing_names = 0
    missing_customer_ids = 0
    invalid_statuses = 0
    missing_statuses = 0
    missing_phones = 0
    invalid_dates = 0
    duplicate_records = 0
    invalid_records = 0
    valid_records = 0
    incomplete_records = 0
    quality_score = 0

    if request.method == "POST":

        file = request.files.get("file")

        if not file or file.filename == "":
            message = "Please select a file."

        elif not file.filename.lower().endswith((".csv", ".json")):
            message = "Please upload a CSV or JSON file."

        else:
            original_filename = secure_filename(file.filename)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

            saved_filename = timestamp + "_" + original_filename

            filepath = os.path.join(
                UPLOAD_FOLDER,
                saved_filename
            )

            file.save(filepath)

            try:

                # Read uploaded file
                if original_filename.lower().endswith(".csv"):
                    df = pd.read_csv(
                        filepath,
                        dtype=str,
        keep_default_na=False
                           )
                else:
                   df = pd.read_json(filepath)
                # Standardize uploaded column names
                df = standardize_columns(df)

                # Convert customer columns to text safely
                for column in ["customer_id", "phone"]:

                    if column in df.columns:

                       df[column] = df[column].apply(
                           lambda value: (
                               pd.NA if pd.isna(value)
                               else str(int(value))
                               if isinstance(value, (int, float))
                               and float(value).is_integer()
                               else str(value).strip()
                           )
                        ).astype("string")


                for column in [
                    "name",
                    "email",
                    "status",
                    "registration_date"
                ]:

                     if column in df.columns:
                         df[column] = df[column].astype("string")

                total_records = len(df)

                # Initialize validation masks
                missing_email_mask = pd.Series(False, index=df.index)
                missing_name_mask = pd.Series(False, index=df.index)
                missing_phone_mask = pd.Series(False, index=df.index)
                missing_id_mask = pd.Series(False, index=df.index)
                missing_status_mask = pd.Series(False, index=df.index)
                invalid_email_mask = pd.Series(False, index=df.index)
                invalid_phone_mask = pd.Series(False, index=df.index)
                invalid_status_mask = pd.Series(False, index=df.index)
                invalid_date_mask = pd.Series(False, index=df.index)

                # Check missing and invalid emails
                if "email" in df.columns:
                    emails = (
                        df["email"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                    )

                    missing_email_mask = emails.eq("")

                    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"

                    invalid_email_mask = (
                        ~emails.str.fullmatch(email_pattern, na=False)
                        & ~missing_email_mask
                    )
                else:
                    missing_email_mask[:] = True

                missing_emails = int(missing_email_mask.sum())
                invalid_emails = int(invalid_email_mask.sum())

                # Check missing names
                if "name" in df.columns:
                    names = (
                        df["name"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                    )

                    missing_name_mask = names.eq("")
                else:
                    missing_name_mask[:] = True

                missing_names = int(missing_name_mask.sum())

                # Check missing customer IDs
                if "customer_id" in df.columns:
                    ids = (
                        df["customer_id"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                    )

                    missing_id_mask = ids.eq("")
                else:
                    missing_id_mask[:] = True

                missing_customer_ids = int(missing_id_mask.sum())

                # Check missing and invalid phones
                if "phone" in df.columns:
                    phones = (
                        df["phone"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                    )

                    missing_phone_mask = phones.eq("")

                    phone_pattern = r"^\d{10}$"

                    invalid_phone_mask = (
                        ~phones.str.fullmatch(phone_pattern, na=False)
                        & ~missing_phone_mask
                    )
                else:
                    missing_phone_mask[:] = True

                missing_phones = int(missing_phone_mask.sum())
                invalid_phones = int(invalid_phone_mask.sum())

                # Check missing and invalid statuses
                if "status" in df.columns:
                    statuses = (
                        df["status"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                        .str.title()
                    )

                    missing_status_mask = statuses.eq("")

                    allowed_statuses = ["Active", "Inactive"]

                    invalid_status_mask = (
                        ~statuses.isin(allowed_statuses)
                        & ~missing_status_mask
                    )
                else:
                    missing_status_mask[:] = True

                missing_statuses = int(missing_status_mask.sum())
                invalid_statuses = int(invalid_status_mask.sum())

                # Check registration dates
                if "registration_date" in df.columns:
                    dates = (
                        df["registration_date"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                    )

                    invalid_date_mask = (
                        dates.ne("")
                        & pd.to_datetime(
                            dates,
                            format="%Y-%m-%d",
                            errors="coerce"
                        ).isna()
                    )

                invalid_dates = int(invalid_date_mask.sum())

                # --------------------------------------------------
                # ------------------------------------------
                # DUPLICATE EMAIL AND PHONE CHECKS
                # ------------------------------------------

                # Initialize duplicate masks
                duplicate_email = pd.Series(False, index=df.index)
                duplicate_phone = pd.Series(False, index=df.index)

                duplicate_email_all = pd.Series(False, index=df.index)
                duplicate_phone_all = pd.Series(False, index=df.index)

                # Check duplicate emails independently
                if "email" in df.columns:
                    email_values = (
                        df["email"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                        .str.lower()
                    )

                    duplicate_email = (
                        email_values.ne("")
                        & email_values.duplicated(keep="first")
                    )

                    duplicate_email_all = (
                        email_values.ne("")
                        & email_values.duplicated(keep=False)
                    )

                # Check duplicate phones independently
                if "phone" in df.columns:
                    phone_values = (
                        df["phone"]
                        .fillna("")
                        .astype(str)
                        .str.strip()
                    )

                    duplicate_phone = (
                        phone_values.ne("")
                        & phone_values.duplicated(keep="first")
                    )

                    duplicate_phone_all = (
                        phone_values.ne("")
                        & phone_values.duplicated(keep=False)
                    )

                # Count duplicate records
                duplicate_mask = duplicate_email | duplicate_phone

                # Include all matching rows in duplicate review
                duplicate_review_mask = (
                    duplicate_email_all | duplicate_phone_all
                )

                duplicate_records = int(duplicate_mask.sum())

                # Calculate unique invalid records and quality score
                invalid_record_mask = (
                    missing_email_mask
                    | missing_name_mask
                    | missing_phone_mask
                    | missing_id_mask
                    | missing_status_mask
                    | invalid_email_mask
                    | invalid_phone_mask
                    | invalid_status_mask
                    | invalid_date_mask
                    | duplicate_mask
                )

                invalid_records = int(invalid_record_mask.sum())
                incomplete_records = int(
    (
        missing_name_mask
        | missing_id_mask
        | missing_email_mask
        | missing_phone_mask
        | missing_status_mask
    ).sum()
)

                valid_records = total_records - invalid_records

                if total_records > 0:
                   quality_score = round(
                       ((total_records - invalid_records)
                                 / total_records) * 100,
                                 2
                   )

                # Generate row-level issues
                issue_export_rows = []

                for position, (index, row) in enumerate(df.iterrows()):

                    issues = []

                    checks = [
                        (missing_name_mask.iloc[position],
                         "name", "MISSING_NAME", "Missing name"),

                        (missing_id_mask.iloc[position],
                         "customer_id", "MISSING_CUSTOMER_ID",
                         "Missing customer ID"),

                        (missing_email_mask.iloc[position],
                         "email", "MISSING_EMAIL", "Missing email"),

                        (invalid_email_mask.iloc[position],
                         "email", "INVALID_EMAIL", "Invalid email"),

                        (missing_phone_mask.iloc[position],
                         "phone", "MISSING_PHONE", "Missing phone"),

                        (invalid_phone_mask.iloc[position],
                         "phone", "INVALID_PHONE", "Invalid phone"),
                        (missing_status_mask.iloc[position],
                         "status", "MISSING_STATUS", "Missing status"),
                        (invalid_status_mask.iloc[position],
                         "status", "INVALID_STATUS", "Invalid status"),

                        (invalid_date_mask.iloc[position],
                         "registration_date", "INVALID_DATE",
                         "Invalid registration date"),

                        (duplicate_mask.iloc[position],
                         "email/phone", "DUPLICATE_RECORD",
                         "Duplicate record")
                    ]

                    for failed, field, code, description in checks:
                        if failed:
                            issues.append(description)

                            issue_export_rows.append({
                                "row_reference": position + 1,
                                "field_name": field,
                                "issue_code": code,
                                "issue_description": description
                            })

                    if issues:
                        row_issues.append({
                            "row": position + 1,
                            "name": row.get("name", ""),
                            "issues": issues
                        })

                    # Duplicate review list
                    if duplicate_review_mask.iloc[position]:
                        duplicate_rows.append({
                            "row": position + 1,
                            "name": row.get("name", ""),
                            "email": row.get("email", ""),
                            "phone": row.get("phone", "")
                        })
# Save duplicate review report
                duplicate_filepath = os.path.join(
                    UPLOAD_FOLDER,
                    "duplicate_review.csv"
                )

                pd.DataFrame(
                    duplicate_rows,
                    columns=["row", "name", "email", "phone"]
                ).to_csv(
                    duplicate_filepath,
                    index=False
                )
                # Prepare original data preview
                records = df.fillna("").to_dict(orient="records")

                # Save cleaned copy separately
                cleaned_df = df.copy()
                if "phone" in cleaned_df.columns:
                     cleaned_df["phone"] = cleaned_df["phone"].astype("string")

                for column in cleaned_df.columns:
                    if cleaned_df[column].dtype == "string":
                        cleaned_df[column] = (
                            cleaned_df[column]
                            .fillna("")
                            .str.strip()
                        )

                # Standardize email addresses
                if "email" in cleaned_df.columns:
                    cleaned_df["email"] = (
                        cleaned_df["email"]
                        .astype("string")
                        .fillna("")
                        .str.strip()
                        .str.lower()
                    )

                # Standardize customer status
                if "status" in cleaned_df.columns:
                    cleaned_df["status"] = (
                        cleaned_df["status"]
                        .astype("string")
                        .fillna("")
                        .str.strip()
                        .str.title()
                    )

                if "status" in cleaned_df.columns:
                    cleaned_df["status"] = (
        cleaned_df["status"]
                        .astype("string")
                        .fillna("")
                        .str.strip()
                        .str.title()
                    )

                # Prepare proposed cleaned records for review
                proposed_records = (
                cleaned_df.fillna("").to_dict(orient="records")
)

                cleaned_filepath = os.path.join(
                    UPLOAD_FOLDER,
                    "cleaned_customers.csv"
                )

                cleaned_df.to_csv(
                    cleaned_filepath,
                    index=False
                )

                # Save issue report CSV
                issue_filepath = os.path.join(
                    UPLOAD_FOLDER,
                    "audit_issues.csv"
                )

                pd.DataFrame(
                    issue_export_rows,
                    columns=[
                        "row_reference",
                        "field_name",
                        "issue_code",
                        "issue_description"
                    ]
                ).to_csv(
                    issue_filepath,
                    index=False
                )
                # Generate separate issue reports
                def save_category_report(mask, filename, include_missing_details=False):
                    report_df = df.loc[mask].copy()

                    if "row_reference" in report_df.columns:
                        report_df.drop(columns=["row_reference"], inplace=True)

                    row_references = [
                        i + 1
                        for i, failed in enumerate(mask.tolist())
                        if failed
                    ]
                    report_df.insert(0, "row_reference", row_references)

                    if include_missing_details:
                        missing_details = []
                        for index in report_df.index:
                            fields = []
                            if missing_name_mask.loc[index]:
                                fields.append("name")
                            if missing_id_mask.loc[index]:
                                fields.append("customer_id")
                            if missing_email_mask.loc[index]:
                                fields.append("email")
                            if missing_phone_mask.loc[index]:
                                fields.append("phone")
                            if missing_status_mask.loc[index]:
                                fields.append("status")
                            missing_details.append(", ".join(fields))

                        report_df.insert(1, "missing_fields", missing_details)

                    report_df.to_csv(
                        os.path.join(UPLOAD_FOLDER, filename),
                        index=False
                    )
                save_category_report(
    missing_name_mask | missing_id_mask |
    missing_email_mask | missing_phone_mask |
    missing_status_mask,
    "missing_fields.csv",
    include_missing_details=True
)
                save_category_report(
                    invalid_date_mask | invalid_status_mask | missing_status_mask,
                    "invalid_date_status.csv"
                )
                save_category_report(
                    invalid_email_mask,
                    "invalid_email.csv"
                )

                save_category_report(
                    invalid_phone_mask,
                    "invalid_phone.csv"
                )
                

                # Save audit information in SQLite
                conn = sqlite3.connect(DATABASE)

                cursor = conn.execute(
                    """
                    INSERT INTO audit_runs
                    (filename, total_records, quality_score)
                    VALUES (?, ?, ?)
                    """,
                    (
                        original_filename,
                        total_records,
                        quality_score
                    )
                )

                audit_id = cursor.lastrowid

                # Save each individual issue
                for issue in issue_export_rows:
                    conn.execute(
                        """
                        INSERT INTO audit_issues
                        (audit_id, row_reference, field_name,
                         issue_code, issue_description)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            audit_id,
                            issue["row_reference"],
                            issue["field_name"],
                            issue["issue_code"],
                            issue["issue_description"]
                        )
                    )

                # Append customers instead of deleting old records
                db_df = df.reindex(columns=[
                    "customer_id",
                    "name",
                    "email",
                    "phone",
                    "status",
                    "registration_date"
                ])

                db_df = db_df.astype(object).where(
                    pd.notna(db_df),
                    None
                )

                for values in db_df.values.tolist():
                    conn.execute(
                        """
                        INSERT INTO customers
                        (customer_id, name, email, phone, status,
                         registration_date, audit_id)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        values + [audit_id]
                    )

                # Keep existing audit history working
                conn.execute(
                    """
                    INSERT INTO audit_history
                    (filename, total_records, quality_score)
                    VALUES (?, ?, ?)
                    """,
                    (
                        original_filename,
                        total_records,
                        quality_score
                    )
                )

                conn.commit()
                conn.close()

                message = "File audited successfully!"

            except pd.errors.EmptyDataError:
                   message = "The uploaded CSV file is empty."

            except Exception as error:
                    message = f"Could not read file: {error}"

    # Fetch audit history
    conn = sqlite3.connect(DATABASE)

    history = conn.execute(
        """
        SELECT * FROM audit_history
        ORDER BY id DESC
        """
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        history=history,
        row_issues=row_issues,
        duplicate_rows=duplicate_rows,
        message=message,
        records=records,
        proposed_records=proposed_records,
        total_records=total_records,
        missing_emails=missing_emails,
        invalid_emails=invalid_emails,
        invalid_phones=invalid_phones,
        missing_names=missing_names,
        missing_customer_ids=missing_customer_ids,
        invalid_statuses=invalid_statuses,
        missing_phones=missing_phones,
        invalid_dates=invalid_dates,
        duplicate_records=duplicate_records,
        invalid_records=invalid_records,
        valid_records=valid_records,
        incomplete_records=incomplete_records,
        quality_score=quality_score
    )

# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)