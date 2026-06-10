import pandas as pd
import requests
from bs4 import BeautifulSoup
import time

headers = {
    "User-Agent": "Mozilla/5.0"
}

CITY_URLS = {
    "New York": "https://www.privateschoolreview.com/new-york/new-york",
    "Boston": "https://www.privateschoolreview.com/massachusetts/boston",
    "Chicago": "https://www.privateschoolreview.com/illinois/chicago",
    "Los Angeles": "https://www.privateschoolreview.com/california/los-angeles",
    "San Francisco": "https://www.privateschoolreview.com/california/san-francisco"
}

for city, url in CITY_URLS.items():

    print(f"\nProcessing {city}")

    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    if response.status_code != 200:
        print(f"Failed: {city}")
        continue

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    schools = []

    for a in soup.find_all("a", href=True):

        href = a["href"]

        if "-profile" in href:

            school_name = a.get_text(
                strip=True
            )

            if len(school_name) <= 2:
                continue

            if "(closed" in school_name.lower():
                continue

            schools.append({
                "School": school_name,
                "City": city,
                "Category": "Private Schools",
                "Profile_URL": href
            })

    df = pd.DataFrame(schools)

    df = df.drop_duplicates(
        subset=["School"]
    )

    filename = (
        "schools_"
        + city.lower()
            .replace(" ", "_")
        + ".csv"
    )

    df.to_csv(
        filename,
        index=False
    )

    print(
        f"Saved {filename}"
    )

    print(
        f"Schools Found: {len(df)}"
    )

    time.sleep(2)

print("\nDone.")