Project 20 – Customer Data Quality Audit Tool

1. Project Description

The Customer Data Quality Audit Tool is a Python-based web application developed using Flask. It helps users upload customer data in CSV and JSON formats, identify data quality problems, validate records and generate audit reports.

The application identifies missing, invalid, duplicate and inconsistent customer information while preserving the original uploaded files.

2. Project Objective

The objective is to improve customer data quality by detecting errors, displaying row-level issues, calculating a data quality score and generating downloadable reports.

3. Features

- Data quality scorecard showing valid, invalid, incomplete records, and quality percentage.
- Upload customer data in CSV and JSON formats.
- Preview uploaded customer records.
- Detect missing required fields.
- Validate email addresses using regular expressions.
- Validate phone numbers.
- Validate registration dates.
- Validate customer status values.
- Identify duplicate customer records.
- Normalize unnecessary spaces and letter casing in the generated copy.
- Display row-level issues with issue codes and descriptions.
- Calculate a data quality score.
- Store audit history using SQLite.
- Download cleaned CSV files.
- Download issue-level CSV reports.
- Display duplicate records and audit results.
- Preserve original uploaded files.

4. Technologies Used

- Python
- Flask
- Pandas
- SQLite
- HTML
- CSS

5. Project Structure

Customer_Data_Quality_Audit_Tool/
│
├── app.py
├── customers.db
├── customers_backup.db
├── requirements.txt
├── README.md
├── sample_customers.csv
├── sample_customers.json
│
├── templates/
│   └── index.html
│
└── uploads/
    ├── cleaned_customers.csv
    └── audit_issues.csv

6. Database Structure

The application uses SQLite for audit storage.

Main tables:

- customers – Stores customer records.
- audit_runs – Stores audit execution details and summary.
- audit_issues – Stores row-level data quality issues.
- audit_history – Stores audit history information.

7. Issue Identification

The application identifies issues such as:

- MISSING_EMAIL
- INVALID_EMAIL
- INVALID_PHONE
- INVALID_STATUS
- INVALID_DATE
- DUPLICATE_RECORD

Each issue includes a row reference, field name, issue code and description.

8. Installation

1. Install Python.
2. Open the project folder in VS Code.
3. Create a virtual environment:

python -m venv .venv

4. Activate the virtual environment in PowerShell:

.venv\Scripts\Activate.ps1

5. Install dependencies:

pip install -r requirements.txt

9. Run the Application

Run the following command:

python app.py

Open the application in your browser:

http://127.0.0.1:5000

10. Testing

The application has been tested with:

- CSV file upload.
- JSON file upload.
- Empty CSV file.
- Missing required columns.
- Invalid email addresses.
- Invalid phone numbers.
- Duplicate customer records.
- Invalid registration dates.
- Invalid customer statuses.
- Data normalization.
- Issue report export.
- Original uploaded file preservation.
- Audit history.

A separate test document will contain the expected and actual results.

11. Data Preservation

Original uploaded files are retained in the uploads folder. The application generates separate output files for cleaned data and identified issues.

Original uploaded records are not silently deleted or overwritten.

12. Project Information

- Project ID: Project 20
- Project Title: Customer Data Quality Audit Tool
- Project Type: Individual Python Project
- Batch: 6:00 PM – 7:30 PM
- Development Language: Python
13. Project Links

- Live Application: https://customer-data-quality-audit-tool.onrender.com
- GitHub Repository: https://github.com/kalpanamarndi-hash/Customer-Data-Quality-Audit-Tool
- Demo Video: https://drive.google.com/file/d/1jyqtO7JtjM54eF8i_zLziU_OFhW8eXft/view?usp=sharing

Deployment Information

The application is publicly accessible through the Render deployment link. No separate admin login is displayed on the public application page.
