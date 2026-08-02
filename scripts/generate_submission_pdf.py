"""Generate the English Track 3 technical-report PDF and architecture SVG."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf"
PDF = OUTPUT / "RadeonHome_Technical_Report_20260802.pdf"
SVG = ROOT / "docs" / "architecture_overview.svg"


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def header_footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setFillColor(colors.HexColor("#13233E"))
    canvas.rect(0, A4[1] - 12 * mm, A4[0], 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(16 * mm, A4[1] - 8 * mm, "RadeonHome | AMD Radeon / ROCm Track 3")
    canvas.setFillColor(colors.HexColor("#53657D"))
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(A4[0] - 16 * mm, 10 * mm, f"Page {document.page}")
    canvas.restoreState()


def architecture_svg() -> None:
    SVG.write_text(
        """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="460" viewBox="0 0 1200 460">
<style>.box{fill:#f6f9fd;stroke:#2f70c9;stroke-width:3}.core{fill:#fff4e8;stroke:#ec7a2d;stroke-width:3}.t{font:700 23px Arial;fill:#13233e}.s{font:16px Arial;fill:#40536b}.a{stroke:#64748b;stroke-width:3;marker-end:url(#arrow)}</style>
<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#64748b"/></marker></defs>
<rect x="35" y="50" width="205" height="115" rx="15" class="box"/><text x="137" y="93" text-anchor="middle" class="t">Local Qwen3-4B</text><text x="137" y="122" text-anchor="middle" class="s">task explanation only</text>
<rect x="285" y="50" width="230" height="115" rx="15" class="core"/><text x="400" y="92" text-anchor="middle" class="t">Safety Task Schema</text><text x="400" y="121" text-anchor="middle" class="s">constraints + validation</text>
<rect x="560" y="50" width="235" height="115" rx="15" class="box"/><text x="677" y="92" text-anchor="middle" class="t">A* Navigation</text><text x="677" y="121" text-anchor="middle" class="s">inflated room grid + docking</text>
<rect x="840" y="50" width="320" height="115" rx="15" class="core"/><text x="1000" y="92" text-anchor="middle" class="t">Genesis Mobile Franka</text><text x="1000" y="121" text-anchor="middle" class="s">physical contact + support tray</text>
<line x1="240" y1="108" x2="285" y2="108" class="a"/><line x1="515" y1="108" x2="560" y2="108" class="a"/><line x1="795" y1="108" x2="840" y2="108" class="a"/>
<rect x="170" y="280" width="265" height="115" rx="15" class="box"/><text x="302" y="322" text-anchor="middle" class="t">Failure-aware Carry</text><text x="302" y="351" text-anchor="middle" class="s">slip detection + stationary regrip</text>
<rect x="485" y="280" width="260" height="115" rx="15" class="box"/><text x="615" y="322" text-anchor="middle" class="t">Evidence Recorder</text><text x="615" y="351" text-anchor="middle" class="s">RGB + metric depth + contact JSON</text>
<rect x="795" y="280" width="235" height="115" rx="15" class="box"/><text x="912" y="322" text-anchor="middle" class="t">Web Dashboard</text><text x="912" y="351" text-anchor="middle" class="s">live preview + MP4 results</text>
<line x1="1000" y1="165" x2="1000" y2="235" class="a"/><line x1="1000" y1="235" x2="435" y2="335" class="a"/><line x1="1000" y1="235" x2="745" y2="335" class="a"/><line x1="745" y1="335" x2="795" y2="335" class="a"/>
</svg>""",
        encoding="utf-8",
    )


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    architecture_svg()
    styles = getSampleStyleSheet()
    title = ParagraphStyle("title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=colors.HexColor("#13233E"), alignment=TA_CENTER, spaceAfter=10)
    subtitle = ParagraphStyle("subtitle", parent=styles["Normal"], fontSize=11, leading=16, alignment=TA_CENTER, textColor=colors.HexColor("#53657D"), spaceAfter=16)
    h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#13233E"), spaceBefore=10, spaceAfter=7)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=9.6, leading=14, spaceAfter=7)
    small = ParagraphStyle("small", parent=body, fontSize=8.4, leading=11, textColor=colors.HexColor("#53657D"))
    table_head = ParagraphStyle(
        "table_head",
        parent=body,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )
    story = [Spacer(1, 28 * mm), p("RadeonHome", title), p("Failure-Aware Mobile Manipulation on AMD Radeon GPUs and ROCm", subtitle)]
    story += [p("Track 3 - Physical AI Challenge", h1), p("RadeonHome addresses small-space household transport: a mobile base starts from a varying room position, navigates to a semantic object, physically grasps it with a Franka arm, transports it, and verifies placement. The system is designed for reproducible Genesis simulation on AMD Radeon Cloud.", body)]
    story += [p("Executive evidence", h1)]
    evidence = [["Evidence", "Verified result"], ["Physical multi-object evaluation", "15/17 full physical-contact successes; two retained tall-carton unloading failures"], ["Matched heavy-package ablation", "Lifted carry 2/2; support + slip 0/2; support without slip monitoring 0/2"], ["Task-consistent live run", "trash to trash_bin: grasp, transport, and placement all passed"], ["ROCm video-off benchmark", "71.36 s, 3,541 steps, 49.62 steps/s, 49.33% mean GPU use"], ["ROCm video-on benchmark", "94.74 s, 331 frames, 37.38 steps/s, 35.09% mean GPU use"], ["Final demonstration", "4:17 English narration, burned-in English/Chinese captions, real Genesis evidence"]]
    table = Table(
        [
            [p(x, table_head if row_index == 0 else body) for x in row]
            for row_index, row in enumerate(evidence)
        ],
        colWidths=[52 * mm, 112 * mm],
    )
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#13233E")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C4D5")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story += [table, Spacer(1, 10 * mm), p("Author: Wang Xunx | Date: 2026-08-02", small), PageBreak()]
    story += [p("1. System Architecture", h1), p("The language model is a non-executable interpreter. Every motion-relevant action remains bounded by the deterministic task schema, safety constraints, A* planner, and physical verification.", body)]
    story += [p("Architecture overview", h1), p("See the accompanying editable vector diagram: docs/architecture_overview.svg.", body)]
    story += [p("2. Technical Contributions", h1), p("<b>Coordinate bridge:</b> semantic docking poses are transformed into an official Franka MJCF world frame with generated planar root joints.<br/><b>Physical evidence:</b> no weld, latch, teleport, or programmatic attachment is used for physical-contact claims; fingertip contact, lift height, payload distance, and bowl placement are measured.<br/><b>Failure-aware carry:</b> continuous hand-relative drift detection and stationary regrip are verified; the collision-based support tray remains an experimental branch whose unloading limitation is disclosed by ablation.<br/><b>Auditable interaction:</b> the dashboard displays live Genesis RGB/depth previews and artifacts from the exact same simulator run.", body)]
    story += [p("3. AMD Radeon and ROCm", h1), p("Experiments were run on Radeon Cloud using ROCm 7.2, HIP PyTorch 7.2, Genesis 1.3.0, and one gfx1100 Radeon GPU. rocm-smi is sampled every 0.5 seconds. The Qwen3-4B local server remained resident during final benchmark measurements, so VRAM and power are reported as live-system metrics rather than bare-simulator metrics.", body), PageBreak()]
    story += [p("4. Evaluation and Reproducibility", h1), p("Controlled package profiles span 25-200 g, with different geometries and friction values. Each run outputs a structured JSON result, artifact manifest, RGB key frames, metric depth arrays, depth visualizations, an MP4 when enabled, and command logs. The English README gives exact Cloud reproduction commands.", body)]
    metrics = [["Metric", "Video off", "Video on"], ["Task outcome", "success", "success"], ["Wall time", "71.36 s", "94.74 s"], ["Control throughput", "49.62 steps/s", "37.38 steps/s"], ["Frames", "0", "331"], ["Peak VRAM used", "8,861.34 MiB", "9,309.69 MiB"], ["Mean / peak power", "29.76 / 45 W", "54.43 / 78 W"]]
    t2 = Table(
        [
            [p(x, table_head if row_index == 0 else body) for x in row]
            for row_index, row in enumerate(metrics)
        ],
        colWidths=[60 * mm, 52 * mm, 52 * mm],
    )
    t2.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2F70C9")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C4D5")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story += [t2, Spacer(1, 8 * mm), p("5. Limitations", h1), p("Semantic object locations currently come from a simulator-ground-truth adapter, not a learned RGB-D detector. The dashboard executes one physical task at a time. The mobile base is planar position-controlled and safety is assessed by an inflated navigation grid; this work does not claim wheel-dynamics sim-to-real transfer. Tall-carton unloading failures are retained in the evidence.", body)]
    ablation = [["Matched condition", "End-to-end", "Observed failure"], ["Lifted, slip on", "2/2", "none"], ["Support, slip on", "0/2", "payload lost while unloading"], ["Support, slip off", "0/2", "payload lost while unloading"]]
    t3 = Table(
        [
            [p(x, table_head if row_index == 0 else body) for x in row]
            for row_index, row in enumerate(ablation)
        ],
        colWidths=[64 * mm, 35 * mm, 65 * mm],
    )
    t3.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EC7A2D")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B7C4D5")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [p("Matched ablation", h1), t3, Spacer(1, 4 * mm), p("All conditions used the same two seeds and 200 g package. Disabling slip monitoring did not recover the support branch, localizing the current bottleneck to support unloading. Two seeds are a controlled regression check, not a population estimate.", small)]
    story += [p("6. Team Contribution", h1), p("Wang Xunx: project direction, system integration, cloud evaluation, technical documentation, and submission. AI-assisted implementation was reviewed through the included tests and recorded cloud experiments.", body)]
    SimpleDocTemplate(str(PDF), pagesize=A4, rightMargin=16 * mm, leftMargin=16 * mm, topMargin=20 * mm, bottomMargin=17 * mm, title="RadeonHome Technical Report").build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(PDF)


if __name__ == "__main__":
    main()
