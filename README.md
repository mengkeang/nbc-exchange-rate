# NBC Exchange Rate Scraper

A Python tool to scrape the National Bank of Cambodia (NBC) exchange rate page for the KHR/USD exchange rate and save the results to a CSV file.

## Prerequisites

This project uses [uv](https://astral.sh) to manage Python versions and dependencies.

If you do not have `uv` installed, install it with:

**macOS / Linux:**
```bash
curl -LsSf https://astral.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh | iex"
```

*(Note: `uv` will automatically download and use Python 3.14+ for this project if it is not already installed on your system).*

## Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/mengkeang/nbc-exchange-rate.git
   cd nbc-exchange-rate
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```

## Usage

### 1. Fetch Latest Exchange Rates (Incremental)
Runs `main.py`, checks `last_update.txt` to see when the scraper last ran, fetches any new rates up to today, and appends them to `nbc_rates.csv`.

If the file `last_update.txt` is not found, the script set the last update date to yesterday, so that the script would fetch the today exchange rate.

```bash
uv run run-today-rate
```

### 2. Fetch Rates by Custom Date Range
Runs `read_start_end_date.py` to scrape historical rates between two specific dates. Both `--start` and `--end` dates are required in `YYYY-MM-DD` format.

The script run will include both start date and end date.

```bash
uv run run-start-end-date --start 2026-01-01 --end 2026-01-31
```

To see argument options and format help:
```bash
uv run run-start-end-date --help
```

## Output & State Files

When you run the scripts, the following files are created or updated in the root project folder:
* **`nbc_rates.csv`**: Stores the scraped KHR/USD exchange rate records.
* **`last_update.txt`**: Tracks the date of the last successful run so `run-today-rate` knows where to resume next time.

## Project Structure

```text
nbc-exchange-rate/
├── pyproject.toml
├── uv.lock
├── README.md
├── nbc_rates.csv              # Output CSV file (generated on run)
├── last_update.txt            # Last run date tracker (generated on run)
└── src/
    └── nbc_exchange_rate/
        ├── main.py                 # Scrapes new KHR/USD rates since last_update.txt
        └── read_start_end_date.py  # Scrapes rates between --start and --end dates
```
