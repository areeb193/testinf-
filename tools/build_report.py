from __future__ import annotations

from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = ROOT_DIR / "reports" / "screenshots"
OUTPUT_FILE = ROOT_DIR / "reports" / "Final_Lab_Project_Report.docx"

TEST_CASES = [
    ("TC-01", "Homepage loads successfully", "Open Bookme.pk homepage", "Homepage content is visible"),
    ("TC-02", "Main services are visible", "Open homepage and inspect navigation/services", "Flights, Bus, Hotel, Events/Movies/Tours are visible"),
    ("TC-03", "FAQ and support footer are visible", "Scroll to page bottom", "FAQ/support/footer links are visible"),
    ("TC-04", "Login UI opens", "Click Login from homepage", "Login modal/page with login fields is visible"),
    ("TC-05", "Empty login validation/prompt", "Open login and submit empty form", "Validation or login prompt remains visible"),
    ("TC-06", "Flight search components", "Open Flights tab", "Flight search options are visible"),
    ("TC-07", "Empty flight search behavior", "Click Search without route details", "Validation or flight search context appears"),
    ("TC-08", "Flight availability/ticket price context", "Search Lahore to Karachi flight route", "Price, fare, availability, book, or result context appears"),
    ("TC-09", "Bus booking search components", "Open Bus tab", "Bus ticket/search components are visible"),
    ("TC-10", "Bus ticket price/schedule context", "Search Lahore to Islamabad bus route", "Fare, price, seat, schedule, or ticket context appears"),
]


def add_title(document: Document) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("COMSATS University Islamabad (Lahore Campus)\nFinal Lab Project - Automated Software Testing")
    run.bold = True
    run.font.size = Pt(15)


def add_metadata(document: Document) -> None:
    rows = [
        ("Course Title", "Automated Software Testing"),
        ("Course Code", "CSE482"),
        ("Tool Used", "Selenium WebDriver with Python and Pytest"),
        ("Selected Website", "Bookme.pk"),
        ("Project Title", "Website Testing using Selenium WebDriver"),
        ("Student Names / Roll Numbers", "________________________________"),
        ("Report Generated", datetime.now().strftime("%d-%b-%Y %I:%M %p")),
    ]
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Field"
    table.rows[0].cells[1].text = "Details"
    for key, value in rows:
        cells = table.add_row().cells
        cells[0].text = key
        cells[1].text = value


def add_test_cases(document: Document) -> None:
    document.add_heading("1. Test Cases", level=1)
    table = document.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    headings = ["ID", "Title", "Test Steps", "Expected Result"]
    for index, heading in enumerate(headings):
        table.rows[0].cells[index].text = heading
    for test_case in TEST_CASES:
        cells = table.add_row().cells
        for index, value in enumerate(test_case):
            cells[index].text = value


def add_commands(document: Document) -> None:
    document.add_heading("2. Execution Commands", level=1)
    document.add_paragraph("Install dependencies:")
    document.add_paragraph("pip install -r requirements.txt")
    document.add_paragraph("Run Selenium tests with HTML report:")
    document.add_paragraph("pytest --html=reports/selenium_report.html --self-contained-html")
    document.add_paragraph("Generate this Word report after test execution:")
    document.add_paragraph("python tools/build_report.py")


def add_screenshots(document: Document) -> None:
    document.add_heading("3. Screenshots After Execution", level=1)
    screenshots = sorted(SCREENSHOTS_DIR.glob("*.png"))
    if not screenshots:
        document.add_paragraph(
            "No screenshots are available yet. Run pytest first. Screenshots will be saved automatically in reports/screenshots/. "
            "After that, run python tools/build_report.py again."
        )
        return

    for screenshot in screenshots:
        document.add_paragraph(screenshot.name)
        try:
            document.add_picture(str(screenshot), width=Inches(6.3))
        except Exception:
            document.add_paragraph("Screenshot could not be inserted.")


def build_report() -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.6)
    section.bottom_margin = Inches(0.6)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)

    add_title(document)
    add_metadata(document)

    document.add_heading("Project Overview", level=1)
    document.add_paragraph(
        "This Selenium WebDriver project automates 10 functional UI test cases for Bookme.pk. "
        "The scope covers homepage loading, service navigation, login UI, flight search, bus search, "
        "ticket price/availability context, and support/FAQ content. Real payment and final booking confirmation are excluded."
    )

    add_test_cases(document)
    add_commands(document)
    add_screenshots(document)

    document.add_heading("4. Conclusion", level=1)
    document.add_paragraph(
        "The project demonstrates automated UI testing using Selenium WebDriver, Python, and Pytest. "
        "The code is organized using the Page Object Model, making the suite easier to read, maintain, and extend."
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT_FILE)
    print(f"Report generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    build_report()
