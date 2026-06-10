import pandas as pd
import requests
from bs4 import BeautifulSoup
import time
import glob

BASE_URL = "https://www.privateschoolreview.com"

headers = {
    "User-Agent": "Mozilla/5.0"
}

files = [
    f for f in glob.glob("schools_*.csv")
    if "output" not in f
]

city_results = {}
city_missing = {}
city_closed = {}

for file in files:

    print(f"\n{'=' * 50}")
    print(f"Processing File: {file}")
    print(f"{'=' * 50}")

    schools = pd.read_csv(file)

    records = []
    missing_records = []
    closed_schools = []

    for _, row in schools.iterrows():

        school = str(row["School"]).strip()
        city = str(row["City"]).strip()
        category = str(row["Category"]).strip()
        profile_url = str(row["Profile_URL"]).strip()

        if "(closed" in school.lower():
            closed_schools.append({
                "School": school,
                "City": city,
                "Reason": "Closed school in title"
            })
            continue

        if not profile_url.startswith("http"):
            profile_url = BASE_URL + profile_url

        print(f"Processing: {school}")

        try:

            response = requests.get(
                profile_url,
                headers=headers,
                timeout=30
            )

            if response.status_code != 200:
                missing_records.append({
                    "School": school,
                    "City": city,
                    "Profile_URL": profile_url,
                    "Missing_Fields": "ALL",
                    "Reason": f"HTTP {response.status_code}"
                })
                continue

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            page_text = soup.get_text(" ", strip=True).lower()

            if "school closed" in page_text:
                closed_schools.append({
                    "School": school,
                    "City": city,
                    "Reason": "Profile indicates school closed"
                })
                continue

            if "permanently closed" in page_text:
                closed_schools.append({
                    "School": school,
                    "City": city,
                    "Reason": "Profile indicates permanently closed"
                })
                continue

            website = ""
            website_tag = soup.select_one("#cr-school-website")

            if website_tag:
                website = website_tag.get("href", "").strip()

            phone = ""
            phone_tag = soup.select_one(".card-tel a")

            if phone_tag:
                phone = phone_tag.get_text(strip=True)

            address = ""
            address_tag = soup.select_one(".card-address .cr_content_wrapper")

            if address_tag:
                address = ", ".join(address_tag.stripped_strings)

            description = ""
            notes = soup.select_one("#school-notes-wrapper")

            if notes:
                description = " ".join(notes.stripped_strings)[:1500]

            if not description:
                meta = soup.find("meta", attrs={"name": "description"})
                if meta:
                    description = meta.get("content", "")

            verification_status = "Not Verified"

            verified = soup.find(
                string=lambda x: x and "Verified school update" in x
            )

            if verified:
                verification_status = "Verified"

            missing_fields = []

            if not website:
                missing_fields.append("Website")

            if not phone:
                missing_fields.append("Phone")

            if not address:
                missing_fields.append("Address")

            if not description:
                missing_fields.append("Description")

            if missing_fields:
                missing_records.append({
                    "School": school,
                    "City": city,
                    "Profile_URL": profile_url,
                    "Missing_Fields": ", ".join(missing_fields),
                    "Reason": "Field not found on profile page"
                })

            records.append({
                "School": school,
                "City": city,
                "Category": category,
                "Website": website,
                "Description": description,
                "Verification_Status": verification_status,
                "Address": address,
                "Phone": phone
            })

            print(f"✓ {school}")

        except Exception as e:

            print(f"Error processing {school}: {e}")

            missing_records.append({
                "School": school,
                "City": city,
                "Profile_URL": profile_url,
                "Missing_Fields": "ALL",
                "Reason": str(e)
            })

        time.sleep(0.5)

    city_df = pd.DataFrame(records)

    if not city_df.empty:
        city_df = city_df.drop_duplicates(
            subset=["School", "Address"]
        )

    city_name = schools.iloc[0]["City"]

    city_results[city_name] = city_df
    city_missing[city_name] = pd.DataFrame(missing_records)
    city_closed[city_name] = pd.DataFrame(closed_schools)

with pd.ExcelWriter("schools_output.xlsx", engine="openpyxl") as writer:
    for city_name, city_df in city_results.items():
        city_df.to_excel(writer, sheet_name=city_name[:31], index=False)

with pd.ExcelWriter("missing_data_report.xlsx", engine="openpyxl") as writer:
    for city_name, city_df in city_missing.items():
        city_df.to_excel(writer, sheet_name=city_name[:31], index=False)

with pd.ExcelWriter("closed_schools.xlsx", engine="openpyxl") as writer:
    for city_name, city_df in city_closed.items():
        city_df.to_excel(writer, sheet_name=city_name[:31], index=False)

print("\\nDONE!")
print("Generated:")
print("- schools_output.xlsx")
print("- missing_data_report.xlsx")
print("- closed_schools.xlsx")
