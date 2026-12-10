"""One-page PDF case study for job applications (docs/case_study.pdf)."""
import pathlib
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from PIL import Image as PImage
ROOT = pathlib.Path(__file__).resolve().parents[1]
W, H = letter
INK, INK2, ACC = colors.HexColor("#191919"), colors.HexColor("#555555"), colors.HexColor("#257de0")
T = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=INK)
S = ParagraphStyle("s", fontName="Helvetica", fontSize=10.5, leading=13, textColor=INK2)
Hh = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=11.5, leading=14, textColor=INK, spaceBefore=6, spaceAfter=2)
B = ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=13.2, textColor=INK, leftIndent=10, bulletIndent=0)
C = ParagraphStyle("c", fontName="Helvetica", fontSize=10, leading=12, textColor=INK)

def img(path, width):
    w, h = PImage.open(path).size
    return Image(str(path), width=width, height=width * h / w)

def crop(src, box, dst):
    PImage.open(src).crop(box).save(dst); return dst

doc = SimpleDocTemplate(str(ROOT / "docs" / "case_study.pdf"), pagesize=letter, leftMargin=40, rightMargin=40, topMargin=34, bottomMargin=30,
                        title="RTX 5090 FE cooler: CFD-ready model", author="Angad")
st = []
st.append(Paragraph("RTX 5090 FE cooler: teardown to CFD-ready model", T))
st.append(Paragraph("Angad &middot; M.Eng. Mechanical &amp; Industrial Engineering, University of Toronto &middot; "
                    "github.com/Angad-The-Thermal-Guy/rtx5090-fe-cooler-cfd", S))
st.append(Spacer(1, 8))
ex = crop(ROOT / "renders/closeups/exploded_slice.png", (330, 140, 1320, 930), "/tmp/ex_crop.png")
rows = [["Heat load", "575 W at the die"], ["Predicted die temperature", "69.2 C (25 C inlet)"],
        ["Fan operating point", "36.8 CFM, 11.0 Pa"], ["Channel flow", "2.12 m/s, Re 384"],
        ["Fin gap vs Bejan optimum", "1.5 vs 1.29 mm"], ["Mesh estimate", "58 M tets -> 0.75-4.4 M"],
        ["CAD verification", "153 bodies, < 1e-9"]]
tbl = Table([[Paragraph(a, C), Paragraph("<b>%s</b>" % b, C)] for a, b in rows], colWidths=[132, 130])
tbl.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#dddddd")),
                         ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
top = Table([[img(ex, 225), tbl]], colWidths=[262, 270])
top.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
st.append(top)
st.append(Paragraph("What I did", Hh))
for t in [
    "Modelled the cooler from public teardowns and explained each design choice with numbers.",
    "Prepared it for conjugate CFD: defeatured, extracted the air, quarter symmetry, 71 sweepable channel slabs.",
    "Predicted the result first: Shah &amp; London system curve, Stephan Nu, fin efficiency, epsilon-NTU, sensitivity.",
    "Specified the Ansys Fluent case and a model ladder with a GCI mesh-independence study.",
]:
    st.append(Paragraph(t, B, bulletText="•"))
st.append(Spacer(1, 4))
st.append(img(ROOT / "renders/geometry_evolution_strip.png", 470))
st.append(Paragraph("How I worked", Hh))
for t in [
    "<b>Verification first:</b> every CAD step checked against a hand-computed volume; an independent CadQuery rebuild matched all 153 bodies.",
    "<b>AI under supervision:</b> an AI agent executed CAD steps and drafted scripts and docs; I set the scope, reviewed each step, and caught a meshing problem every volume check had passed.",
]:
    st.append(Paragraph(t, B, bulletText="•"))
doc.build(st)
print("ok")
