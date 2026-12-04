"""IM Residency Assessment Analyzer (repo: im-ite-analyzer) — Shiny app entry point.

Run locally:  .venv/bin/shiny run app.py --reload
"""

from __future__ import annotations

from pathlib import Path

from shiny import App, ui

from modules.board import board_server, board_ui
from modules.calculator import calculator_server, calculator_ui
from modules.common import APP_NAME, DATA_RESPONSIBILITY, NOT_ACP, REPO, citation, footer, how_to_read
from modules.home import home_server, home_ui
from modules.items_tab import items_server, items_ui
from modules.mksap_tab import mksap_server, mksap_ui
from modules.outcomes_tab import outcomes_server, outcomes_ui
from modules.program_nav import program_nav_server, program_nav_ui
from modules.program_tabs import classes_server, classes_ui, trends_server, trends_ui, yoy_server, yoy_ui
from modules.reports_tab import reports_server, reports_ui
from modules.resident import resident_server, resident_ui
from modules.upload_align import upload_server, upload_ui

WWW = Path(__file__).parent / "www"


def about_panel():
    return ui.div(
        ui.h3("About this tool"),
        ui.p(
            f"{APP_NAME} helps internal medicine residents and program directors make sense of in-training "
            "knowledge assessment results (the ACP IM-ITE® score reports and rosters they already receive) and "
            "MKSAP® question-bank use."
        ),
        ui.p(ui.strong(NOT_ACP), " ", DATA_RESPONSIBILITY, class_="independence"),
        ui.tags.ul(
            ui.tags.li(ui.strong("Quick estimate"), " — estimated chance of passing ABIM from your percent correct."),
            ui.tags.li(
                ui.strong("My ITE report"),
                " — upload your ACP score report for strengths, focus areas and missed objectives.",
            ),
            ui.tags.li(
                ui.strong("Program analysis"), " — upload ACP roster files (and MKSAP) to analyze a whole program."
            ),
        ),
        how_to_read(),
        ui.h4("Source of the pass estimate"),
        citation(),
        ui.p(
            "The paper publishes prediction curves by PGY level; this tool uses a logistic fit to those curves. "
            "Full methods and limitations: ",
            ui.a("docs/METHODS.md", href=f"{REPO}/blob/main/docs/METHODS.md", target="_blank", rel="noopener"),
            ".",
        ),
        ui.h4("Intended use"),
        ui.p(
            "Educational use only: to find knowledge gaps and target support while there is time to act. "
            "Not for promotion, remediation, employment or credentialing decisions."
        ),
        ui.h4("Credit and license"),
        ui.p(
            "Created by Fred Buckhold. Open source under the Apache License 2.0 — reuse must keep the author "
            "credit in the NOTICE file. ",
            ui.a("Source code and citation", href=REPO, target="_blank", rel="noopener"),
            ".",
        ),
        class_="about",
    )


app_ui = ui.page_navbar(
    ui.nav_panel("Home", home_ui(), value="home"),
    ui.nav_panel("Quick estimate", calculator_ui("calc"), value="calc"),
    ui.nav_panel("Resident report", resident_ui("me"), value="me"),
    ui.nav_panel(
        "Program analysis",
        program_nav_ui(),
        ui.navset_hidden(
            ui.nav_panel("Upload & Align", upload_ui("upload"), value="upload"),
            ui.nav_panel("Board pass", board_ui("board"), value="board"),
            ui.nav_panel("Trends by level", trends_ui("trends"), value="trends"),
            ui.nav_panel("Classes", classes_ui("classes"), value="classes"),
            ui.nav_panel("Year over year", yoy_ui("yoy"), value="yoy"),
            ui.nav_panel("MKSAP", mksap_ui("mksap"), value="mksap"),
            ui.nav_panel("Item gaps", items_ui("items"), value="items"),
            ui.nav_panel("Board outcomes", outcomes_ui("outcomes"), value="outcomes"),
            ui.nav_panel("Reports", reports_ui("reports"), value="reports"),
            id="program_nav",
        ),
        value="program",
    ),
    ui.nav_panel("About", about_panel(), value="about"),
    title=APP_NAME,
    id="nav",
    header=ui.include_css(WWW / "app.css"),
    footer=footer(),
    window_title=APP_NAME,
    lang="en",
    fillable=False,
)


def server(input, output, session):
    home_server(input, session)
    calculator_server("calc")
    resident_server("me")
    # session dataset + parsed Program Performance Report + ABIM results
    dataset, program, abim_data = upload_server("upload")
    program_nav_server(input, session, dataset, program, abim_data)
    trends_server("trends", dataset=dataset)
    classes_server("classes", dataset=dataset)
    yoy_server("yoy", dataset=dataset)
    board_server("board", dataset=dataset)
    mksap_server("mksap", dataset=dataset)
    items_server("items", program=program)
    outcomes = outcomes_server("outcomes", dataset=dataset, abim_data=abim_data)
    reports_server("reports", dataset=dataset, program=program, outcomes=outcomes)


app = App(app_ui, server)
# Public app: never show raw Python errors (they can echo file contents) — show a generic message instead.
app.sanitize_errors = True
app.sanitize_error_msg = (
    "Something went wrong displaying this section. Please check your file, or report the problem (without "
    "attaching real data) at github.com/fbuckhold3/im-ite-analyzer/issues."
)
