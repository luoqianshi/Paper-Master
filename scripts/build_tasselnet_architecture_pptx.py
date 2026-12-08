"""Rebuild the TasselNet family architecture figure as an editable PPTX.

All structural elements are native PowerPoint shapes, text boxes and connectors.
Only the botanical illustrations are cropped bitmaps from the source figure.
Coordinates below are in source-image pixels (961x663) and are mapped linearly
onto a 1280x720 slide.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / ".cache" / "tasselnet-pptx" / "icons"
OUT = ROOT / "output" / "TasselNet-Architecture-Comparison.pptx"

PX = 9525  # EMU per pixel at 96 dpi
SCALE = 1.0558
OFF_X = 132.0
OFF_Y = 10.0

INK = RGBColor(0x33, 0x33, 0x33)
TEXT = RGBColor(0x1A, 0x1A, 0x1A)
LABEL = RGBColor(0x3A, 0x3A, 0x3A)
FONT = "Arial"

FILL_CONV = "E1E7F6"
FILL_POOL = "FCE5D6"
FILL_CTR = "E5EDDA"
FILL_NORM = "FFEFCE"
FILL_VIS = "FADFCD"
FILL_PURPLE = "EEE1EB"
FILL_PURPLE_V1 = "DCCADD"
FILL_DECODER = "FFF3D9"

LINE_CONV = "A9C2E3"
LINE_POOL = "E6B98C"
LINE_CTR = "B9CDA2"
LINE_NORM = "E5CB93"
LINE_VIS = "E7BE9B"
LINE_PURPLE = "CDBBD1"
LINE_PURPLE_V1 = "C5AEC8"
LINE_DECODER = "E4C68E"


def E(px):
    return Emu(int(round(px * PX)))


def sx(x):
    return OFF_X + x * SCALE


def sy(y):
    return OFF_Y + y * SCALE


def rect(slide, x0, y0, x1, y1):
    return E(sx(x0)), E(sy(y0)), E((x1 - x0) * SCALE), E((y1 - y0) * SCALE)


def style_text(tf, text, size, bold=True, color=TEXT, align=PP_ALIGN.CENTER,
               anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.88, font=FONT):
    tf.word_wrap = False
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color


def add_text(slide, x0, y0, x1, y1, text, size, bold=True, color=TEXT,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
             rotation=0, name=None, line_spacing=0.88):
    tb = slide.shapes.add_textbox(*rect(slide, x0, y0, x1, y1))
    style_text(tb.text_frame, text, size, bold, color, align, anchor, line_spacing)
    if rotation:
        tb.rotation = rotation
    if name:
        tb.name = name
    return tb


def add_box(slide, x0, y0, x1, y1, text, fill, line, name, size=9.0,
            radius=0.18, text_color=TEXT, font=FONT):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, *rect(slide, x0, y0, x1, y1))
    shp.adjustments[0] = radius
    shp.fill.solid()
    shp.fill.fore_color.rgb = RGBColor.from_string(fill)
    shp.line.color.rgb = RGBColor.from_string(line)
    shp.line.width = Pt(0.6)
    shp.shadow.inherit = False
    style_text(shp.text_frame, text, size, True, text_color, font=font)
    shp.name = name
    return shp


def add_band(slide, x0, y0, x1, y1, c1, c2, name, radius=0.03):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, *rect(slide, x0, y0, x1, y1))
    shp.adjustments[0] = radius
    shp.fill.gradient()
    shp.fill.gradient_angle = 0
    stops = shp.fill.gradient_stops
    stops[0].color.rgb = RGBColor.from_string(c1)
    stops[0].position = 0.0
    stops[1].color.rgb = RGBColor.from_string(c2)
    stops[1].position = 1.0
    shp.line.fill.background()
    shp.shadow.inherit = False
    shp.name = name
    return shp


def add_line(slide, x1, y1, x2, y2, head=False, width=1.0, color=INK, name=None,
             dash=None):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                     E(sx(x1)), E(sy(y1)), E(sx(x2)), E(sy(y2)))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if dash is not None:
        conn.line.dash_style = dash
    if head:
        ln = conn.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", "sm")
        tail.set("len", "sm")
    if name:
        conn.name = name
    return conn


def add_picture(slide, path, x0, y0, x1, y1, name):
    pic = slide.shapes.add_picture(str(path), *rect(slide, x0, y0, x1, y1))
    pic.name = name
    return pic


def build():
    prs = Presentation()
    prs.slide_width = Emu(1280 * PX)
    prs.slide_height = Emu(720 * PX)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # --- band backgrounds -------------------------------------------------
    add_band(slide, 34, 105, 894, 157, "FFDEDC", "FFEDEB", "Band_Visualizer")
    add_band(slide, 34, 168, 894, 230, "FFEFCC", "FFF9E7", "Band_Normalizer")
    add_band(slide, 34, 312, 892, 390, "84C3B2", "EFF5F3", "Band_Counter")
    add_band(slide, 34, 404, 894, 582, "A7C4EA", "ECEFF7", "Band_Encoder")

    # --- count-map row ----------------------------------------------------
    add_band(slide, 213, 243, 886, 291, FILL_PURPLE, FILL_PURPLE, "RedundantCountMap", 0.10)
    add_text(slide, 213, 248, 886, 286, "Redundant Count Map", 9.8, True, TEXT,
             name="RedundantCountMap_Label")
    add_box(slide, 35, 243, 197, 291, "Per-patch\nLocal Counts",
            FILL_PURPLE_V1, LINE_PURPLE_V1, "V1_Count_PerPatch", size=9.0, radius=0.10)

    # --- column centre lines ---------------------------------------------
    CX = {"V1": 114, "V2": 289, "V2p": 475, "V3": 656, "V4": 822}

    # --- visualizer -------------------------------------------------------
    vis = [
        ("V1", 45, 117, 183, 137, "Avg Unpooling", 137),
        ("V2", 220, 117, 358, 137, "Avg Unpooling", 137),
        ("V2p", 406, 117, 544, 137, "Avg Unpooling", 137),
        ("V3", 587, 132, 725, 152, "Weighted Unpooling", 152),
    ]
    for key, x0, y0, x1, y1, text, _ in vis:
        add_box(slide, x0, y0, x1, y1, text, FILL_VIS, LINE_VIS,
                f"{key}_Visualizer_{text.replace(' ', '')}", size=8.8)
    add_box(slide, 760, 111, 881, 127, "Attentional Unpooling", FILL_VIS, LINE_VIS,
            "V4_Visualizer_AttentionalUnpooling", size=8.2)
    add_box(slide, 760, 130, 881, 146, "Top-k Enhance", FILL_VIS, LINE_VIS,
            "V4_Visualizer_TopkEnhance", size=8.2)

    # --- normalizer -------------------------------------------------------
    norm = [
        ("V1", 45, 186, 183, 206, "Remap and Norm"),
        ("V2", 220, 186, 358, 206, "Remap and Norm"),
        ("V2p", 406, 186, 544, 206, "Weighted Refold"),
        ("V3", 587, 186, 725, 206, "Weighted Refold"),
        ("V4", 760, 186, 881, 206, "Weighted Refold"),
    ]
    for key, x0, y0, x1, y1, text in norm:
        add_box(slide, x0, y0, x1, y1, text, FILL_NORM, LINE_NORM,
                f"{key}_Normalizer_{text.replace(' ', '')}", size=8.8)

    # --- counter ----------------------------------------------------------
    for i, y in enumerate([(322, 336), (343, 357), (364, 378)]):
        add_box(slide, 85, y[0], 143, y[1], "FC", FILL_CTR, LINE_CTR,
                f"V1_Counter_FC_{3 - i}", size=8.6, radius=0.22)
        add_box(slide, 258, y[0], 320, y[1], "Conv", FILL_CTR, LINE_CTR,
                f"V2_Counter_Conv_{3 - i}", size=8.6, radius=0.22)
    add_box(slide, 435, 359, 514, 373, "Avg Pool", FILL_CTR, LINE_CTR,
            "V2p_Counter_AvgPool", size=8.4, radius=0.22)
    add_box(slide, 435, 336, 514, 350, "Conv", FILL_CTR, LINE_CTR,
            "V2p_Counter_Conv", size=8.6, radius=0.22)

    add_box(slide, 596, 317, 733, 330, "Dynamic Unfold", FILL_CTR, LINE_CTR,
            "V3_Counter_DynamicUnfold", size=8.6, radius=0.22)
    add_box(slide, 617, 345, 717, 359, "Upsample", FILL_CTR, LINE_CTR,
            "V3_Counter_Upsample_1", size=8.6, radius=0.22)
    add_box(slide, 617, 370, 717, 384, "Upsample", FILL_CTR, LINE_CTR,
            "V3_Counter_Upsample_2", size=8.6, radius=0.22)
    add_box(slide, 692, 387, 750, 417, "Decoder", FILL_DECODER, LINE_DECODER,
            "V3_Counter_Decoder", size=8.6, radius=0.10)

    # V4: two staggered three-layer branches
    branches = {
        "L": (763, 800, [(322, 332, "Conv"), (342, 352, "Avg Pool"), (363, 373, "Conv")]),
        "R": (800, 840, [(333, 343, "Conv"), (354, 364, "Avg Pool"), (373, 383, "Conv")]),
    }
    for side, (bx0, bx1, rows) in branches.items():
        for i, (y0, y1, text) in enumerate(rows):
            add_box(slide, bx0, y0, bx1, y1, text, FILL_CTR, LINE_CTR,
                    f"V4_Counter_{side}_Branch_{text.replace(' ', '')}_{i + 1}",
                    size=8.0, radius=0.22, font="Arial Narrow")
    add_text(slide, 845, 362, 900, 393, "N parallel\nbranches", 6.2, True, TEXT,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V4_Counter_BranchesLabel")

    # --- encoder ----------------------------------------------------------
    rows = [(419, 433), (439, 452), (460, 473), (480, 493),
            (499, 513), (519, 533), (539, 554), (560, 573)]
    labels = {
        "V1": ["Max Pool", "Conv", "Conv", "Conv", "Max Pool", "Conv", "Max Pool", "Conv"],
        "V2": ["Max Pool", "Conv", "Conv", "Conv", "Max Pool", "Conv", "Max Pool", "Conv"],
        "V2p": ["Conv", "Conv", "Max Pool", "Conv", "Max Pool", "Conv", "Max Pool", "Conv"],
        "V3": ["Max Pool", "Conv", "Max Pool", "Conv", "Max Pool", "Conv", "Max Pool", "Conv"],
    }
    widths = {
        "V1": [84, 84, 84, 84, 121, 121, 150, 150],
        "V2": [84, 84, 84, 84, 121, 121, 150, 150],
        "V2p": [74, 74, 95, 95, 118, 118, 145, 145],
        "V3": [75, 75, 95, 95, 118, 118, 144, 144],
    }
    for key in ["V1", "V2", "V2p", "V3"]:
        cx = CX[key]
        for i, ((y0, y1), text, w) in enumerate(zip(rows, labels[key], widths[key])):
            fill, line = (FILL_POOL, LINE_POOL) if text == "Max Pool" else (FILL_CONV, LINE_CONV)
            add_box(slide, cx - w / 2, y0, cx + w / 2, y1, text, fill, line,
                    f"{key}_Encoder_{i + 1}_{text.replace(' ', '')}")

    v4_rows = [(416, 433), (440, 457), (464, 481), (489, 506),
               (513, 530), (537, 554), (561, 578)]
    v4_labels = ["Decoupled Attention", "Self-Attention", "Self-Attention",
                 "Self-Attention", "Self-Attention", "Self-Attention", "Patch Embedding"]
    for i, ((y0, y1), text) in enumerate(zip(v4_rows, v4_labels)):
        fill, line = (FILL_POOL, LINE_POOL) if text == "Patch Embedding" else (FILL_CONV, LINE_CONV)
        add_box(slide, CX["V4"] - 68, y0, CX["V4"] + 68, y1, text, fill, line,
                f"V4_Encoder_{i + 1}_{text.replace(' ', '')}", size=9.0, radius=0.14)

    # --- arrows: vertical stacks -----------------------------------------
    def up(key, y_from, y_to, name):
        add_line(slide, CX[key], y_from, CX[key], y_to, head=True, name=name)

    # V1
    up("V1", 322, 291, "V1_Arrow_FC_to_Counts")
    up("V1", 343, 336, "V1_Arrow_FC_2_to_1")
    up("V1", 364, 357, "V1_Arrow_FC_3_to_2")
    up("V1", 243, 206, "V1_Arrow_Counts_to_Normalizer")
    up("V1", 186, 137, "V1_Arrow_Normalizer_to_Visualizer")
    add_line(slide, CX["V1"], 117, CX["V1"], 103, head=False, name="V1_Arrow_to_Icon")

    # V2
    up("V2", 419, 378, "V2_Arrow_Encoder_to_Conv")
    up("V2", 364, 357, "V2_Arrow_Conv_3_to_2")
    up("V2", 343, 336, "V2_Arrow_Conv_2_to_1")
    up("V2", 322, 291, "V2_Arrow_Conv_to_CountMap")
    up("V2", 243, 206, "V2_Arrow_CountMap_to_Normalizer")
    up("V2", 186, 137, "V2_Arrow_Normalizer_to_Visualizer")
    add_line(slide, CX["V2"], 117, CX["V2"], 103, head=False, name="V2_Arrow_to_Icon")

    # V2+
    up("V2p", 419, 373, "V2p_Arrow_Encoder_to_AvgPool")
    up("V2p", 359, 350, "V2p_Arrow_AvgPool_to_Conv")
    up("V2p", 336, 291, "V2p_Arrow_Conv_to_CountMap")
    up("V2p", 243, 206, "V2p_Arrow_CountMap_to_Normalizer")
    up("V2p", 186, 137, "V2p_Arrow_Normalizer_to_Visualizer")
    add_line(slide, CX["V2p"], 117, CX["V2p"], 103, head=False, name="V2p_Arrow_to_Icon")

    # V3 (counter stack sits slightly right of the band centre)
    add_line(slide, 656, 419, 667, 384, head=True, name="V3_Arrow_Encoder_to_Upsample_2")
    add_line(slide, 667, 370, 667, 359, head=True, name="V3_Arrow_Upsample_2_to_1")
    add_line(slide, 667, 345, 665, 330, head=True, name="V3_Arrow_Upsample_1_to_DynamicUnfold")
    add_line(slide, 665, 317, 665, 291, head=True, name="V3_Arrow_DynamicUnfold_to_CountMap")
    up("V3", 243, 206, "V3_Arrow_CountMap_to_Normalizer")
    up("V3", 186, 152, "V3_Arrow_Normalizer_to_Visualizer")
    add_line(slide, CX["V3"], 132, CX["V3"], 103, head=False, name="V3_Arrow_to_Icon")

    # V4 encoder -> branches
    add_line(slide, CX["V4"], 416, 781, 373, head=True, name="V4_Arrow_Encoder_to_Branch_L")
    add_line(slide, CX["V4"], 416, 820, 383, head=True, name="V4_Arrow_Encoder_to_Branch_R")
    # branch internals
    add_line(slide, 781, 363, 781, 352, head=True, name="V4_Arrow_L_Conv_to_AvgPool")
    add_line(slide, 781, 342, 781, 332, head=True, name="V4_Arrow_L_AvgPool_to_Conv")
    add_line(slide, 820, 373, 820, 364, head=True, name="V4_Arrow_R_Conv_to_AvgPool")
    add_line(slide, 820, 354, 820, 343, head=True, name="V4_Arrow_R_AvgPool_to_Conv")
    # branches -> count map
    add_line(slide, 781, 322, 796, 291, head=True, name="V4_Arrow_Branch_L_to_CountMap")
    add_line(slide, 820, 333, 805, 291, head=True, name="V4_Arrow_Branch_R_to_CountMap")
    # count map -> normalizer (two arrows, as in the source)
    add_line(slide, 800, 243, 814, 206, head=True, name="V4_Arrow_CountMap_to_Normalizer_1")
    add_line(slide, 812, 243, 820, 206, head=True, name="V4_Arrow_CountMap_to_Normalizer_2")
    up("V4", 186, 146, "V4_Arrow_Normalizer_to_TopkEnhance")
    up("V4", 130, 127, "V4_Arrow_TopkEnhance_to_AttentionalUnpooling")
    add_line(slide, CX["V4"], 111, CX["V4"], 103, head=False, name="V4_Arrow_to_Icon")

    # --- V3 decoder wiring ------------------------------------------------
    # decoder -> Dynamic Unfold / Upsample 1 / Upsample 2 (elbow lines)
    for xbus, y_dst, x_dst, name in [
        (748, 323, 733, "V3_Decoder_to_DynamicUnfold"),
        (728, 352, 717, "V3_Decoder_to_Upsample_1"),
        (718, 377, 717, "V3_Decoder_to_Upsample_2"),
    ]:
        add_line(slide, xbus, 387, xbus, y_dst, head=False, name=name + "_v")
        add_line(slide, xbus, y_dst, x_dst, y_dst, head=True, name=name + "_h")
    # guidance: encoder row-2 Conv -> decoder
    add_line(slide, 694, 445, 705, 445, head=False, name="V3_Guidance_h")
    add_line(slide, 705, 445, 705, 417, head=True, name="V3_Guidance_v")
    add_text(slide, 707, 420, 721, 468, "guidance", 7.2, False, LABEL,
             rotation=90, name="V3_Guidance_Label")

    # --- side band labels -------------------------------------------------
    for text, yc, h in [("Visualizer", 131, 52), ("Normalizer", 199, 62),
                        ("Counter", 351, 78), ("Encoder", 493, 178)]:
        add_text(slide, 904 - h / 2, yc - 9, 904 + h / 2, yc + 9, text, 9.0, True, TEXT,
                 rotation=90, name=f"SideLabel_{text}")

    # --- icons and their editable labels ---------------------------------
    icons = [
        ("V1", 86, 42, 180, 104),
        ("V2", 236, 50, 352, 104),
        ("V2p", 420, 44, 566, 104),
        ("V3", 596, 34, 742, 104),
        ("V4", 748, 20, 916, 104),
    ]
    for key, x0, y0, x1, y1 in icons:
        add_picture(slide, ICON_DIR / f"{key}.png", x0, y0, x1, y1, f"{key}_Icons")

    add_text(slide, 126, 61, 162, 83, "Maize\nTassels", 6.2, False, LABEL,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V1_IconLabel")
    add_text(slide, 297, 79, 330, 101, "Wheat\nHeads", 6.2, False, LABEL,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V2_IconLabel")
    add_text(slide, 520, 58, 564, 80, "Sorghum\nHeads", 6.2, False, LABEL,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V2p_IconLabel")
    add_text(slide, 640, 38, 667, 60, "Rice\nPlant", 6.2, False, LABEL,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V3_IconLabel")
    add_text(slide, 708, 49, 730, 61, "UAV", 7.4, False, LABEL,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V3_UAVLabel")
    add_text(slide, 829, 23, 905, 37, "All Plant Species", 7.4, False, LABEL,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, name="V4_IconLabel")

    # --- column footers ---------------------------------------------------
    footers = [
        ("V1", 114, ["3×P×P Image Patches", "TasselNetV1"]),
        ("V2", 289, ["3×H×W Image", "TasselNetV2"]),
        ("V2p", 475, ["3×H×W Image", "TasselNetV2+"]),
        ("V3", 656, ["3×H×W Image", "TasselNetV3"]),
        ("V4", 822, ["3×H×W Image", "N×3×h×w Exemplars", "TasselNetV4"]),
    ]
    for key, cx, lines in footers:
        n = len(lines)
        top = 592 if n == 2 else 584
        for i, text in enumerate(lines):
            y0 = top + i * 19
            is_name = i == n - 1
            add_text(slide, cx - 95, y0, cx + 95, y0 + 19, text,
                     9.6 if not is_name else 11.2, True, TEXT,
                     name=f"{key}_Footer_{i + 1}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("saved", OUT, "shapes:", len(slide.shapes))


if __name__ == "__main__":
    build()
