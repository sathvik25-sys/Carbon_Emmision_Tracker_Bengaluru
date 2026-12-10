"""
Generates the BMSIT&M BAIP508: EVS Project Review 2 PowerPoint Presentation (.pptx)
written in simple, clear, human-friendly English with detailed explanations,
charts, tables, and presenter speaker notes on every slide.

Usage:
    python build_presentation.py
Output:
    Bengaluru_Carbon_Tracker_Review2.pptx
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "ppt_assets")
OUTPUT_PPTX = os.path.join(BASE_DIR, "Bengaluru_Carbon_Tracker_Review2.pptx")

# Exact BMSIT&M Template Color Palette
NAVY = RGBColor(23, 46, 90)       # #172E5A
BLUE = RGBColor(59, 139, 184)     # #3B8BB8
GREY = RGBColor(148, 156, 165)    # #949CA5
RED = RGBColor(185, 28, 28)       # #B91C1C
DARK = RGBColor(30, 41, 59)       # #1E293B
MUTED = RGBColor(71, 85, 105)     # #475569
LIGHT_BG = RGBColor(241, 245, 249)
ALT_ROW = RGBColor(245, 248, 252)
WHITE = RGBColor(255, 255, 255)

# SDG Colors
SDG_13 = RGBColor(63, 126, 68)
SDG_11 = RGBColor(253, 157, 36)
SDG_12 = RGBColor(191, 139, 46)
SDG_7 = RGBColor(252, 195, 11)


def generate_methodology_diagram(out_path: str) -> None:
    """Renders a simple, easy-to-read 4-step workflow diagram."""
    fig, ax = plt.subplots(figsize=(11.5, 2.45), dpi=220)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 2.6)
    ax.axis("off")

    stages = [
        ("1. User Enters Details", "Travel mode & distance\nRush-hour traffic % & age\nMonthly BESCOM kWh", "#172E5A"),
        ("2. Clean & Prepare Data", "Check for negative/bad values\nFind per-person electricity\nCompute monthly km", "#26547C"),
        ("3. Calculate & Predict", "Standard formula engine\n+ Gradient Boosting ML model\n(Safe backup if ML fails)", "#3B8BB8"),
        ("4. Show Clear Results", "Printable Carbon Receipt\nWhat-If Metro/Bus savings\nSimple tips to cut CO2", "#059669"),
    ]

    box_w, box_h = 2.48, 1.88
    xs = [0.22, 3.23, 6.24, 9.25]
    y = 0.36

    for idx, (x, (title, body, color)) in enumerate(zip(xs, stages)):
        rect = patches.FancyBboxPatch(
            (x, y), box_w, box_h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            linewidth=2, edgecolor=color, facecolor="#F8FAFC"
        )
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch(
            (x, y + box_h - 0.48), box_w, 0.48,
            boxstyle="round,pad=0.04,rounding_size=0.10",
            linewidth=0, facecolor=color
        )
        ax.add_patch(hdr)
        ax.text(x + box_w / 2, y + box_h - 0.24, title, ha="center", va="center",
                color="white", fontsize=10.2, fontweight="bold", family="DejaVu Sans")
        ax.text(x + box_w / 2, y + (box_h - 0.48) / 2, body, ha="center", va="center",
                color="#1E293B", fontsize=9.0, linespacing=1.45, family="DejaVu Sans")

        if idx < 3:
            ax.annotate(
                "", xy=(xs[idx + 1] - 0.08, y + box_h / 2),
                xytext=(x + box_w + 0.08, y + box_h / 2),
                arrowprops=dict(arrowstyle="-|>", lw=2.4, color="#3B8BB8", mutation_scale=16)
            )

    plt.tight_layout(pad=0.1)
    fig.savefig(out_path, dpi=220, transparent=True)
    plt.close(fig)


def generate_mode_factors_chart(out_path: str) -> None:
    """Renders a clean bar chart comparing Bengaluru travel emission factors."""
    fig, ax = plt.subplots(figsize=(6.0, 3.4), dpi=220)
    modes = ["Walk / Cycle", "Namma Metro", "BMTC Bus", "2-Wheeler", "Auto", "Personal Car", "Cab (Ola/Uber)"]
    factors = [0.000, 0.018, 0.028, 0.048, 0.065, 0.155, 0.185]
    colors = ["#10B981", "#059669", "#3B8BB8", "#6366F1", "#F59E0B", "#EF4444", "#B91C1C"]

    bars = ax.barh(modes, factors, color=colors, height=0.58)
    ax.set_title("CO2 Emitted per Kilometer in Bengaluru", fontsize=10.5, fontweight="bold", color="#172E5A", pad=8)
    ax.set_xlabel("kg CO2e per passenger-km (Base Factor)", fontsize=9, color="#334155")
    ax.set_xlim(0, 0.225)
    ax.tick_params(axis="both", labelsize=8.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for bar, val in zip(bars, factors):
        ax.text(val + 0.004, bar.get_y() + bar.get_height() / 2, f"{val:.3f}",
                va="center", fontsize=8.3, fontweight="bold", color="#1E293B")

    plt.tight_layout(pad=0.6)
    fig.savefig(out_path, dpi=220, facecolor="white")
    plt.close(fig)


def generate_results_chart(out_path: str) -> None:
    """Renders a 2-panel chart: Top ML Feature Drivers + Whitefield What-If Savings."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 3.3), dpi=220)

    features = [
        "Vehicle Age",
        "Cab Rides",
        "Monthly km",
        "Personal Car",
        "Home Power (kWh)",
    ]
    importances = [4.61, 13.85, 15.44, 16.51, 43.97]
    colors1 = ["#94A3B8", "#3B8BB8", "#2563EB", "#172E5A", "#059669"]

    bars1 = ax1.barh(features, importances, color=colors1, height=0.58)
    ax1.set_title("What Drives Emissions Most? (ML Model)", fontsize=10.2, fontweight="bold", color="#172E5A", pad=8)
    ax1.set_xlim(0, 53)
    ax1.set_xlabel("Impact Share (%)", fontsize=9, color="#334155")
    ax1.tick_params(axis="both", labelsize=8.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar, val in zip(bars1, importances):
        ax1.text(val + 1.0, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%",
                 va="center", fontsize=8.5, fontweight="bold", color="#1E293B")

    modes = ["Solo Car\n(Now)", "Carpool\n(2 People)", "BMTC\nBus", "Namma\nMetro", "Electric\nScooter"]
    co2_vals = [178.4, 61.4, 22.2, 14.3, 11.9]
    colors2 = ["#DC2626", "#3B8BB8", "#10B981", "#059669", "#047857"]

    bars2 = ax2.bar(modes, co2_vals, color=colors2, width=0.55)
    ax2.set_title("Monthly Commute CO2: Whitefield Case", fontsize=10.2, fontweight="bold", color="#172E5A", pad=8)
    ax2.set_ylim(0, 208)
    ax2.set_ylabel("kg CO2e per Month", fontsize=9, color="#334155")
    ax2.tick_params(axis="both", labelsize=8.2)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar, val in zip(bars2, co2_vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 4.5, f"{val:.1f} kg",
                 ha="center", fontsize=8.1, fontweight="bold", color="#1E293B")

    plt.tight_layout(pad=1.0)
    fig.savefig(out_path, dpi=220, facecolor="white")
    plt.close(fig)


def add_top_stripe(slide, y_in=0.22, h_in=0.11):
    """Adds the 3-segment top stripe (navy | blue | grey)."""
    x = 0.45
    gap = 0.09
    for w, c in zip([4.08, 4.08, 4.08], [NAVY, BLUE, GREY]):
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y_in), Inches(w), Inches(h_in))
        shp.fill.solid()
        shp.fill.fore_color.rgb = c
        shp.line.fill.background()
        x += w + gap


def add_banner(slide, title_text: str, y_in=0.40, h_in=0.92, font_size=32, centered=False):
    """Adds the solid navy header banner."""
    banner = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(y_in), Inches(12.42), Inches(h_in))
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()

    tf = banner.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.22)
    tf.margin_right = Inches(0.22)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER if centered else PP_ALIGN.LEFT
    run = p.add_run()
    run.text = title_text
    run.font.name = "Calibri"
    run.font.size = Pt(font_size)
    run.font.color.rgb = WHITE
    run.font.bold = centered


def add_footer(slide):
    """Adds the solid navy bottom bar: Department of AI&ML."""
    footer = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.03), Inches(12.42), Inches(0.34))
    footer.fill.solid()
    footer.fill.fore_color.rgb = NAVY
    footer.line.fill.background()

    tf = footer.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = "D e p a r t m e n t   o f   A I & M L"
    run.font.name = "Calibri"
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = WHITE


def add_notes(slide, text: str):
    """Adds presenter speaker notes in simple spoken English."""
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def setup_content_slide(prs, title_text: str, include_footer: bool = True):
    """Creates a slide with the template stripe, navy title banner, and footer."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_top_stripe(slide)
    add_banner(slide, title_text)
    if include_footer:
        add_footer(slide)
    return slide


def add_bullets(slide, items, left=0.60, top=1.55, width=12.1, height=5.2, font_size=16.5, space_after=10):
    """Adds clean square-bulleted text paragraphs with bold lead-in phrases."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)

    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.20

        if isinstance(item, tuple):
            lead, body = item
            r_bul = p.add_run()
            r_bul.text = "▪  "
            r_bul.font.name = "Calibri"
            r_bul.font.size = Pt(font_size)
            r_bul.font.color.rgb = BLUE

            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = "Calibri"
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = NAVY

            r_body = p.add_run()
            r_body.text = body
            r_body.font.name = "Calibri"
            r_body.font.size = Pt(font_size)
            r_body.font.color.rgb = DARK
        else:
            r_bul = p.add_run()
            r_bul.text = "•  "
            r_bul.font.name = "Calibri"
            r_bul.font.size = Pt(font_size)
            r_bul.font.bold = True
            r_bul.font.color.rgb = NAVY

            r_txt = p.add_run()
            r_txt.text = item
            r_txt.font.name = "Calibri"
            r_txt.font.size = Pt(font_size)
            r_txt.font.bold = True
            r_txt.font.color.rgb = DARK
    return tb


def style_table_cell(cell, text, font_size=12.5, bold=False, color=DARK, bg_color=None, align=PP_ALIGN.LEFT):
    """Applies clean typography and padding to a table cell."""
    if bg_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_color
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.10)
    cell.margin_right = Inches(0.10)
    cell.margin_top = Inches(0.06)
    cell.margin_bottom = Inches(0.06)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = "Calibri"
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_info_card(slide, left, top, width, height, title, body, border_color=BLUE, bg_color=LIGHT_BG):
    """Draws a neat rounded summary card with title and plain-English text."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.4)
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.12)

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(14.5)
    r0.font.bold = True
    r0.font.color.rgb = NAVY

    p1 = tf.add_paragraph()
    p1.line_spacing = 1.18
    r1 = p1.add_run()
    r1.text = body
    r1.font.name = "Calibri"
    r1.font.size = Pt(13)
    r1.font.color.rgb = DARK


def build_pptx():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    diagram_path = os.path.join(ASSETS_DIR, "methodology_flow.png")
    mode_chart_path = os.path.join(ASSETS_DIR, "mode_factors_chart.png")
    results_chart_path = os.path.join(ASSETS_DIR, "results_chart.png")

    generate_methodology_diagram(diagram_path)
    generate_mode_factors_chart(mode_chart_path)
    generate_results_chart(results_chart_path)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ==========================================================================
    # SLIDE 1: TITLE SLIDE
    # ==========================================================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])

    logo_left = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(0.18), Inches(1.25), Inches(1.25))
    logo_left.fill.solid()
    logo_left.fill.fore_color.rgb = LIGHT_BG
    logo_left.line.color.rgb = NAVY
    logo_left.line.width = Pt(1.5)
    tf_ll = logo_left.text_frame
    tf_ll.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_ll = tf_ll.paragraphs[0]
    p_ll.alignment = PP_ALIGN.CENTER
    r_ll = p_ll.add_run()
    r_ll.text = "BMSIT&M\nLogo"
    r_ll.font.size = Pt(11)
    r_ll.font.bold = True
    r_ll.font.color.rgb = NAVY

    logo_right = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.15), Inches(0.18), Inches(1.25), Inches(1.25))
    logo_right.fill.solid()
    logo_right.fill.fore_color.rgb = LIGHT_BG
    logo_right.line.color.rgb = BLUE
    logo_right.line.width = Pt(1.5)
    tf_lr = logo_right.text_frame
    tf_lr.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_lr = tf_lr.paragraphs[0]
    p_lr.alignment = PP_ALIGN.CENTER
    r_lr = p_lr.add_run()
    r_lr.text = "25 Years\nBadge"
    r_lr.font.size = Pt(11)
    r_lr.font.bold = True
    r_lr.font.color.rgb = NAVY

    hdr_box = s1.shapes.add_textbox(Inches(2.4), Inches(0.20), Inches(8.4), Inches(1.25))
    tf_h = hdr_box.text_frame
    tf_h.word_wrap = True
    p1 = tf_h.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = "BMS INSTITUTE OF TECHNOLOGY & MANAGEMENT"
    r1.font.name = "Calibri"
    r1.font.size = Pt(20)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    p2 = tf_h.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = "(Autonomous Institution Under VTU)"
    r2.font.name = "Calibri"
    r2.font.size = Pt(13)
    r2.font.bold = True
    r2.font.color.rgb = DARK

    p3 = tf_h.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(4)
    r3 = p3.add_run()
    r3.text = "Yelahanka, Bengaluru - 560119"
    r3.font.name = "Calibri"
    r3.font.size = Pt(12)
    r3.font.bold = True
    r3.font.color.rgb = RED

    add_top_stripe(s1, y_in=1.65, h_in=0.10)
    add_banner(s1, "BAIP508: EVS Project Review 2", y_in=1.83, h_in=0.62, font_size=26, centered=True)

    title_box = s1.shapes.add_textbox(Inches(0.9), Inches(2.65), Inches(11.5), Inches(1.0))
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.alignment = PP_ALIGN.CENTER
    rt1 = pt.add_run()
    rt1.text = "Title: "
    rt1.font.name = "Georgia"
    rt1.font.size = Pt(22)
    rt1.font.color.rgb = RGBColor(51, 85, 51)
    rt2 = pt.add_run()
    rt2.text = "Bengaluru Carbon Footprint Tracker: Machine Learning Estimation of Daily Activities"
    rt2.font.name = "Georgia"
    rt2.font.size = Pt(20.5)
    rt2.font.bold = True
    rt2.font.underline = True
    rt2.font.color.rgb = DARK

    pres_box = s1.shapes.add_textbox(Inches(2.5), Inches(3.75), Inches(8.3), Inches(1.75))
    tf_p = pres_box.text_frame
    tf_p.word_wrap = True
    pp0 = tf_p.paragraphs[0]
    pp0.alignment = PP_ALIGN.CENTER
    pp0.space_after = Pt(10)
    rp0 = pp0.add_run()
    rp0.text = "Presented By"
    rp0.font.name = "Calibri"
    rp0.font.size = Pt(17)
    rp0.font.bold = True
    rp0.font.color.rgb = DARK

    for name, usn in [
        ("1. [Student Name 1 / Sathvik]", "USN: 1BY25AI___"),
        ("2. [Student Name 2]", "USN: 1BY25AI___"),
        ("3. [Student Name 3]", "USN: 1BY25AI___"),
    ]:
        pm = tf_p.add_paragraph()
        pm.alignment = PP_ALIGN.CENTER
        pm.space_after = Pt(5)
        rm = pm.add_run()
        rm.text = f"{name:<32}    {usn}"
        rm.font.name = "Calibri"
        rm.font.size = Pt(15)
        rm.font.bold = True
        rm.font.color.rgb = DARK

    guide_box = s1.shapes.add_textbox(Inches(2.5), Inches(5.75), Inches(8.3), Inches(1.3))
    tf_g = guide_box.text_frame
    tf_g.word_wrap = True
    pg0 = tf_g.paragraphs[0]
    pg0.alignment = PP_ALIGN.CENTER
    pg0.space_after = Pt(6)
    rg0 = pg0.add_run()
    rg0.text = "Under the guidance of"
    rg0.font.name = "Calibri"
    rg0.font.size = Pt(17)
    rg0.font.bold = True
    rg0.font.color.rgb = DARK

    pg1 = tf_g.add_paragraph()
    pg1.alignment = PP_ALIGN.CENTER
    rg1 = pg1.add_run()
    rg1.text = "[Guide Name]"
    rg1.font.name = "Calibri"
    rg1.font.size = Pt(15.5)
    rg1.font.bold = True
    rg1.font.color.rgb = NAVY

    pg2 = tf_g.add_paragraph()
    pg2.alignment = PP_ALIGN.CENTER
    rg2 = pg2.add_run()
    rg2.text = "[Designation], Department of AI&ML"
    rg2.font.name = "Calibri"
    rg2.font.size = Pt(14)
    rg2.font.color.rgb = MUTED

    add_notes(s1, (
        "Good morning everyone. Today we are presenting our EVS Review 2 project: "
        "Bengaluru Carbon Footprint Tracker using Machine Learning. It helps people in Bengaluru "
        "see how much CO2 they create from daily travel and home electricity."
    ))

    # ==========================================================================
    # SLIDE 2: CONTENT
    # ==========================================================================
    s2 = setup_content_slide(prs, "CONTENT")
    add_bullets(
        s2,
        [
            "Introduction",
            "Literature Survey",
            "Problem Statement and Objectives",
            "Proposed Methodology",
            "Implementation",
            "Result and Discussions",
            "Conclusion",
            "SDG Mapping",
            "References",
        ],
        top=1.60,
        font_size=20,
        space_after=8,
    )
    add_notes(s2, "Here is the outline of our presentation, covering the problem, our method, live app, test results, and SDG alignment.")

    # ==========================================================================
    # SLIDE 3: INTRODUCTION
    # ==========================================================================
    s3 = setup_content_slide(prs, "INTRODUCTION")
    add_bullets(
        s3,
        [
            ("What is this project?", "A simple, easy-to-use web app that calculates how much carbon dioxide (kg CO2e) a person in Bengaluru produces every day and every month."),
            ("What activities does it cover?", "Two biggest daily sources for students and working professionals: (1) daily travel to college/office plus weekend trips, and (2) monthly home electricity (BESCOM bill)."),
            ("Why did we choose Bengaluru?", "Bengaluru has heavy rush-hour traffic (Silk Board, Outer Ring Road, Whitefield). Waiting in slow traffic burns extra fuel, while taking Namma Metro or a BMTC bus cuts emissions drastically."),
            ("What makes it useful?", "Instead of showing a confusing number, the app prints a clean 'Carbon Receipt'—like a shopping bill—and lets users test 'What-If' switches to Namma Metro, BMTC bus, or carpooling."),
        ],
        top=1.55,
        width=6.6,
        font_size=15.5,
        space_after=11,
    )
    s3.shapes.add_picture(mode_chart_path, Inches(7.35), Inches(1.75), width=Inches(5.45))

    cap3 = s3.shapes.add_textbox(Inches(7.35), Inches(5.05), Inches(5.45), Inches(1.5))
    tf_c3 = cap3.text_frame
    tf_c3.word_wrap = True
    rc3 = tf_c3.text_frame.paragraphs[0].add_run() if False else tf_c3.paragraphs[0].add_run()
    rc3.text = ("Why mode choice matters: Driving a solo car emits ~8.6x more CO2 per km than taking Namma Metro, "
                "even before counting Bengaluru traffic jams.")
    rc3.font.name = "Calibri"
    rc3.font.size = Pt(13)
    rc3.font.color.rgb = MUTED

    add_notes(s3, (
        "Most people in Bengaluru know traffic and electricity cause pollution, but we never see our personal numbers. "
        "Our app takes your daily travel distance, traffic hours, vehicle age, and BESCOM electricity units, and gives you an "
        "itemized Carbon Receipt along with easy ways to lower it."
    ))

    # ==========================================================================
    # SLIDE 4: LITERATURE SURVEY - LIMITATIONS OF EXISTING SYSTEMS
    # ==========================================================================
    s4 = setup_content_slide(prs, "LITERATURE SURVEY")
    sub4 = s4.shapes.add_textbox(Inches(0.50), Inches(1.42), Inches(12.0), Inches(0.4))
    r_sub4 = sub4.text_frame.paragraphs[0].add_run()
    r_sub4.text = "- Limitations of the existing system"
    r_sub4.font.name = "Calibri"
    r_sub4.font.size = Pt(17)
    r_sub4.font.bold = True
    r_sub4.font.color.rgb = DARK

    tbl_shape = s4.shapes.add_table(5, 3, Inches(0.55), Inches(1.90), Inches(12.22), Inches(4.75))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(3.15)
    tbl.columns[1].width = Inches(3.45)
    tbl.columns[2].width = Inches(5.62)

    headers = ["Existing System", "How It Works", "What Is Missing (Limitations)"]
    for c_idx, h in enumerate(headers):
        style_table_cell(tbl.cell(0, c_idx), h, font_size=14.5, bold=True, color=WHITE, bg_color=NAVY)

    table_data = [
        ("Foreign Carbon Calculators", "Uses US or European averages for cars and power grids",
         "Gives wrong results for India. They do not include two-wheelers, auto-rickshaws, Namma Metro, BMTC buses, or Karnataka's power mix."),
        ("Basic Formula Spreadsheets", "Only multiplies Distance × Fixed Number",
         "Treats 10 km on an empty road the same as 10 km stuck in Silk Board traffic, and ignores whether a vehicle is brand new or 10 years old."),
        ("Separate Travel / Bill Apps", "Tracks only petrol spending or only the home power bill",
         "Never combines travel and home electricity in one place, and forgets to divide the home power bill by the number of people living in the house."),
        ("Complex AI-Only Models", "Predicts one total number using a hidden ML model",
         "Cannot explain why the number is high, gives no receipt breakdown, and stops working if the ML model fails to load."),
    ]
    for r_idx, row_vals in enumerate(table_data, start=1):
        bg = ALT_ROW if r_idx % 2 == 0 else WHITE
        for c_idx, val in enumerate(row_vals):
            style_table_cell(tbl.cell(r_idx, c_idx), val, font_size=13, bold=(c_idx == 0), color=DARK, bg_color=bg)

    add_notes(s4, (
        "When we checked existing carbon calculators, we found four clear problems: foreign apps don't know Indian transport like autos or Metro; "
        "simple spreadsheets ignore traffic jams and vehicle age; bill apps don't split electricity per person; and AI-only models don't explain the breakdown."
    ))

    # ==========================================================================
    # SLIDE 5: LITERATURE SURVEY - OUTCOME
    # ==========================================================================
    s5 = setup_content_slide(prs, "LITERATURE SURVEY")
    sub5 = s5.shapes.add_textbox(Inches(0.50), Inches(1.42), Inches(12.0), Inches(0.4))
    r_sub5 = sub5.text_frame.paragraphs[0].add_run()
    r_sub5.text = "- Outcome of the literature survey"
    r_sub5.font.name = "Calibri"
    r_sub5.font.size = Pt(17)
    r_sub5.font.bold = True
    r_sub5.font.color.rgb = DARK

    add_bullets(
        s5,
        [
            ("1. Use Official Indian Numbers:", "To get believable results in Bengaluru, we must use the Central Electricity Authority (CEA) Southern Grid value (0.716 kg CO2e per kWh for BESCOM power) and Indian vehicle emission factors (ARAI)."),
            ("2. Include Real Bengaluru Traffic & Vehicle Age:", "Slow rush-hour traffic wastes fuel while idling (+15% to +35% extra CO2), and older vehicles pollute more (+2% per year). Including these makes estimates realistic."),
            ("3. Split Home Electricity Fairly:", "A 200 kWh home bill shared by 4 family members means 50 kWh per person. Dividing by household size gives each user's fair personal share."),
            ("4. Combine Formulas + Machine Learning + Clear Advice:", "Using standard formulas alongside an ML model gives both accuracy and transparency—and adding a 'What-If' simulator helps users actually reduce their emissions."),
        ],
        top=2.00,
        font_size=16,
        space_after=12,
    )
    add_notes(s5, (
        "From our survey, we learned four design rules: use real Indian BESCOM and ARAI numbers, add penalties for rush-hour traffic and older vehicles, "
        "divide the electricity bill per person, and pair clear formulas with Machine Learning so users always get trustworthy answers."
    ))

    # ==========================================================================
    # SLIDE 6: PROBLEM STATEMENT AND OBJECTIVES
    # ==========================================================================
    s6 = setup_content_slide(prs, "PROBLEM STATEMENT AND OBJECTIVES")
    ps_box = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.50), Inches(12.22), Inches(1.18))
    ps_box.fill.solid()
    ps_box.fill.fore_color.rgb = LIGHT_BG
    ps_box.line.color.rgb = BLUE
    ps_box.line.width = Pt(1.4)
    tf_ps = ps_box.text_frame
    tf_ps.word_wrap = True
    tf_ps.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_ps.margin_left = Inches(0.18)
    tf_ps.margin_right = Inches(0.18)
    p_ps = tf_ps.paragraphs[0]
    r_ps1 = p_ps.add_run()
    r_ps1.text = "Problem Statement: "
    r_ps1.font.name = "Calibri"
    r_ps1.font.size = Pt(15.5)
    r_ps1.font.bold = True
    r_ps1.font.color.rgb = NAVY
    r_ps2 = p_ps.add_run()
    r_ps2.text = ("People living in Bengaluru have no simple, local tool to measure how their daily commute, traffic delays, vehicle age, "
                  "and shared home electricity add up to monthly carbon emissions—or to see how much CO2 they can save by switching to public transport.")
    r_ps2.font.name = "Calibri"
    r_ps2.font.size = Pt(15.5)
    r_ps2.font.color.rgb = DARK

    obj_hdr = s6.shapes.add_textbox(Inches(0.55), Inches(2.82), Inches(12.0), Inches(0.4))
    r_oh = obj_hdr.text_frame.paragraphs[0].add_run()
    r_oh.text = "Main Objectives of Our Project:"
    r_oh.font.name = "Calibri"
    r_oh.font.size = Pt(16.5)
    r_oh.font.bold = True
    r_oh.font.color.rgb = NAVY

    add_bullets(
        s6,
        [
            ("Measure Daily & Monthly Emissions:", "Calculate kg CO2e per day, month, and year across 7 local travel modes (Walk/Cycle, Metro, BMTC, Auto, 2-Wheeler, Car, Cab) and BESCOM home power."),
            ("Account for Traffic & Vehicle Wear:", "Adjust commute emissions using rush-hour trip share (up to +35% in gridlock) and vehicle age (+2% per year, max +30%), while keeping Metro at 0% traffic penalty."),
            ("Build & Test a Reliable ML Model:", "Train a Gradient Boosting regression model on 5,000 realistic Bengaluru commuter profiles (80% training, 20% testing) with a safe formula-based backup."),
            ("Make Results Easy to Understand:", "Show a printable 'Carbon Receipt', compare 'What-If' switches (Metro, Bus, Carpool, EV), validate all inputs, and protect user accounts with login."),
        ],
        top=3.26,
        height=3.65,
        font_size=15.5,
        space_after=9,
    )
    add_notes(s6, (
        "Our goal is straightforward: give Bengaluru students and commuters an honest, local way to measure their carbon footprint, "
        "model real traffic and home electricity, test Machine Learning prediction alongside standard formulas, and clearly show how switching modes saves CO2."
    ))

    # ==========================================================================
    # SLIDE 7: PROPOSED METHODOLOGY
    # ==========================================================================
    s7 = setup_content_slide(prs, "PROPOSED METHODOLOGY")
    sub7 = s7.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(12.0), Inches(0.35))
    r_sub7 = sub7.text_frame.paragraphs[0].add_run()
    r_sub7.text = "How Our System Works (Step-by-Step):"
    r_sub7.font.name = "Calibri"
    r_sub7.font.size = Pt(16)
    r_sub7.font.bold = True
    r_sub7.font.color.rgb = DARK

    s7.shapes.add_picture(diagram_path, Inches(0.55), Inches(1.80), width=Inches(12.22))

    add_bullets(
        s7,
        [
            ("Step 1 — Data Creation (dataset_generator.py):", "Because public individual commute diaries are not available, we generated 5,000 realistic Bengaluru profiles combining mode probabilities, distances, rush-hour traffic, and BESCOM kWh."),
            ("Step 2 — Data Cleaning & Features (ml_engine.py):", "Input checks block negative values and division by zero. We create helpful features like per-person kWh, total monthly km, and traffic exposure, then scale numbers and encode modes."),
            ("Step 3 — Dual Engine (Formula + ML):", "A Gradient Boosting model (150 trees, depth 4) predicts monthly CO2e and confidence range. If the ML file is ever missing, the formula calculator (calculator.py) takes over automatically."),
        ],
        top=4.55,
        height=2.35,
        font_size=14.8,
        space_after=8,
    )
    add_notes(s7, (
        "Here is our 4-step workflow. First, the user enters travel and electricity details—or picks one of 5 ready-made presets. "
        "Second, we validate inputs and compute monthly km and per-person power. Third, both our formula calculator and Gradient Boosting ML model run. "
        "Finally, the app draws charts, prints the Carbon Receipt, and simulates What-If alternatives."
    ))

    # ==========================================================================
    # SLIDE 8: IMPLEMENTATION (PART 1 - TECH STACK & CODE MODULES)
    # ==========================================================================
    s8 = setup_content_slide(prs, "IMPLEMENTATION")
    sub8 = s8.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(12.0), Inches(0.35))
    r_sub8 = sub8.text_frame.paragraphs[0].add_run()
    r_sub8.text = "- Tools, Technologies, and Project Modules"
    r_sub8.font.name = "Calibri"
    r_sub8.font.size = Pt(16.5)
    r_sub8.font.bold = True
    r_sub8.font.color.rgb = DARK

    add_info_card(
        s8, 0.55, 1.90, 5.95, 2.30,
        "1. Backend, Factors & Safety (Python + FastAPI)",
        "• config.py: Stores CEA BESCOM factor (0.716 kg/kWh), 7 transport modes, traffic penalties, and 5 Bengaluru presets.\n"
        "• calculator.py: Computes commute, other travel, electricity share, What-If savings, and trees needed.\n"
        "• Input Safety: Blocks negative distances, days > 31, and household members < 1 (prevents divide-by-zero errors)."
    )
    add_info_card(
        s8, 6.80, 1.90, 6.05, 2.30,
        "2. Machine Learning & Testing (Scikit-Learn)",
        "• ml_engine.py: Trains GradientBoostingRegressor (80/20 split), saves carbon_regressor.joblib, and returns 95% confidence ranges.\n"
        "• evaluate_model.py: Checks R², MAE, RMSE, MAPE, plus accuracy & precision for carbon tiers.\n"
        "• tests/: Automated tests covering formulas, edge cases, ML fallback, API endpoints, and user login."
    )
    add_info_card(
        s8, 0.55, 4.42, 5.95, 2.35,
        "3. User Interface & Companion Apps",
        "• FastAPI Web App (index.html + app.js): Mobile-friendly form, Chart.js doughnut & bar charts, and printable Carbon Receipt.\n"
        "• Login Portal (auth.py + login.html): SQLite database, bcrypt encrypted passwords, and signed session cookies.\n"
        "• Extra Interfaces: Companion Streamlit dashboard (streamlit_app.py) and terminal CLI tool (cli.py)."
    )
    add_info_card(
        s8, 6.80, 4.42, 6.05, 2.35,
        "4. Ready-Made Demo Profiles (For Live Review)",
        "• Whitefield IT Professional (Solo Car in Silk Board traffic)\n"
        "• Indiranagar Commuter (Namma Metro Purple Line)\n"
        "• Electronic City Rider (125cc Petrol Scooter)\n"
        "• Koramangala College Student (BMTC Bus + Walking)\n"
        "• HSR Layout Freelancer (Work-from-Home + Higher AC Power)"
    )

    add_notes(s8, (
        "We organized the project cleanly into Python modules. config.py holds all official Bengaluru numbers, calculator.py runs the math and What-If comparisons, "
        "ml_engine.py handles training and prediction, auth.py secures user login with SQLite and bcrypt, and app.py serves the FastAPI web app."
    ))

    # ==========================================================================
    # SLIDE 9: IMPLEMENTATION (PART 2 - KEY USER FEATURES & SCREENSHOTS)
    # ==========================================================================
    s9 = setup_content_slide(prs, "IMPLEMENTATION")
    sub9 = s9.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(12.0), Inches(0.35))
    r_sub9 = sub9.text_frame.paragraphs[0].add_run()
    r_sub9.text = "- Key Features Built in the Working Prototype"
    r_sub9.font.name = "Calibri"
    r_sub9.font.size = Pt(16.5)
    r_sub9.font.bold = True
    r_sub9.font.color.rgb = DARK

    add_bullets(
        s9,
        [
            ("Itemized 'Carbon Receipt':", "Displays commute, weekend travel, and per-person BESCOM electricity in a thermal receipt layout, plus trees needed to offset and a 1-click Print / Save button."),
            ("'What-If' Commute Simulator:", "Automatically compares the user's current commute against Namma Metro, BMTC Bus, Carpooling (2 people), EV Scooter, and Walking/Cycling—showing kg CO2 and trees saved."),
            ("Honest ML Disclosure & Benchmarks:", "Compares the user's footprint with Bengaluru (135 kg), India (160 kg), and Global (390 kg) monthly averages, and clearly labels the ML output as trained on simulated data."),
            ("Secure Login & Quick Viva Account:", "Users can create an account or sign in via /login using an instant demo account (student@bengaluru.edu)."),
        ],
        left=0.55,
        top=1.90,
        width=6.75,
        height=4.95,
        font_size=15,
        space_after=11,
    )

    card1 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.55), Inches(1.90), Inches(5.27), Inches(2.30))
    card1.fill.solid()
    card1.fill.fore_color.rgb = LIGHT_BG
    card1.line.color.rgb = NAVY
    card1.line.width = Pt(1.5)
    tf_c1 = card1.text_frame
    tf_c1.word_wrap = True
    tf_c1.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_c1 = tf_c1.paragraphs[0]
    p_c1.alignment = PP_ALIGN.CENTER
    rc1 = p_c1.add_run()
    rc1.text = "[Paste App Screenshot 1 Here]\nMain Dashboard (http://127.0.0.1:8000)\nInput Form + Breakdown Doughnut + What-If Chart"
    rc1.font.name = "Calibri"
    rc1.font.size = Pt(13)
    rc1.font.bold = True
    rc1.font.color.rgb = NAVY

    card2 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.55), Inches(4.42), Inches(5.27), Inches(2.30))
    card2.fill.solid()
    card2.fill.fore_color.rgb = LIGHT_BG
    card2.line.color.rgb = BLUE
    card2.line.width = Pt(1.5)
    tf_c2 = card2.text_frame
    tf_c2.word_wrap = True
    tf_c2.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_c2 = tf_c2.paragraphs[0]
    p_c2.alignment = PP_ALIGN.CENTER
    rc2 = p_c2.add_run()
    rc2.text = "[Paste App Screenshot 2 Here]\nThermal Carbon Receipt & Login Page (/login)"
    rc2.font.name = "Calibri"
    rc2.font.size = Pt(13)
    rc2.font.bold = True
    rc2.font.color.rgb = NAVY

    add_notes(s9, (
        "On the user side, we focused on clarity. Every calculation updates the charts, prints a clean Carbon Receipt, "
        "and shows practical What-If savings. We also included a working login page and benchmark bars so users can see how they compare to the Bengaluru average of 135 kg per month."
    ))

    # ==========================================================================
    # SLIDE 10: RESULT AND DISCUSSION (PART 1 - MODEL EVALUATION)
    # ==========================================================================
    s10 = setup_content_slide(prs, "RESULT AND DISCUSSION")
    sub10 = s10.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(12.0), Inches(0.35))
    r_sub10 = sub10.text_frame.paragraphs[0].add_run()
    r_sub10.text = "- Machine Learning Model Accuracy & Tier Classification Results (1,000 Test Samples)"
    r_sub10.font.name = "Calibri"
    r_sub10.font.size = Pt(16)
    r_sub10.font.bold = True
    r_sub10.font.color.rgb = DARK

    add_info_card(
        s10, 0.55, 1.90, 5.75, 2.25,
        "How Accurate Are the Number Predictions? (Regression)",
        "• R² Score = 98.74% (0.9874): Model captures 98.7% of emission patterns.\n"
        "• Mean Absolute Error (MAE) = 3.99 kg CO2e: On average, predictions are within ~4 kg of the true monthly value.\n"
        "• Average % Error (MAPE) = 4.26% | RMSE = 8.19 kg.\n"
        "• 90.30% of test predictions fall within ±10% of the actual value."
    )
    add_info_card(
        s10, 0.55, 4.35, 5.75, 2.40,
        "What Does the Model Learn Drives Emissions Most?",
        "• Home Electricity per Person: 43.97% impact share (biggest factor!).\n"
        "• Driving a Personal Car: 16.51% impact share.\n"
        "• Monthly Commute Distance (km): 15.44% impact share.\n"
        "• Frequent Cab Rides: 13.85% | Vehicle Age: 4.61%.\n"
        "Takeaway: Both home power habits and car usage matter almost equally."
    )

    # Right side: Tier Classification Summary + Table
    cls_hdr = s10.shapes.add_textbox(Inches(6.55), Inches(1.90), Inches(6.25), Inches(1.15))
    tf_ch = cls_hdr.text_frame
    tf_ch.word_wrap = True
    p_ch0 = tf_ch.paragraphs[0]
    r_ch0 = p_ch0.add_run()
    r_ch0.text = "Carbon Footprint Category Results (Classification):"
    r_ch0.font.name = "Calibri"
    r_ch0.font.size = Pt(15)
    r_ch0.font.bold = True
    r_ch0.font.color.rgb = NAVY

    p_ch1 = tf_ch.add_paragraph()
    p_ch1.space_before = Pt(4)
    r_ch1 = p_ch1.add_run()
    r_ch1.text = ("We group monthly totals into 4 easy labels (Low, Moderate, High, Critical). "
                  "Overall Accuracy = 97.20% | Weighted Precision = 97.22% | Macro F1 = 96.65%.")
    r_ch1.font.name = "Calibri"
    r_ch1.font.size = Pt(13.5)
    r_ch1.font.color.rgb = DARK

    t10_shape = s10.shapes.add_table(5, 5, Inches(6.55), Inches(3.15), Inches(6.25), Inches(3.20))
    t10 = t10_shape.table
    for i, w in enumerate([2.15, 1.0, 1.0, 1.0, 1.1]):
        t10.columns[i].width = Inches(w)

    for c_idx, h in enumerate(["Footprint Tier", "Precision", "Recall", "F1-Score", "Samples"]):
        style_table_cell(t10.cell(0, c_idx), h, font_size=12, bold=True, color=WHITE, bg_color=NAVY,
                         align=PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT)

    for r_idx, row_vals in enumerate([
        ("Low (< 60 kg/mo)", "98.7%", "96.4%", "0.975", "388"),
        ("Moderate (60–140)", "96.4%", "98.5%", "0.974", "461"),
        ("High (140–240)", "95.8%", "94.8%", "0.953", "96"),
        ("Critical (> 240 kg)", "96.4%", "96.4%", "0.964", "55"),
    ], start=1):
        bg = ALT_ROW if r_idx % 2 == 0 else WHITE
        for c_idx, val in enumerate(row_vals):
            style_table_cell(t10.cell(r_idx, c_idx), val, font_size=12, bold=(c_idx == 0), color=DARK, bg_color=bg,
                             align=PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT)

    add_notes(s10, (
        "We tested our model on 1,000 unseen sample profiles—20% of our dataset. "
        "For exact kg predictions, it reached an R-squared of 98.74% with an average error of just 3.99 kg per month. "
        "When sorting users into Low, Moderate, High, or Critical footprint categories, it achieved 97.2% accuracy and 97.2% precision."
    ))

    # ==========================================================================
    # SLIDE 11: RESULT AND DISCUSSION (PART 2 - DEMO INSIGHTS & CHARTS)
    # ==========================================================================
    s11 = setup_content_slide(prs, "RESULT AND DISCUSSION")
    sub11 = s11.shapes.add_textbox(Inches(0.55), Inches(1.42), Inches(12.0), Inches(0.35))
    r_sub11 = sub11.text_frame.paragraphs[0].add_run()
    r_sub11.text = "- Sample Bengaluru Case Study & What-If Savings"
    r_sub11.font.name = "Calibri"
    r_sub11.font.size = Pt(16)
    r_sub11.font.bold = True
    r_sub11.font.color.rgb = DARK

    s11.shapes.add_picture(results_chart_path, Inches(0.55), Inches(1.85), width=Inches(12.22))

    add_info_card(
        s11, 0.55, 5.18, 5.95, 1.68,
        "Whitefield IT Commuter Example (Before Switching)",
        "18 km solo car (22 days, 85% rush hour, 6-yr car) + 35 km/wk cab + 260 kWh power shared by 2 people.\n"
        "Total = 299.53 kg CO2e/month (9.84 kg/day) — Needs 172 trees/year to offset! (Over 2x the Bengaluru average)."
    )
    add_info_card(
        s11, 6.80, 5.18, 6.02, 1.68,
        "What Happens When They Switch? (Savings)",
        "• Switch to Namma Metro: Commute drops from 178.4 kg to 14.3 kg/mo (saves 164.1 kg — 92.0% cut!).\n"
        "• Switch to BMTC Bus: Drops to 22.2 kg/mo (87.6% cut) | Carpool (2 people): Drops to 61.4 kg/mo (65.6% cut)."
    )

    add_notes(s11, (
        "Let's look at a real example from our demo preset: a Whitefield professional driving 18 km alone in heavy rush-hour traffic. "
        "Their monthly footprint hits 299.5 kg CO2e, which requires 172 trees a year to offset. "
        "Just switching their office commute to Namma Metro cuts their commute emissions by 92%, saving over 164 kg of CO2 every single month."
    ))

    # ==========================================================================
    # SLIDE 12: CONCLUSION
    # ==========================================================================
    s12 = setup_content_slide(prs, "CONCLUSION")
    add_bullets(
        s12,
        [
            ("What We Built:", "A working, full-stack Bengaluru Carbon Footprint Tracker with a formula engine, a trained Gradient Boosting ML model, a printable Carbon Receipt, a What-If simulator, and a secure login page."),
            ("What We Achieved:", "Included local BESCOM grid power (0.716 kg/kWh), Bengaluru traffic delays, and vehicle ageing. Our ML model reached 98.74% R² (3.99 kg error) and 97.20% category accuracy, backed by a safe formula fallback."),
            ("Honest Limitations:", "Right now, our ML model is trained on 5,000 simulated Bengaluru profiles rather than real commuter survey diaries, and electricity uses a fixed yearly average instead of time-of-day solar rates."),
            ("Future Upgrades:", "Collect real campus/commuter survey data, compare Random Forest vs. Gradient Boosting vs. XGBoost, add a BESCOM Rs.-bill-to-kWh converter, EV car mode, and monthly history tracking per logged-in user."),
        ],
        top=1.60,
        font_size=16,
        space_after=13,
    )
    add_notes(s12, (
        "In conclusion, we built a working prototype tailored to Bengaluru's traffic and electricity grid. "
        "We also kept the system honest by labeling the ML dataset as simulated and providing a reliable formula backup. "
        "Next, we can gather real student survey data and let logged-in users track their monthly progress over time."
    ))

    # ==========================================================================
    # SLIDE 13: SDG MAPPING
    # ==========================================================================
    s13 = setup_content_slide(prs, "SDG MAPPING", include_footer=False)
    sdgs = [
        ("SDG 13\nClimate Action", SDG_13, WHITE,
         "Direct Connection: Helps Bengaluru residents measure personal greenhouse gas emissions (kg CO2e) from daily travel and home electricity, and shows exact reductions in kg CO2e and trees saved."),
        ("SDG 11\nSustainable Cities", SDG_11, WHITE,
         "Direct Connection: Encourages cleaner urban mobility by showing the clear carbon savings of choosing Namma Metro (BMRCL), BMTC buses, carpooling, walking, or cycling over solo cars."),
        ("SDG 12\nResp. Consumption", SDG_12, WHITE,
         "Direct Connection: Prints daily fuel and power usage as an itemized 'Carbon Receipt', making hidden energy waste visible so people batch errands and reduce unnecessary appliance use."),
        ("SDG 7\nClean Energy", SDG_7, DARK,
         "Direct Connection: Highlights home electricity as the #1 driver (43.97% impact) in our model, recommending BEE 5-star appliances, rooftop solar net-metering, and electric two-wheelers."),
    ]

    y_pos = 1.62
    for badge_txt, bg_col, fg_col, desc in sdgs:
        badge = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(y_pos), Inches(2.25), Inches(1.12))
        badge.fill.solid()
        badge.fill.fore_color.rgb = bg_col
        badge.line.fill.background()
        tf_b = badge.text_frame
        tf_b.word_wrap = True
        tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
        pb = tf_b.paragraphs[0]
        pb.alignment = PP_ALIGN.CENTER
        rb = pb.add_run()
        rb.text = badge_txt
        rb.font.name = "Calibri"
        rb.font.size = Pt(14)
        rb.font.bold = True
        rb.font.color.rgb = fg_col

        desc_box = s13.shapes.add_textbox(Inches(3.00), Inches(y_pos), Inches(9.80), Inches(1.12))
        tf_d = desc_box.text_frame
        tf_d.word_wrap = True
        tf_d.vertical_anchor = MSO_ANCHOR.MIDDLE
        pd_ = tf_d.paragraphs[0]
        lead, rest = desc.split(": ", 1)
        rl = pd_.add_run()
        rl.text = lead + ": "
        rl.font.name = "Calibri"
        rl.font.size = Pt(15)
        rl.font.bold = True
        rl.font.color.rgb = NAVY
        rr = pd_.add_run()
        rr.text = rest
        rr.font.name = "Calibri"
        rr.font.size = Pt(15)
        rr.font.color.rgb = DARK

        y_pos += 1.32

    add_notes(s13, (
        "Our project directly connects to four UN Sustainable Development Goals: SDG 13 (Climate Action) by measuring personal CO2, "
        "SDG 11 (Sustainable Cities) by promoting Metro and BMTC, SDG 12 (Responsible Consumption) through the Carbon Receipt, "
        "and SDG 7 (Clean Energy) by encouraging efficient appliances, rooftop solar, and EVs."
    ))

    # ==========================================================================
    # SLIDE 14: REFERENCES (IEEE FORMAT)
    # ==========================================================================
    s14 = setup_content_slide(prs, "REFERENCES (IEEE FORMAT)")
    refs = [
        "[1] Central Electricity Authority (CEA), CO2 Baseline Database for the Indian Power Sector — User Guide (Version 19.0), Ministry of Power, Government of India, New Delhi, India.",
        "[2] Automotive Research Association of India (ARAI), Emission Factor Development for Indian Vehicles, Air Quality Monitoring Project, Pune, India.",
        "[3] Intergovernmental Panel on Climate Change (IPCC), 2006 IPCC Guidelines for National Greenhouse Gas Inventories (Mobile Combustion & Stationary Energy), Geneva, Switzerland.",
        "[4] Bureau of Energy Efficiency (BEE) & India GHG Program, Methodology for Scope 1 and Scope 2 Urban Transport and Electricity Accounting in India, New Delhi, India.",
        "[5] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[6] S. Ramírez, FastAPI: Modern, Fast Web Framework for Building APIs with Python. [Online]. Available: https://fastapi.tiangolo.com/",
        "[7] United Nations, Transforming Our World: The 2030 Agenda for Sustainable Development (SDGs 7, 11, 12, and 13), UN Dept. of Economic and Social Affairs, 2015.",
    ]
    tb14 = s14.shapes.add_textbox(Inches(0.60), Inches(1.62), Inches(12.1), Inches(5.15))
    tf14 = tb14.text_frame
    tf14.word_wrap = True
    for idx, ref in enumerate(refs):
        p = tf14.paragraphs[0] if idx == 0 else tf14.add_paragraph()
        p.space_after = Pt(10)
        p.line_spacing = 1.15
        r = p.add_run()
        r.text = ref
        r.font.name = "Calibri"
        r.font.size = Pt(14.5)
        r.font.color.rgb = DARK

    add_notes(s14, "These are the official Indian emission databases, IPCC guidelines, Python frameworks, and UN SDG documents used in our project. Thank you!")

    prs.save(OUTPUT_PPTX)
    print(f"Presentation saved successfully to: {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_pptx()
