Project 20 – Customer Data Quality Audit Tool

Testing Documentation

1. Testing Objective

The objective of testing is to verify that the Customer Data Quality Audit Tool correctly uploads customer data, identifies data quality issues, stores audit results and generates downloadable reports.

2. Test Scenarios

No.| Test Scenario| Expected Result| Actual Result| Status
1| Valid CSV upload| CSV uploads and is audited| Upload successful| Passed
2| Valid JSON upload| JSON records are processed| 3 records processed successfully| Passed
3| Empty CSV upload| Display an empty-file error| Empty CSV message displayed| Passed
4| Missing required columns| Identify missing fields| Missing emails and phones detected| Passed
5| Invalid email| Identify invalid email format| INVALID_EMAIL detected| Passed
6| Invalid phone| Identify invalid phone format| INVALID_PHONE detected| Passed
7| Duplicate records| Identify duplicate records| DUPLICATE_RECORD detected| Passed
8| Invalid registration date| Identify invalid date| INVALID_DATE detected| Passed
9| Invalid status| Identify invalid status value| INVALID_STATUS detected| Passed
10| Text normalization| Normalize spaces and letter casing in output| Checked in cleaned CSV| Passed
11| Issue code generation| Generate issue codes and descriptions| Issue codes displayed in report| Passed
12| Issue report export| Download issue-level CSV| Download successful| Passed
13| Cleaned CSV export| Download cleaned CSV| Download successful| Passed
14| Original data preservation| Preserve original uploaded file| Original file found in uploads folder| Passed
15| Audit history| Store successful audit records| Multiple uploads displayed| Passed
16| Corrected copy approval| Download approved corrected copy| approved_customers.csv downloaded successfully from Render| Passed
17| Data quality score calculation| Calculate score based on valid and invalid records| CSV: 40%, JSON: 66.67%| Passed
18| Seven report exports| Download all seven audit reports| All seven reports downloaded successfully| Passed
3. Test Files Used

- sample_customers.csv
- sample_customers.json
- empty_test.csv
- missing_columns.csv

4. Testing Summary

The application was tested using both CSV and JSON files.

The tests covered data validation, duplicate detection, text normalization, issue reporting, and data export.

All seven download options were successfully tested with both CSV and JSON files:

- Cleaned Customers CSV
- Issues Report
- Duplicate Report
- Missing Fields Report
- Invalid Email Report
- Invalid Phone Report
- Invalid Date and Status Report

CSV Test Results:

- Valid Records: 2
- Invalid Records: 3
- Duplicate Records: 1
- Quality Score: 40%

JSON Test Results:

- Valid Records: 2
- Invalid Records: 1
- Duplicate Records: 0
- Quality Score: 66.67%

5. Conclusion

The Customer Data Quality Audit Tool successfully performs the tested customer data auditing operations using CSV and JSON files.

The application successfully supports file uploads, data validation, audit results, and all seven report download options.

The project is ready for final review and submission.
