"""ACP asked (Dec 2026) that every place the tool or uploads are presented say it is independent and that users are
responsible for their institution's data rules — and that the tool not be named like an ACP / IM-ITE product."""

import io

import pypdf
import pytest

from ite_core import demo
from ite_core import session as S
from modules import data_export, report_builder, resident_pdf
from modules.common import APP_NAME, DATA_RESPONSIBILITY, NOT_ACP


@pytest.fixture(scope="module")
def ds():
    d = demo.make_demo()
    r = S.load_rosters([S.Upload(n, b) for n, b in d["rosters"]])
    return S.Dataset(rosters=r, mksap=None, crosswalk=None, wide=S.build_wide(r, None, None))


def _norm(s: str) -> str:
    return " ".join(s.replace("’", "'").split())


def test_app_shows_name_and_statements():
    import app

    html = _norm(str(app.app_ui)).replace("&#x27;", "'")
    assert APP_NAME in html and "IM-ITE Analyzer" not in html
    assert _norm(NOT_ACP) in html and _norm(DATA_RESPONSIBILITY) in html
    assert "Make sense of the ACP In-Training Exam" not in html


@pytest.mark.parametrize("deid", [False, True])
def test_reports_carry_statements(ds, deid):
    html = _norm(report_builder.content_without_library(report_builder.build_report(ds, None, deid).decode()))
    html = html.replace("&#x27;", "'")
    assert APP_NAME in html and _norm(NOT_ACP) in html and _norm(DATA_RESPONSIBILITY) in html
    assert "im-ite-analyzer ·" not in html and " ITE Program Report" not in html


def test_resident_pdf_footer():
    pdf = resident_pdf.resident_pdf(resident_pdf.from_examinee(demo.sample_examinee_reports()))
    r = pypdf.PdfReader(io.BytesIO(pdf))
    text = _norm(" ".join(p.extract_text() or "" for p in r.pages))
    assert "not an ACP product" in text and "information-security requirements" in text
    assert APP_NAME in text and r.metadata.author == APP_NAME


def test_workbook_readme(ds):
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(data_export.build_workbook(ds, None)))
    values = " ".join(str(c.value) for row in wb.worksheets[0].iter_rows() for c in row if c.value)
    assert APP_NAME in values and NOT_ACP in values and DATA_RESPONSIBILITY in values
