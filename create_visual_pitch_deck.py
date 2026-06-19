#!/usr/bin/env python3
"""Generate a visually-rich, condensed sales pitch deck for PRISM (8 slides max)."""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# Colors
PRIMARY = RGBColor(102, 126, 234)    # #667eea
PRIMARY_DARK = RGBColor(118, 75, 162)  # #764ba2
ACCENT = RGBColor(240, 147, 251)    # #f093fb
WHITE = RGBColor(255, 255, 255)
DARK_GRAY = RGBColor(26, 32, 44)
LIGHT_GRAY = RGBColor(243, 244, 246)
GREEN = RGBColor(34, 197, 94)
YELLOW = RGBColor(234, 179, 8)
RED = RGBColor(239, 68, 68)

def add_bg(slide, color=WHITE):
    """Add background color."""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header_bar(slide, title, subtitle=""):
    """Add colored header bar with title."""
    header = slide.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(1.2))
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY
    header.line.color.rgb = PRIMARY

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.15), Inches(9), Inches(0.6))
    tf = title_box.text_frame
    tf.text = title
    p = tf.paragraphs[0]
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.75), Inches(9), Inches(0.35))
        stf = sub_box.text_frame
        stf.text = subtitle
        sp = stf.paragraphs[0]
        sp.font.size = Pt(14)
        sp.font.color.rgb = ACCENT

def add_accent_bar(slide, y_pos=Inches(1.2)):
    """Add pink accent bar."""
    accent = slide.shapes.add_shape(1, Inches(0), y_pos, prs.slide_width, Inches(0.08))
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT
    accent.line.color.rgb = ACCENT

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 1: TITLE SLIDE
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, LIGHT_GRAY)

# Background shape with gradient effect
bg_shape = slide.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(4))
bg_shape.fill.solid()
bg_shape.fill.fore_color.rgb = PRIMARY
bg_shape.line.color.rgb = PRIMARY

accent_shape = slide.shapes.add_shape(1, Inches(0), Inches(4), prs.slide_width, Inches(0.2))
accent_shape.fill.solid()
accent_shape.fill.fore_color.rgb = ACCENT
accent_shape.line.color.rgb = ACCENT

# Emoji icon
emoji_box = slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(1.5), Inches(1.5))
emoji_box.text_frame.text = "🔮"
emoji_box.text_frame.paragraphs[0].font.size = Pt(120)

# Main title
title_box = slide.shapes.add_textbox(Inches(3.5), Inches(1), Inches(5), Inches(1.2))
tf = title_box.text_frame
tf.word_wrap = True
tf.text = "PRISM"
tf.paragraphs[0].font.size = Pt(72)
tf.paragraphs[0].font.bold = True
tf.paragraphs[0].font.color.rgb = WHITE

# Subtitle
sub_box = slide.shapes.add_textbox(Inches(3.5), Inches(2.2), Inches(5.5), Inches(1.5))
stf = sub_box.text_frame
stf.word_wrap = True
stf.text = "Trusted AI\nVerified Sources\nFull Transparency"
for p in stf.paragraphs:
    p.font.size = Pt(28)
    p.font.color.rgb = ACCENT
    p.font.bold = True

# Tagline
tag_box = slide.shapes.add_textbox(Inches(1), Inches(5.5), Inches(8), Inches(2))
ttf = tag_box.text_frame
ttf.word_wrap = True
ttf.text = "Enterprise-grade AI with groundedness scoring, security guardrails, and human approval gates"
ttf.paragraphs[0].font.size = Pt(20)
ttf.paragraphs[0].font.color.rgb = DARK_GRAY
ttf.paragraphs[0].alignment = PP_ALIGN.CENTER

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 2: THE PROBLEM (Visual)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_header_bar(slide, "The Problem", "Current AI Systems")
add_accent_bar(slide)

# Left column - Problem icons
problems = [
    ("🚨", "Hallucinations", "Confident\nbut wrong"),
    ("🔗", "Fragmented Data", "Incomplete\nanswers"),
    ("🛑", "No Guardrails", "Uncontrolled\noutputs"),
]

x_positions = [0.8, 3.5, 6.2]
for x, (emoji, title, desc) in zip(x_positions, problems):
    # Icon circle
    circle = slide.shapes.add_shape(1, Inches(x), Inches(1.8), Inches(1.2), Inches(1.2))
    circle.fill.solid()
    circle.fill.fore_color.rgb = RGBColor(255, 240, 245)
    circle.line.color.rgb = RED
    circle.line.width = Pt(2)

    # Emoji
    emoji_box = slide.shapes.add_textbox(Inches(x), Inches(1.9), Inches(1.2), Inches(1))
    emoji_box.text_frame.text = emoji
    emoji_box.text_frame.paragraphs[0].font.size = Pt(48)
    emoji_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Title
    title_box = slide.shapes.add_textbox(Inches(x - 0.3), Inches(3.2), Inches(1.8), Inches(0.6))
    title_box.text_frame.text = title
    title_box.text_frame.paragraphs[0].font.size = Pt(14)
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
    title_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Description
    desc_box = slide.shapes.add_textbox(Inches(x - 0.4), Inches(3.9), Inches(2), Inches(0.8))
    desc_box.text_frame.word_wrap = True
    desc_box.text_frame.text = desc
    desc_box.text_frame.paragraphs[0].font.size = Pt(11)
    desc_box.text_frame.paragraphs[0].font.color.rgb = RGBColor(100, 100, 100)
    desc_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# Big statement at bottom
statement_box = slide.shapes.add_textbox(Inches(1), Inches(5.2), Inches(8), Inches(1.8))
stf = statement_box.text_frame
stf.word_wrap = True
stf.text = "Enterprise teams can't trust current AI systems. \nThey need verified answers with full audit trails."
stf.paragraphs[0].font.size = Pt(22)
stf.paragraphs[0].font.bold = True
stf.paragraphs[0].font.color.rgb = PRIMARY
stf.paragraphs[0].alignment = PP_ALIGN.CENTER

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 3: THE SOLUTION (Visual Architecture)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_header_bar(slide, "PRISM Solution", "Multi-Agent Orchestration")
add_accent_bar(slide)

# User input box
user_box = slide.shapes.add_shape(1, Inches(1.5), Inches(1.5), Inches(2), Inches(0.6))
user_box.fill.solid()
user_box.fill.fore_color.rgb = RGBColor(200, 220, 255)
user_box.line.color.rgb = PRIMARY
user_box.line.width = Pt(2)
user_tf = user_box.text_frame
user_tf.text = "👤 User Question"
user_tf.paragraphs[0].font.size = Pt(14)
user_tf.paragraphs[0].font.bold = True
user_tf.paragraphs[0].alignment = PP_ALIGN.CENTER

# Arrow down
arrow1 = slide.shapes.add_connector(1, Inches(2.5), Inches(2.1), Inches(2.5), Inches(2.5))
arrow1.line.color.rgb = PRIMARY
arrow1.line.width = Pt(3)

# Orchestrator box
orch_box = slide.shapes.add_shape(1, Inches(1.2), Inches(2.5), Inches(2.6), Inches(0.8))
orch_box.fill.solid()
orch_box.fill.fore_color.rgb = PRIMARY
orch_box.line.color.rgb = PRIMARY
orch_tf = orch_box.text_frame
orch_tf.text = "🧠 PrismOrchestrator"
orch_tf.paragraphs[0].font.size = Pt(13)
orch_tf.paragraphs[0].font.bold = True
orch_tf.paragraphs[0].font.color.rgb = WHITE
orch_tf.paragraphs[0].alignment = PP_ALIGN.CENTER

# Three specialist agents below
agents = [
    ("📊 SQL\nAgent", 0.3),
    ("🔍 RAG\nAgent", 3.2),
    ("📰 News\nAgent", 6.1),
]

for agent_text, x_pos in agents:
    # Agent box
    agent_box = slide.shapes.add_shape(1, Inches(x_pos), Inches(3.8), Inches(1.8), Inches(1))
    agent_box.fill.solid()
    agent_box.fill.fore_color.rgb = RGBColor(230, 240, 255)
    agent_box.line.color.rgb = PRIMARY
    agent_box.line.width = Pt(2)

    atf = agent_box.text_frame
    atf.text = agent_text
    atf.paragraphs[0].font.size = Pt(12)
    atf.paragraphs[0].font.bold = True
    atf.paragraphs[0].font.color.rgb = PRIMARY
    atf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Arrow from orchestrator
    arrow = slide.shapes.add_connector(1, Inches(2.5), Inches(3.3), Inches(x_pos + 0.9), Inches(3.8))
    arrow.line.color.rgb = PRIMARY
    arrow.line.width = Pt(2)

# Validation & Scoring box
val_box = slide.shapes.add_shape(1, Inches(2), Inches(5.3), Inches(6), Inches(0.7))
val_box.fill.solid()
val_box.fill.fore_color.rgb = RGBColor(240, 250, 240)
val_box.line.color.rgb = GREEN
val_box.line.width = Pt(2)
vtf = val_box.text_frame
vtf.text = "✓ Validation & Groundedness Scoring  •  Source Attribution  •  Audit Trail"
vtf.paragraphs[0].font.size = Pt(12)
vtf.paragraphs[0].font.bold = True
vtf.paragraphs[0].font.color.rgb = GREEN
vtf.paragraphs[0].alignment = PP_ALIGN.CENTER

# Result box
result_box = slide.shapes.add_shape(1, Inches(2), Inches(6.4), Inches(6), Inches(0.8))
result_box.fill.solid()
result_box.fill.fore_color.rgb = RGBColor(240, 245, 255)
result_box.line.color.rgb = PRIMARY
result_box.line.width = Pt(3)
rtf = result_box.text_frame
rtf.text = "✨ 🟢 Verified Answer + Sources + Confidence Score"
rtf.paragraphs[0].font.size = Pt(14)
rtf.paragraphs[0].font.bold = True
rtf.paragraphs[0].font.color.rgb = PRIMARY
rtf.paragraphs[0].alignment = PP_ALIGN.CENTER

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 4: KEY FEATURES (Visual Grid)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_header_bar(slide, "Why PRISM?", "Built-In Trust & Transparency")
add_accent_bar(slide)

features = [
    ("🟢", "Groundedness\nScoring", "85%+ verified.\nFlagged if uncertain.", GREEN),
    ("🛡️", "Multi-Layer\nSecurity", "Injection guard.\nPII protection.", ACCENT),
    ("👤", "Human\nApproval", "HITL gates for\nkB writes.", PRIMARY),
    ("📋", "Complete\nAudit Trail", "Every action\nlogged.", RGBColor(0, 200, 200)),
]

positions = [(0.5, 1.8), (5, 1.8), (0.5, 4.2), (5, 4.2)]

for (emoji, title, desc, color), (x, y) in zip(features, positions):
    # Card
    card = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(4), Inches(1.8))
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor(245, 248, 255)
    card.line.color.rgb = color
    card.line.width = Pt(3)

    # Emoji
    emoji_box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.1), Inches(0.8), Inches(0.8))
    emoji_box.text_frame.text = emoji
    emoji_box.text_frame.paragraphs[0].font.size = Pt(48)

    # Title
    title_box = slide.shapes.add_textbox(Inches(x + 1.1), Inches(y + 0.2), Inches(2.7), Inches(0.6))
    title_box.text_frame.word_wrap = True
    title_box.text_frame.text = title
    title_box.text_frame.paragraphs[0].font.size = Pt(13)
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY

    # Description
    desc_box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.95), Inches(3.6), Inches(0.7))
    desc_box.text_frame.word_wrap = True
    desc_box.text_frame.text = desc
    desc_box.text_frame.paragraphs[0].font.size = Pt(10)
    desc_box.text_frame.paragraphs[0].font.color.rgb = RGBColor(80, 80, 80)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 5: USE CASES (Visual)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_header_bar(slide, "Real-World Applications", "Works Across Any Industry")
add_accent_bar(slide)

use_cases = [
    ("👥", "HR", "Search 500+ employees\nby department, location, skills"),
    ("📰", "News", "Ingest live weather & news\nwith verified sources"),
    ("💼", "Support", "Answer FAQs with\nsource attribution"),
    ("📊", "Analytics", "Query structured + unstructured\ndata seamlessly"),
]

x_positions = [0.5, 3.3, 6.1, 0.5]
y_positions = [1.8, 1.8, 1.8, 4.2]

for (emoji, title, desc), (x, y) in zip(use_cases, zip(x_positions, y_positions)):
    # Box
    box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.5), Inches(1.8))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(245, 248, 255)
    box.line.color.rgb = PRIMARY
    box.line.width = Pt(2)

    # Emoji
    emoji_box = slide.shapes.add_textbox(Inches(x + 0.3), Inches(y + 0.15), Inches(2), Inches(0.5))
    emoji_box.text_frame.text = emoji
    emoji_box.text_frame.paragraphs[0].font.size = Pt(36)

    # Title
    title_box = slide.shapes.add_textbox(Inches(x + 0.3), Inches(y + 0.65), Inches(1.9), Inches(0.35))
    title_box.text_frame.text = title
    title_box.text_frame.paragraphs[0].font.size = Pt(14)
    title_box.text_frame.paragraphs[0].font.bold = True
    title_box.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY

    # Description
    desc_box = slide.shapes.add_textbox(Inches(x + 0.15), Inches(y + 1.05), Inches(2.2), Inches(0.65))
    desc_box.text_frame.word_wrap = True
    desc_box.text_frame.text = desc
    desc_box.text_frame.paragraphs[0].font.size = Pt(9)
    desc_box.text_frame.paragraphs[0].font.color.rgb = RGBColor(60, 60, 60)

# Tech stack at bottom
tech_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.2), Inches(9), Inches(0.8))
ttf = tech_box.text_frame
ttf.word_wrap = True
ttf.text = "Powered by: Claude Haiku (primary) • GPT-4o (fallback) • ChromaDB • SQLAlchemy • Streamlit"
ttf.paragraphs[0].font.size = Pt(11)
ttf.paragraphs[0].font.color.rgb = RGBColor(100, 100, 100)
ttf.paragraphs[0].alignment = PP_ALIGN.CENTER

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 6: ARCHITECTURE & FLOW (Simplified Visual)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_header_bar(slide, "System Architecture", "Enterprise-Grade & Extensible")
add_accent_bar(slide)

# Left side: Input process
input_box = slide.shapes.add_shape(1, Inches(0.5), Inches(1.8), Inches(2), Inches(2.5))
input_box.fill.solid()
input_box.fill.fore_color.rgb = RGBColor(240, 245, 255)
input_box.line.color.rgb = PRIMARY
input_box.line.width = Pt(2)
itf = input_box.text_frame
itf.word_wrap = True
itf.text = "INPUT\n\n🔒 Injection Guard\n🔐 PII Detection\n⚠️ Format Check"
itf.paragraphs[0].font.size = Pt(11)
itf.paragraphs[0].font.bold = True
itf.paragraphs[0].font.color.rgb = PRIMARY

# Center: Processing
process_box = slide.shapes.add_shape(1, Inches(3), Inches(1.8), Inches(4), Inches(2.5))
process_box.fill.solid()
process_box.fill.fore_color.rgb = PRIMARY
process_box.line.color.rgb = PRIMARY

ptf = process_box.text_frame
ptf.word_wrap = True
ptf.text = "PROCESSING\n\n🧠 Claude Haiku (primary)\n⚡ GPT-4o (fallback)\n🔄 Multi-Agent Orchestration\n✓ Rate Limiting (10 calls/min)"
ptf.paragraphs[0].font.size = Pt(10)
ptf.paragraphs[0].font.bold = True
ptf.paragraphs[0].font.color.rgb = WHITE

# Right side: Output process
output_box = slide.shapes.add_shape(1, Inches(7.5), Inches(1.8), Inches(2), Inches(2.5))
output_box.fill.solid()
output_box.fill.fore_color.rgb = RGBColor(240, 250, 240)
output_box.line.color.rgb = GREEN
output_box.line.width = Pt(2)
otf = output_box.text_frame
otf.word_wrap = True
otf.text = "OUTPUT\n\n🟢 Groundedness\n📎 Sources\n📋 Audit Log\n✅ Human Approval"
otf.paragraphs[0].font.size = Pt(10)
otf.paragraphs[0].font.bold = True
otf.paragraphs[0].font.color.rgb = GREEN

# Arrow 1
arrow1 = slide.shapes.add_connector(1, Inches(2.5), Inches(3.2), Inches(3), Inches(3.2))
arrow1.line.color.rgb = PRIMARY
arrow1.line.width = Pt(3)

# Arrow 2
arrow2 = slide.shapes.add_connector(1, Inches(7), Inches(3.2), Inches(7.5), Inches(3.2))
arrow2.line.color.rgb = PRIMARY
arrow2.line.width = Pt(3)

# Bottom: Data sources
sources_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.8), Inches(9), Inches(1.8))
stf = sources_box.text_frame
stf.word_wrap = True
stf.text = "📊 Data Sources\n\nEmployee Database (SQLite)  •  Knowledge Base (ChromaDB)  •  Live Data (Tavily API)  •  External APIs"
stf.paragraphs[0].font.size = Pt(11)
stf.paragraphs[0].font.bold = True
stf.paragraphs[0].font.color.rgb = DARK_GRAY
stf.paragraphs[0].alignment = PP_ALIGN.CENTER

# Security highlight
secure_box = slide.shapes.add_shape(1, Inches(0.5), Inches(6.2), Inches(9), Inches(0.8))
secure_box.fill.solid()
secure_box.fill.fore_color.rgb = RGBColor(240, 250, 240)
secure_box.line.color.rgb = GREEN
secure_box.line.width = Pt(2)
sbtf = secure_box.text_frame
sbtf.text = "🛡️ Enterprise Security: HITL Gates • Audit Trails • Rate Limiting • SQL Injection Prevention • PII Blocking"
sbtf.paragraphs[0].font.size = Pt(11)
sbtf.paragraphs[0].font.bold = True
sbtf.paragraphs[0].font.color.rgb = GREEN
sbtf.paragraphs[0].alignment = PP_ALIGN.CENTER

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 7: PERFORMANCE & METRICS (Visual)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_header_bar(slide, "Proven Performance", "Ready for Production")
add_accent_bar(slide)

metrics = [
    ("85%+", "Groundedness\nScore", GREEN),
    ("<300ms", "Response\nTime", PRIMARY),
    ("100%", "Audit\nCoverage", RGBColor(0, 150, 200)),
    ("10/min", "Rate\nLimited", DARK_GRAY),
]

x_pos = 0.7
for metric, label, color in metrics:
    # Metric box
    box = slide.shapes.add_shape(1, Inches(x_pos), Inches(1.8), Inches(1.95), Inches(2.2))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(248, 250, 255)
    box.line.color.rgb = color
    box.line.width = Pt(3)

    # Metric number
    num_box = slide.shapes.add_textbox(Inches(x_pos), Inches(2), Inches(1.95), Inches(0.8))
    num_box.text_frame.text = metric
    num_box.text_frame.paragraphs[0].font.size = Pt(32)
    num_box.text_frame.paragraphs[0].font.bold = True
    num_box.text_frame.paragraphs[0].font.color.rgb = color
    num_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Label
    label_box = slide.shapes.add_textbox(Inches(x_pos), Inches(2.9), Inches(1.95), Inches(1))
    label_box.text_frame.word_wrap = True
    label_box.text_frame.text = label
    label_box.text_frame.paragraphs[0].font.size = Pt(11)
    label_box.text_frame.paragraphs[0].font.bold = True
    label_box.text_frame.paragraphs[0].font.color.rgb = DARK_GRAY
    label_box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    x_pos += 2.1

# Bottom statement
statement_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.3), Inches(9), Inches(2.5))
stf = statement_box.text_frame
stf.word_wrap = True
stf.text = "✅ Deployed in Minutes\n✅ No ML Training Required\n✅ Complete Observability\n✅ Enterprise SLA Ready"
for i, p in enumerate(stf.paragraphs):
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    if i == 0:
        p.font.color.rgb = GREEN
    p.space_before = Pt(8)

# ═════════════════════════════════════════════════════════════════════════════
# SLIDE 8: CALL TO ACTION (Visual & Bold)
# ═════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, PRIMARY)

# Accent bar at top
accent_top = slide.shapes.add_shape(1, Inches(0), Inches(0), prs.slide_width, Inches(0.15))
accent_top.fill.solid()
accent_top.fill.fore_color.rgb = ACCENT
accent_top.line.color.rgb = ACCENT

# Main CTA
cta_box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(1.2))
cta_frame = cta_box.text_frame
cta_frame.word_wrap = True
cta_frame.text = "Transform Your AI Today"
cta_frame.paragraphs[0].font.size = Pt(56)
cta_frame.paragraphs[0].font.bold = True
cta_frame.paragraphs[0].font.color.rgb = WHITE
cta_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# Features summary with icons
features_text = slide.shapes.add_textbox(Inches(1), Inches(3.5), Inches(8), Inches(1.5))
features_frame = features_text.text_frame
features_frame.word_wrap = True
features_frame.text = "✨ Verified Answers  •  🛡️ Enterprise Security  •  📋 Full Audit Trail\n⚡ 30-Minute Setup  •  💰 No ML Training Required"
for p in features_frame.paragraphs:
    p.font.size = Pt(18)
    p.font.color.rgb = ACCENT
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(4)

# Contact call
contact_box = slide.shapes.add_textbox(Inches(1), Inches(5.5), Inches(8), Inches(1.5))
contact_frame = contact_box.text_frame
contact_frame.word_wrap = True
contact_frame.text = "Schedule a Demo This Week\nLet's Build Your Trusted AI System"
for p in contact_frame.paragraphs:
    p.font.size = Pt(22)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(6)

# Save presentation
output_path = r"C:\prism\PRISM_Visual_Pitch.pptx"
prs.save(output_path)
print(f"[SUCCESS] Visual pitch deck created: {output_path}")
