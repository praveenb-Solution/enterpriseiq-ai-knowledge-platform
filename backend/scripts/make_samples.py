"""Creates three invented company documents for demos and tests.

Run it from the backend folder: python -m scripts.make_samples
"""

import sys
from pathlib import Path

from docx import Document
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

TRAVEL_POLICY = [
    [
        ("Booking", "Book flights at least 14 days before departure. Economy class is standard "
         "for flights under six hours. Longer flights may be booked in premium economy with "
         "manager approval."),
        ("Hotels", "The hotel limit is 220 dollars per night before tax. In New York and "
         "San Francisco the hotel limit is 320 dollars per night."),
    ],
    [
        ("Meals", "The daily meal allowance is 65 dollars. Alcohol is not reimbursed."),
        ("Expense reports", "Submit expense reports within 30 days of returning. Receipts are "
         "required for any expense above 25 dollars."),
    ],
]  # fmt: skip

SECURITY_POLICY = [
    ("Passwords", "Passwords must have at least 14 characters. Multi-factor authentication is "
     "required for all company systems."),
    ("Lost devices", "Report a lost or stolen laptop to the security team within one hour. "
     "Call extension 4400 at any time."),
    ("Data sharing", "Customer data must not be sent by personal email. Use the approved file "
     "transfer portal for outside partners."),
]  # fmt: skip

HANDBOOK = """Bluebird Supply Employee Handbook

Vacation
Full-time employees receive 20 vacation days each year. Up to five unused vacation days \
carry over to the next year.

Sick leave
Employees receive 10 paid sick days each year. A doctor's note is required after three \
consecutive sick days.

Remote work
Employees may work remotely up to three days per week. Working from another country needs \
approval from HR.
"""


def make_pdf(path: Path) -> None:
    styles = getSampleStyleSheet()
    parts = [Paragraph("Bluebird Supply Travel Policy", styles["Title"])]
    for number, page in enumerate(TRAVEL_POLICY):
        if number:
            parts.append(PageBreak())
        for heading, text in page:
            parts += [Paragraph(heading, styles["Heading2"]), Paragraph(text, styles["BodyText"])]
            parts.append(Spacer(1, 8))
    SimpleDocTemplate(str(path), title="Travel Policy", author="Sample").build(parts)


def make_docx(path: Path) -> None:
    document = Document()
    document.add_heading("Bluebird Supply Security Policy", 1)
    for heading, text in SECURITY_POLICY:
        document.add_heading(heading, 2)
        document.add_paragraph(text)
    document.add_heading("Review times", 2)
    table = document.add_table(rows=0, cols=2)
    for row in [("Request", "Time"), ("New vendor", "10 business days"), ("New app", "5 days")]:
        for cell, value in zip(table.add_row().cells, row, strict=True):
            cell.text = value
    document.save(str(path))


def make_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    make_pdf(folder / "travel-policy.pdf")
    make_docx(folder / "security-policy.docx")
    (folder / "employee-handbook.txt").write_text(HANDBOOK, encoding="utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[2] / "sample_documents"
    make_all(target)
    print("Created:", *sorted(path.name for path in target.iterdir()), file=sys.stdout)
