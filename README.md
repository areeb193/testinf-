# Selenium WebDriver Final Lab Project - Bookme.pk

This is a clean, well-managed Selenium WebDriver project for **Bookme.pk** using **Python, Pytest, and VS Code**.

## Project structure

```text
selenium_bookme_clean_project/
├── config/
│   └── settings.py              # Base URL, wait times, reports path
├── pages/
│   ├── base_page.py             # Common Selenium helper methods
│   ├── home_page.py             # Homepage and footer actions
│   ├── login_page.py            # Login UI and validation checks
│   ├── flights_page.py          # Flight search checks
│   └── buses_page.py            # Bus search checks
├── tests/
│   ├── conftest.py              # Chrome driver fixture and screenshots hook
│   ├── test_01_homepage.py      # Homepage, services, FAQ/footer tests
│   ├── test_02_login.py         # Login tests
│   ├── test_03_flights.py       # Flight tests
│   └── test_04_buses.py         # Bus tests
├── tools/
│   └── build_report.py          # Generates Word report with screenshots
├── reports/
│   └── screenshots/             # Auto screenshots after pytest run
├── pytest.ini
├── requirements.txt
└── README.md
```

## Install dependencies

```bash
pip install -r requirements.txt
```

## Run all 10 test cases

```bash
pytest --html=reports/selenium_report.html --self-contained-html
```

## Run in visible Chrome mode

```bash
pytest --headed --html=reports/selenium_report.html --self-contained-html
```

## Generate Word report after execution

```bash
python tools/build_report.py
```

The report will be generated here:

```text
reports/Final_Lab_Project_Report.docx
```

## Important notes

- The test suite does **not** perform real payment or final ticket booking.
- The login tests only verify login UI and validation behavior. They do not use real credentials or OTP.
- Chrome terminal messages such as `DevTools listening`, GPU warnings, GCM warnings, and SSL handshake warnings are browser background logs. Check the actual pytest `PASSED/FAILED` lines and the HTML report.
