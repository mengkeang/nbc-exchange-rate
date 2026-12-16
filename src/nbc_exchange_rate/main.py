import csv
import sys
from datetime import date, timedelta
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

# ===========================================================================
# Setting variables for scrapping
BASE_URL = "https://nbc.gov.kh/en/statistics/exchange-rate?date={{ISO_DATE}}"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# ===========================================================================
# Output files for rate and last update date
BASE_FOLDER = Path(__file__).resolve().parent.parent
last_update_filepath = BASE_FOLDER / "last_update.txt"
nbc_rates_filepath = BASE_FOLDER / "nbc_rates.csv"


def get_last_update_date(filepath: Path) -> date:
    # if file not exist or empty file, return yesterday date.
    #   so that the script run for today date.
    if not filepath.exists() or filepath.stat().st_size == 0:
        return date.today() - timedelta(days=1)

    # read the last update date from the text file.
    with open(filepath, "r") as file:
        date_str = file.readline()

    # return the last update date
    return date.fromisoformat(date_str)


def update_last_update(filepath: Path, last_update: str) -> None:
    # We save the last update date to this text file.
    # The reason is that reading the last update date from nbc_rates.csv is harder.
    # We need the last update date is used for logic to read rate from last update to today date.
    with open(filepath, "w", newline="", encoding="utf-8") as file:
        file.write(last_update)


def scrap_data(base_url: str, date_str: str) -> dict[str, str]:
    print(f"Scrapping rate: {date_str} ...")

    url = base_url.replace("{{ISO_DATE}}", date_str)
    response = httpx.get(url, headers=HEADERS, timeout=10.0)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    # <header class="mt-gap-standard">
    #     <h1 class="text-h3 font-nbc-bold tracking-tight text-brand-accent">Exchange Rate</h1>
    #     <p class="mt-gap-base text-h4 font-nbc-bold text-brand-secondary-action">Base exchange rates between various currencies and the Riel</p>
    #     <p class="mt-gap-base pb-gap-standard border-b border-gray-divider text-body text-gray-tertiary">
    #         <span>15 December 2026</span>
    #         <span class="mx-2" aria-hidden="true">|</span>
    #         <span>Official rate: 4,072 Riel / US Dollar</span>
    #     </p>
    # </header>
    # There will be three <span> tag.
    # We target the spans[2] for the exchange rate.
    spans = soup.select("header p.border-b span")
    rate_text = spans[2].get_text(strip=True)

    prefix = "Official rate: "
    index = rate_text.find(prefix)

    # We found the prefix: we need to slice the text to get the rate
    if index != -1:
        start = index + len(prefix)
        raw_value = rate_text[start : start + 5].strip().replace(",", "")
        exchange_rate = int(raw_value) if raw_value.isdigit() else 0
    else:
        print(
            f'>>> "{prefix}" is not found from scrapped text. Should revive the script for accuracy.'
        )
        exchange_rate = 0

    return {
        "requested_date": date_str,
        "actual_date": date_str,
        "rate_khr_usd": exchange_rate,
    }


def save_to_csv(data: list[dict[str, str]], filepath: Path) -> None:
    if not data:
        return

    # Check if file exists or is empty
    is_file_empty = not filepath.exists() or filepath.stat().st_size == 0

    # Open file as append mode
    with open(filepath, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=["requested_date", "actual_date", "rate_khr_usd"]
        )

        # If filepath is empty or not exist, we write column header
        if is_file_empty:
            writer.writeheader()

        writer.writerows(data)


# ===========================================================================
# Main script starts here ...
def main():
    last_update_date = get_last_update_date(last_update_filepath)
    end_date = date.today()

    if last_update_date == end_date:
        print("Exchange rate update was run already!")
        input("Press any key to continue...")
        sys.exit()

    elif last_update_date < end_date:
        lst_data = []
        days_count = (end_date - last_update_date).days

        # start from last update date + 1 till end_date (today)
        for i in range(1, days_count + 1):
            query_date = last_update_date + timedelta(days=i)

            # get scrapped exchange rate
            data = scrap_data(BASE_URL, query_date.isoformat())
            lst_data.append(data)

        # save data to output file for nbc_rates
        save_to_csv(lst_data, nbc_rates_filepath)

        # update last update date in the text file
        update_last_update(last_update_filepath, end_date.isoformat())

        # display completed message
        print(f"Done! Saved {len(lst_data)} records to {nbc_rates_filepath.name}")


if __name__ == "__main__":
    main()
