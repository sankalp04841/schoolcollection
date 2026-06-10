# School Data Collection


## Project Structure

├── discover.py
├── enrich.py
├── requirements.txt
│
├── schools_new_york.csv
├── schools_boston.csv
├── schools_chicago.csv
├── schools_los_angeles.csv
├── schools_san_francisco.csv
│
├── schools_output.xlsx
├── missing_data_report.xlsx
└── closed_schools.xlsx


## Installation

Clone the repository:

```bash
git clone https://github.com/sankalp04841/schoolcollection.git
cd schoolcollection
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Generate School Lists

```bash
python discover.py
```

This generates city-specific school CSV files.

### Step 2: Enrich School Data

```bash
python enrich.py
```

This collects:

* School Website
* Description
* Verification Status
* Address
* Phone Number

## Output Files

### schools_output.xlsx

Contains enriched school information with separate sheets for each city.

Columns:

* School
* City
* Category
* Website
* Description
* Verification_Status
* Address
* Phone

### missing_data_report.xlsx

Contains schools where one or more fields could not be extracted.

Columns:

* School
* City
* Profile_URL
* Missing_Fields
* Reason

### closed_schools.xlsx

Contains schools identified as closed.

Columns:

* School
* City
* Reason

## Data Sources

* PrivateSchoolReview
* School profile pages
* Publicly available school information

## Technologies Used

* Python
* Pandas
* Requests
* BeautifulSoup4
* OpenPyXL

## Notes

* Closed schools are excluded from the final dataset.
* Missing fields are tracked separately for quality assurance.
* Duplicate records are removed before report generation.
* Processing includes basic validation and error handling.
