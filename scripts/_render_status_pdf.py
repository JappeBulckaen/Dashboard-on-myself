from pathlib import Path
import sys

sys.path.insert(0, str(Path.home() / "AppData" / "Local" / "Temp" / "dashboard_pdf_lib"))

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUTPUT = Path(__file__).resolve().parents[1] / "Project-Status.pdf"
GREEN = colors.HexColor("#173B43")
INK = colors.HexColor("#172B35")
MINT = colors.HexColor("#F0F4F2")
PALE = colors.HexColor("#F5F7F5")
ACCENT = colors.HexColor("#E6AD4F")
MUTED = colors.HexColor("#52666B")
LINE = colors.HexColor("#DCE4DF")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleCustom", parent=styles["Title"], fontName="Times-Bold",
    fontSize=23, leading=25, textColor=colors.white, alignment=TA_LEFT,
    spaceAfter=2,
))
styles.add(ParagraphStyle(
    name="PageTitle", parent=styles["Title"], fontName="Times-Bold",
    fontSize=21, leading=24, textColor=GREEN, alignment=TA_LEFT,
    spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="SubtitleCustom", parent=styles["Normal"], fontSize=9,
    leading=12, textColor=colors.HexColor("#E0EAEB"),
))
styles.add(ParagraphStyle(
    name="Eyebrow", parent=styles["Normal"], fontSize=7, leading=9,
    textColor=colors.HexColor("#F1C56D"),
))
styles.add(ParagraphStyle(
    name="SectionCustom", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=10, leading=12, textColor=GREEN, spaceBefore=7, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"], fontSize=8,
    leading=10.5, textColor=INK, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="SmallCustom", parent=styles["BodyText"], fontSize=7,
    leading=9, textColor=MUTED,
))
styles.add(ParagraphStyle(
    name="CardCustom", parent=styles["BodyText"], fontSize=7.5,
    leading=9.5, textColor=INK,
))
styles.add(ParagraphStyle(
    name="FlowCustom", parent=styles["BodyText"], fontSize=7,
    leading=9, textColor=GREEN, alignment=TA_LEFT,
))
styles.add(ParagraphStyle(
    name="RoadmapCustom", parent=styles["BodyText"], fontSize=8,
    leading=10.5, textColor=INK, leftIndent=0, spaceAfter=5,
))


def paragraph(text, style="BodyCustom"):
    return Paragraph(text, styles[style])


def panel(content, background=PALE, padding=7):
    table = Table([[content]], colWidths=[185 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), background),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LINEBEFORE", (0, 0), (0, 0), 2, colors.HexColor("#438674")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
    ]))
    return table


def bullet(text):
    return paragraph(f'<font color="#438674"><b>&bull;</b></font> {text}', "RoadmapCustom")


story = []
header = Table([
    [paragraph("PROJECT STATUS / PRODUCT DIRECTION", "Eyebrow"),
     paragraph("22 December 2026", "SmallCustom")],
    [paragraph("Dashboard on Myself", "TitleCustom"), ""],
    [paragraph(
        "A smartphone-first life-domain dashboard for tracking goals, habits, and personal progress.",
        "SubtitleCustom",
    ), ""],
], colWidths=[155 * mm, 30 * mm])
header.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), GREEN),
    ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
    ("SPAN", (0, 1), (1, 1)), ("SPAN", (0, 2), (1, 2)),
    ("ALIGN", (1, 0), (1, 0), "RIGHT"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 11),
    ("RIGHTPADDING", (0, 0), (-1, -1), 11),
    ("TOPPADDING", (0, 0), (-1, 0), 8),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
    ("TOPPADDING", (0, 1), (-1, 1), 1),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 1),
    ("TOPPADDING", (0, 2), (-1, 2), 2),
    ("BOTTOMPADDING", (0, 2), (-1, 2), 9),
    ("LINEBELOW", (0, -1), (-1, -1), 3, ACCENT),
]))
story.extend([header, Spacer(1, 7)])

summary = Table([[
    paragraph("<b>Current stage</b><br/>Working alpha; not release-ready", "CardCustom"),
    paragraph("<b>Implemented</b><br/>Life domains, monthly scores, KPI check-ins", "CardCustom"),
    paragraph("<b>Backend tests</b><br/>37 reported passing in Oct 2026*", "CardCustom"),
]], colWidths=[61.5 * mm] * 3)
summary.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), MINT),
    ("LINEBEFORE", (0, 0), (-1, -1), 2, colors.HexColor("#438674")),
    ("BOX", (0, 0), (-1, -1), 0.4, LINE),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.white),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))
story.extend([summary, paragraph("Product vision", "SectionCustom")])
story.append(paragraph(
    "The home screen gives a quick overview of life domains such as Health &amp; Fitness, "
    "Productivity, Finance, Relationships, Household, and Other. Each domain can show a "
    "progress ring, score, and trend; opening it reveals its individual numeric KPIs and habits. "
    "The first release is intended to be a phone-friendly, installable Progressive Web App.",
))
story.append(paragraph("What works today", "SectionCustom"))

implemented_left = [
    "<b>Life domains:</b> predefined domains, with API support to rename and reorder them; "
    "KPIs can be assigned and existing records have a safe fallback domain.",
    "<b>Overview and detail:</b> browser screens show monthly domain summaries, KPI details, "
    "and recent check-in history.",
    "<b>Numeric KPIs:</b> create, read, update, and delete; target-based progress supports "
    "higher-is-better and lower-is-better directions.",
]
implemented_right = [
    "<b>Check-in KPIs:</b> daily, weekday, and anchored biweekly schedules with manual Yes/No "
    "answers; unanswered past scheduled days count as No.",
    "<b>Scores and trends:</b> monthly domain scores plus month-over-month and year-over-year "
    "changes in percentage points.",
    "<b>Technical base:</b> FastAPI, SQLAlchemy, PostgreSQL, versioned migrations, and a "
    "disposable-schema backend test setup.",
]
features = Table([[
    Table([[bullet(item)] for item in implemented_left], colWidths=[88 * mm]),
    Table([[bullet(item)] for item in implemented_right], colWidths=[88 * mm]),
]], colWidths=[92.5 * mm, 92.5 * mm])
features.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE),
    ("BOX", (0, 0), (-1, -1), 0.4, LINE),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.white),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.extend([features, paragraph("Application flow", "SectionCustom")])
flow = Table([[
    paragraph("<b>Browser UI</b><br/>HTML / CSS / JS", "FlowCustom"),
    paragraph("&gt;", "FlowCustom"),
    paragraph("<b>API client</b><br/>fetch requests", "FlowCustom"),
    paragraph("&gt;", "FlowCustom"),
    paragraph("<b>FastAPI</b><br/>application", "FlowCustom"),
    paragraph("&gt;", "FlowCustom"),
    paragraph("<b>SQLAlchemy</b><br/>data access", "FlowCustom"),
    paragraph("&gt;", "FlowCustom"),
    paragraph("<b>PostgreSQL</b><br/>persistent data", "FlowCustom"),
]], colWidths=[32 * mm, 4 * mm, 25 * mm, 4 * mm, 25 * mm, 4 * mm, 29 * mm, 4 * mm, 29 * mm])
flow.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), MINT),
    ("BOX", (0, 0), (-1, -1), 0.5, LINE),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("ALIGN", (1, 0), (-1, -1), "CENTER"),
    ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story.extend([flow, Spacer(1, 5), panel(
    paragraph(
        "<b>Data safety:</b> the API still uses one shared demo account. Do not use it for "
        "private or real personal data until authentication and per-user access controls exist.",
        "CardCustom",
    ),
    background=colors.HexColor("#FFF7E8"),
)])
story.append(paragraph(
    "*The README reports 37 backend regression tests passing as of October 2026; this snapshot "
    "does not claim a fresh test run. Repository checked 22 December 2026: main is clean and "
    "up to date with origin/main before this document update; code baseline is 7debfff "
    "(28 October 2026).",
    "SmallCustom",
))

story.append(PageBreak())
story.append(paragraph("What comes next", "PageTitle"))
story.append(paragraph(
    "Prioritized work to turn the current alpha into a private, usable life-domain app MVP.",
))

roadmap = [
    "<b>1. Validate the phone experience.</b> Review the overview and domain-detail flows at "
    "real phone sizes; refine navigation and cover loading, empty, and API-error states.",
    "<b>2. Add frontend tests.</b> Test domain summaries, KPI CRUD, schedule configuration, "
    "check-in answers, and API success/failure states against the API contract.",
    "<b>3. Secure user data before real use.</b> Implement authentication and enforce ownership "
    "for every user-facing data operation; add tests proving users cannot access one another's "
    "domains, KPIs, facts, or check-ins.",
    "<b>4. Deploy the core app securely.</b> Make the API origin environment-configurable, deploy "
    "the frontend and API on reachable HTTPS origins, apply migrations, and verify production "
    "database configuration.",
    "<b>5. Make it installable and resilient.</b> Add the web app manifest, icons, service-worker "
    "caching, offline behavior, and clear recovery/error states.",
    "<b>6. Add reminders after the foundations.</b> Implement push subscriptions and reminder "
    "delivery only once authenticated accounts and HTTPS deployment are in place.",
    "<b>7. Pilot and harden.</b> Validate month-boundary scoring and history with sample data; "
    "establish backups, monitoring, and account recovery before a broader release.",
]
for item in roadmap:
    story.append(bullet(item))

story.append(paragraph("Current blockers and scope boundaries", "SectionCustom"))
blockers = [
    "<b>Shared demo account:</b> no real authentication or per-user data isolation yet; the app "
    "is not safe for private data.",
    "<b>Local development setup:</b> the frontend targets a local backend address; it is not "
    "reachable from another device as configured.",
    "<b>No PWA or push yet:</b> install assets, offline support, HTTPS deployment, and push "
    "reminders remain unimplemented.",
    "<b>Validation gap:</b> mobile-first behavior and frontend/API error states still need "
    "broader testing.",
    "<b>Integrations are not active features:</b> connector-related data structures are "
    "foundational only; no external provider currently imports data.",
]
for item in blockers:
    story.append(bullet(item))

issue_table = Table([[
    paragraph("<b>Issue tracking</b><br/>No open GitHub issues or pull requests were found "
              "for the repository on 22 December 2026.", "CardCustom"),
    paragraph("<b>Release posture</b><br/>Working technical foundation; not yet a shippable "
              "or production-ready app.", "CardCustom"),
]], colWidths=[92.5 * mm, 92.5 * mm])
issue_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), MINT),
    ("BOX", (0, 0), (-1, -1), 0.4, LINE),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.white),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 7),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
]))
story.extend([Spacer(1, 4), issue_table])

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4, rightMargin=12 * mm, leftMargin=12 * mm,
    topMargin=11 * mm, bottomMargin=11 * mm,
    title="Dashboard on Myself - Project Status",
    author="Project Status",
)
doc.build(story)
print(f"Created {OUTPUT}")
