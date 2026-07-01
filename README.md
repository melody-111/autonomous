# AI Business Lead Finder

A production-ready Business Lead Extraction & Analysis System using Python.

## Features

- **Automated Web Searching**: Uses Playwright to search for business listings based on City and Category.
- **Data Extraction**: Extracts Business Name, Phone, Website, and Address.
- **Website Analysis**: Checks website status (200, 404, etc.) and parses the site for emails and social media profiles (Instagram, Facebook, LinkedIn).
- **Service Gap Analysis**: Automatically identifies if a business needs a website redesign, social media marketing, etc.
- **Excel Export**: Exports all analyzed data to an automatically formatted Excel file.
- **Professional Architecture**: Built with Typer (CLI), Loguru (Logging), Pydantic (Data Models), and Pandas (Export).

## Installation Guide

1. **Clone the repository** (if applicable) or navigate to the project directory.

2. **Set up a virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright Browsers**:
   ```bash
   playwright install chromium
   ```

## Execution Guide

Run the CLI tool using Typer.

**Basic Usage:**
```bash
python -m app.main "City Name" "Business Category"
```

**Example:**
```bash
python -m app.main Lucknow "Dental Clinic" --count 10
```

**Options:**
- `--count` or `-c`: Number of leads to extract (Default: 25)
- `--headed`: Run the browser in headed mode (visible window) for debugging.

## Project Structure
- `app/`: Core configuration and CLI entry point.
- `scraper/`: Playwright and BeautifulSoup logic for searching and extracting data.
- `website/`: Modules for checking website status and finding social links/emails.
- `analyzer/`: Gap analysis logic and data validation.
- `exporter/`: Excel and CSV generation.
- `models/`: Pydantic data models.
- `utils/`: Logging and helper functions.

## Sample Output
Generated files are saved in the `data/` directory (e.g., `data/leads_lucknow_dental_clinic_20240101_120000.xlsx`).
Logs are saved in the `logs/` directory.
