"""Generate presentation PPT/Presentasi_CWRU_Bearing_AI.pptx aligned with UNY Final Project template."""

import io
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = PROJECT_ROOT / "PPT" / "Template PPT Model Solar Panel.pptx"
OUTPUT_PATH = PROJECT_ROOT / "PPT" / "Presentasi_CWRU_Bearing_AI.pptx"
FIG_DIR = PROJECT_ROOT / "reports" / "figures"

# UNY Template Color Palette
NAVY = RGBColor(0x0E, 0x28, 0x41)
TEAL = RGBColor(0x15, 0x60, 0x82)
ORANGE = RGBColor(0xE9, 0x71, 0x32)
GREEN = RGBColor(0x19, 0x6B, 0x24)
CYAN = RGBColor(0x0F, 0x9E, 0xD5)
GOLD = RGBColor(0xFF, 0xC0, 0x00)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x37)
MUTED_TEXT = RGBColor(0x4B, 0x55, 0x63)
LIGHT_BG = RGBColor(0xF3, 0xF6, 0xFA)
HIGHLIGHT_BG = RGBColor(0xE6, 0xF4, 0xEA)
CODE_BG = RGBColor(0x1E, 0x29, 0x3B)
CODE_FG = RGBColor(0xE2, 0xE8, 0xF0)
CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT_NAME = "Arial"
CODE_FONT = "Consolas"


def set_notes(slide, text: str) -> None:
    """Set speaker notes for a slide."""
    tf = slide.notes_slide.notes_text_frame
    tf.text = text.strip()


def extract_uny_logo_bytes(template_slide) -> bytes | None:
    """Extract UNY corner logo image bytes from a template content slide."""
    for sh in template_slide.shapes:
        if sh.shape_type == 13 and sh.left.inches < 0.5 and sh.top.inches < 0.5:
            return sh.image.blob
    return None


def clear_template_body(slide) -> None:
    """Remove dummy content placeholders on template slides while preserving UNY header/footer."""
    to_remove = []
    for sh in slide.shapes:
        if 1.15 <= sh.top.inches <= 6.40:
            to_remove.append(sh._element)
    for el in to_remove:
        el.getparent().remove(el)


def set_slide_title(slide, title_text: str) -> None:
    """Update the UNY template title box (top ~0.39 in) with 28 pt Bold text."""
    for sh in slide.shapes:
        if sh.has_text_frame and abs(sh.top.inches - 0.39) < 0.15:
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = title_text
            run.font.name = FONT_NAME
            run.font.size = Pt(28)
            run.font.bold = True
            run.font.color.rgb = TEAL
            return


def add_uny_content_slide(prs: Presentation, title_text: str, slide_num: int, logo_bytes: bytes | None):
    """Create a new BLANK slide styled with UNY header logo, top bar, title, and footer."""
    slide = prs.slides.add_slide(prs.slide_layouts[1])

    if logo_bytes:
        slide.shapes.add_picture(
            io.BytesIO(logo_bytes), Inches(0.07), Inches(0.11), width=Inches(0.63), height=Inches(0.62)
        )

    top_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.77), Inches(0.11), Inches(12.56), Inches(0.28)
    )
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = TEAL
    top_bar.line.fill.background()

    title_tb = slide.shapes.add_textbox(Inches(0.76), Inches(0.39), Inches(11.81), Inches(0.62))
    ttf = title_tb.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tr = tp.add_run()
    tr.text = title_text
    tr.font.name = FONT_NAME
    tr.font.size = Pt(28)
    tr.font.bold = True
    tr.font.color.rgb = TEAL

    # UNY Footer
    f_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.00), Inches(6.95), Inches(11.85), Inches(0.50)
    )
    f_bar.fill.solid()
    f_bar.fill.fore_color.rgb = TEAL
    f_bar.line.fill.background()
    ftf = f_bar.text_frame
    ftf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ftf.margin_left = Inches(0.16)
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Kecerdasan Buatan        Hasan Zidni, S.T., M.T.,"
    fr.font.name = FONT_NAME
    fr.font.size = Pt(12)
    fr.font.color.rgb = WHITE

    num_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(11.24), Inches(6.92), Inches(0.50), Inches(0.46)
    )
    num_box.adjustments[0] = 0.25
    num_box.fill.solid()
    num_box.fill.fore_color.rgb = WHITE
    num_box.line.color.rgb = NAVY
    num_box.line.width = Pt(1.5)
    ntf = num_box.text_frame
    ntf.vertical_anchor = MSO_ANCHOR.MIDDLE
    np_ = ntf.paragraphs[0]
    np_.alignment = PP_ALIGN.CENTER
    nr = np_.add_run()
    nr.text = str(slide_num)
    nr.font.name = FONT_NAME
    nr.font.size = Pt(12)
    nr.font.color.rgb = MUTED_TEXT

    uny_box = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(11.92), Inches(6.95), Inches(1.41), Inches(0.50)
    )
    uny_box.fill.solid()
    uny_box.fill.fore_color.rgb = GOLD
    uny_box.line.fill.background()
    utf = uny_box.text_frame
    utf.vertical_anchor = MSO_ANCHOR.MIDDLE
    up = utf.paragraphs[0]
    up.alignment = PP_ALIGN.CENTER
    ur = up.add_run()
    ur.text = "uny.ac.id"
    ur.font.name = FONT_NAME
    ur.font.size = Pt(13)
    ur.font.color.rgb = WHITE

    return slide


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[str],
    accent_color: RGBColor = TEAL,
    bg_color: RGBColor = LIGHT_BG,
    body_size: int = 17,
) -> None:
    """Add a rounded card with colored top header strip and concise bullet points."""
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1.0)

    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(0.46),
    )
    header.fill.solid()
    header.fill.fore_color.rgb = accent_color
    header.line.fill.background()

    htf = header.text_frame
    htf.word_wrap = True
    htf.vertical_anchor = MSO_ANCHOR.MIDDLE
    htf.margin_left = Inches(0.16)
    hp = htf.paragraphs[0]
    hrun = hp.add_run()
    hrun.text = title
    hrun.font.name = FONT_NAME
    hrun.font.size = Pt(20)
    hrun.font.bold = True
    hrun.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.16),
        Inches(top + 0.54),
        Inches(width - 0.32),
        Inches(height - 0.62),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.04)
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        run = p.add_run()
        run.text = f"•  {item}"
        run.font.name = FONT_NAME
        run.font.size = Pt(body_size)
        run.font.color.rgb = DARK_TEXT


def add_code_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    code_lines: list[str],
    accent_color: RGBColor = TEAL,
    font_size: int = 13,
) -> None:
    """Add a dark code block card with Consolas monospace font (>= 12 pt per template)."""
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = CODE_BG
    card.line.color.rgb = accent_color
    card.line.width = Pt(1.5)

    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.46)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = accent_color
    header.line.fill.background()
    htf = header.text_frame
    htf.vertical_anchor = MSO_ANCHOR.MIDDLE
    htf.margin_left = Inches(0.14)
    hp = htf.paragraphs[0]
    hr = hp.add_run()
    hr.text = title
    hr.font.name = FONT_NAME
    hr.font.size = Pt(19)
    hr.font.bold = True
    hr.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(
        Inches(left + 0.14), Inches(top + 0.54), Inches(width - 0.28), Inches(height - 0.62)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(code_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(2)
        r = p.add_run()
        r.text = line
        r.font.name = CODE_FONT
        r.font.size = Pt(font_size)
        r.font.color.rgb = CODE_FG


def add_bullets_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str | None,
    bullets: list[str],
    body_size: int = 17,
    heading_color: RGBColor = NAVY,
) -> None:
    """Add a clean text box with optional 20 pt bold heading and >=16 pt bullets."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    if heading:
        p = tf.paragraphs[0]
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = heading
        r.font.name = FONT_NAME
        r.font.size = Pt(21)
        r.font.bold = True
        r.font.color.rgb = heading_color
        first = False

    for item in bullets:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = f"•  {item}"
        r.font.name = FONT_NAME
        r.font.size = Pt(body_size)
        r.font.color.rgb = DARK_TEXT


def add_picture_fit(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_width: float,
    max_height: float,
    caption: str | None = None,
) -> None:
    """Insert image preserving native aspect ratio within bounding box, with optional caption."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    avail_h = max_height - (0.35 if caption else 0.0)
    if max_width / avail_h > aspect:
        h = avail_h
        w = h * aspect
    else:
        w = max_width
        h = w / aspect

    x = left + (max_width - w) / 2.0
    y = top + (avail_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))

    if caption:
        cap_tb = slide.shapes.add_textbox(
            Inches(left), Inches(y + h + 0.04), Inches(max_width), Inches(0.32)
        )
        ctf = cap_tb.text_frame
        ctf.word_wrap = True
        cp = ctf.paragraphs[0]
        cp.alignment = PP_ALIGN.CENTER
        cr = cp.add_run()
        cr.text = caption
        cr.font.name = FONT_NAME
        cr.font.size = Pt(13)
        cr.font.italic = True
        cr.font.color.rgb = MUTED_TEXT


def style_cover_slide(slide) -> None:
    """Customize Slide 0 (UNY Cover) with project title, subtitle, and author details."""
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        top_in = sh.top.inches
        if abs(top_in - 2.80) < 0.12 and sh.width.inches > 12.0:
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = "Klasifikasi Kerusakan Bearing Motor"
            r.font.name = FONT_NAME
            r.font.size = Pt(30)
            r.font.bold = True
            r.font.color.rgb = WHITE
        elif abs(top_in - 3.40) < 0.12 and sh.width.inches > 12.0:
            sh.fill.solid()
            sh.fill.fore_color.rgb = NAVY
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = "Predictive Maintenance Berbasis Sinyal Vibrasi CWRU (ML Klasik vs 1D-CNN)"
            r.font.name = FONT_NAME
            r.font.size = Pt(20)
            r.font.bold = True
            r.font.color.rgb = WHITE
        elif abs(top_in - 4.84) < 0.15:
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = "Muhammad Nur Wicaksono  (NIM: 24051030037)"
            r.font.name = FONT_NAME
            r.font.size = Pt(18)
            r.font.bold = True
            r.font.color.rgb = NAVY
        elif abs(top_in - 5.31) < 0.15:
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = "Proyek Akhir Mata Kuliah Kecerdasan Buatan"
            r.font.name = FONT_NAME
            r.font.size = Pt(17)
            r.font.bold = True
            r.font.color.rgb = TEAL
    set_notes(
        slide,
        "Selamat pagi/siang Bapak/Ibu dan rekan-rekan. Saya Muhammad Nur Wicaksono mempresentasikan proyek akhir Kecerdasan Buatan tentang klasifikasi kerusakan bearing motor berbasis sinyal vibrasi CWRU.",
    )


def build_presentation() -> None:
    prs = Presentation(str(TEMPLATE_PATH))
    slides = list(prs.slides)
    logo_bytes = extract_uny_logo_bytes(slides[1])

    # Slide 1: Cover
    style_cover_slide(slides[0])

    # Slide 2: Deskripsi Kasus (Latar Belakang & Rumusan Masalah)
    s2 = slides[1]
    clear_template_body(s2)
    set_slide_title(s2, "Deskripsi Kasus: Latar Belakang & Tujuan")
    add_card(
        s2, 0.70, 1.35, 5.75, 5.10,
        "Urgensi Predictive Maintenance",
        [
            "Bearing adalah komponen kritis penopang poros motor induksi.",
            "Kerusakan dini memicu getaran berlebih, downtime, dan biaya tinggi.",
            "Sinyal vibrasi akselerometer memungkinkan deteksi sebelum gagal total.",
            "Dibutuhkan sistem AI otomatis yang akurat dan cepat di-inferensi.",
        ],
        accent_color=NAVY,
    )
    add_card(
        s2, 6.85, 1.35, 5.75, 5.10,
        "Tujuan & Perbandingan Model",
        [
            "Klasifikasi 10 kondisi bearing dari sinyal vibrasi mentah CWRU.",
            "Model 1 (ML Klasik): Logistic Regression, Random Forest, XGBoost.",
            "Model 2 (Deep Learning): 1D-CNN end-to-end tanpa fitur manual.",
            "Evaluasi bebas data leakage + aplikasi Desktop GUI interaktif.",
        ],
        accent_color=TEAL,
    )
    set_notes(
        s2,
        "Kerusakan bearing merupakan penyebab utama kegagalan motor industri. Proyek ini membandingkan pendekatan ML klasik berbasis fitur manual melawan Deep Learning 1D-CNN end-to-end.",
    )

    # Slide 3: Dataset CWRU & Definisi Input-Output
    s3 = slides[2]
    clear_template_body(s3)
    set_slide_title(s3, "Dataset CWRU & Definisi Input–Output")
    add_card(
        s3, 0.70, 1.35, 5.75, 2.45,
        "Input & Output Model",
        [
            "Input: Sinyal vibrasi 1D akselerometer (2.048 sampel / ~42,67 ms).",
            "Output: Prediksi 1 dari 10 kelas kondisi kesehatan bearing.",
            "Sumber: 10 file .mat mentah Drive End (48 kHz, Load 1 HP).",
        ],
        accent_color=TEAL,
        body_size=17,
    )
    add_card(
        s3, 0.70, 3.98, 5.75, 2.55,
        "10 Kelas Kondisi Bearing",
        [
            "Normal (1 kelas sehat): 483.903 sampel rekaman.",
            "Ball Fault (Ball_007, Ball_014, Ball_021): cacat bola bearing.",
            "Inner & Outer Race (007/014/021): cacat lintasan dalam/luar.",
        ],
        accent_color=ORANGE,
        body_size=17,
    )
    add_picture_fit(
        s3,
        FIG_DIR / "eda_signal_lengths.png",
        6.65, 1.45, 6.00, 4.95,
        caption="Jumlah sampel rekaman mentah per kelas (Fs = 48 kHz).",
    )
    set_notes(
        s3,
        "Kami menggunakan 10 rekaman sinyal vibrasi mentah Drive End pada 48 kHz, bukan fitur CSV jadi. Setiap input berupa satu window 2.048 sampel untuk memprediksi 1 dari 10 kelas kondisi.",
    )

    # Slide 4: EDA
    s4 = slides[3]
    clear_template_body(s4)
    set_slide_title(s4, "Exploratory Data Analysis (EDA)")
    add_picture_fit(
        s4,
        FIG_DIR / "eda_time_domain.png",
        0.55, 1.30, 6.00, 3.65,
        caption="Sinyal domain waktu (Normal vs Ball, IR, OR).",
    )
    add_picture_fit(
        s4,
        FIG_DIR / "eda_fft_spectrum.png",
        6.75, 1.30, 6.00, 3.65,
        caption="Spektrum frekuensi FFT (0–10 kHz).",
    )
    add_bullets_box(
        s4, 0.70, 5.05, 11.90, 1.65,
        "Temuan Kunci EDA:",
        [
            "Sinyal Normal beramplitudo rendah dan stabil; kerusakan memunculkan lonjakan impuls periodik.",
            "Spektrum FFT memperlihatkan puncak energi frekuensi tinggi (2–4 kHz) yang khas pada tiap cacat.",
        ],
        body_size=17,
    )
    set_notes(
        s4,
        "Pada domain waktu terlihat jelas lonjakan impuls pada kondisi rusak dibanding kondisi normal. Sementara pada spektrum FFT, energi frekuensi tinggi di kisaran 2 hingga 4 kHz membedakan jenis kerusakan.",
    )

    # Slide 5: Metode Preprocessing & Anti-Data Leakage
    s5 = slides[4]
    clear_template_body(s5)
    set_slide_title(s5, "Metode: Preprocessing & Anti-Data Leakage")
    steps = [
        ("1. Rekaman Utuh", "10 file .mat mentah\n(381k–489k sampel)", NAVY),
        ("2. Split Kronologis", "70% Awal = Train\n15% Tengah = Val\n15% Akhir = Test", TEAL),
        ("3. Sliding Window", "Potong 2.048 sampel\ndi dalam tiap segmen", GREEN),
        ("4. StandardScaler", "Fit HANYA di Train\nTransform Val & Test", ORANGE),
    ]
    box_w = 2.80
    gap = 0.25
    start_x = 0.65
    for idx, (st_title, st_body, st_col) in enumerate(steps):
        bx = start_x + idx * (box_w + gap)
        add_card(s5, bx, 1.32, box_w, 1.85, st_title, st_body.split("\n"), accent_color=st_col, body_size=16)

    add_picture_fit(
        s5,
        FIG_DIR / "split_distribution.png",
        0.65, 3.35, 7.15, 3.25,
        caption="Distribusi window: Train (1.622), Val (342), Test (342).",
    )
    add_card(
        s5, 8.00, 3.35, 4.65, 3.15,
        "Mengapa Anti-Leakage?",
        [
            "Random split membuat window bertetangga masuk Train & Test.",
            "Split kronologis menguji generalisasi ke segmen waktu baru.",
            "Test set tidak pernah disentuh saat scaling maupun tuning.",
        ],
        accent_color=NAVY,
        body_size=16,
    )
    set_notes(
        s5,
        "Poin metodologi paling krusial adalah pemisahan kronologis 70-15-15 per rekaman sebelum windowing. Dengan cara ini, tidak ada kebocoran informasi temporal antara data latih, validasi, dan uji.",
    )

    # Slide 6: Metode Model 1 — ML Klasik
    s6 = slides[5]
    clear_template_body(s6)
    set_slide_title(s6, "Metode Model 1: Baseline ML Klasik")
    add_card(
        s6, 0.70, 1.35, 5.85, 2.55,
        "11 Fitur Manual (Time + FFT)",
        [
            "Domain Waktu (7): Mean, RMS, Std, Kurtosis, Skewness, Peak-to-Peak, Crest.",
            "Domain Frekuensi (4): FFT Peak Freq, Peak Mag, Spectral Energy, Centroid.",
            "Setiap window 2.048 titik diringkas menjadi vektor 11 fitur.",
        ],
        accent_color=TEAL,
        body_size=16,
    )
    add_card(
        s6, 0.70, 4.10, 5.85, 2.40,
        "3 Model & Tuning (Validation Set)",
        [
            "Logistic Regression (baseline linear, C=50.0).",
            "Random Forest (100 trees) & XGBoost (200 trees, depth=3, lr=0.1).",
            "Pemilihan hyperparameter murni memakai Validation Set.",
        ],
        accent_color=NAVY,
        body_size=16,
    )
    add_picture_fit(
        s6,
        FIG_DIR / "ml_val_comparison.png",
        6.75, 1.50, 5.90, 4.85,
        caption="Performa Validation Set ketiga model ML Klasik.",
    )
    set_notes(
        s6,
        "Pada Model 1 (ML Klasik), setiap window sinyal diekstrak menjadi 11 fitur statistik domain waktu dan frekuensi, lalu dilatih menggunakan Logistic Regression, Random Forest, dan XGBoost pada Validation Set.",
    )

    # Slide 7: Metode Model 2 — Deep Learning 1D-CNN
    s7 = slides[6]
    clear_template_body(s7)
    set_slide_title(s7, "Metode Model 2: Deep Learning (1D-CNN)")
    add_card(
        s7, 0.70, 1.35, 11.90, 1.95,
        "Arsitektur End-to-End (Tanpa Fitur Manual)",
        [
            "Input langsung sinyal vibrasi mentah ternormalisasi (1 × 2.048) dengan 49.290 parameter.",
            "4 blok Conv1D (16→32→64→128 filter) + BatchNorm + ReLU + MaxPool + AdaptiveAvgPool.",
            "Pelatihan: Adam (lr=1e-3, batch=32, max 40 epoch), Early Stopping & Checkpoint pada val_loss.",
        ],
        accent_color=NAVY,
        body_size=17,
    )
    add_picture_fit(
        s7,
        FIG_DIR / "1dcnn_training_curves.png",
        0.70, 3.45, 11.90, 3.20,
        caption="Kurva Training vs Validation Loss & Accuracy 1D-CNN selama 40 epoch.",
    )
    set_notes(
        s7,
        "Berbeda dengan ML klasik, Model 2 (1D-CNN) membaca langsung gelombang mentah 2.048 sampel tanpa ekstraksi fitur manual. Kurva training menunjukkan konvergensi cepat dan stabil dengan validation accuracy 100%.",
    )

    # Slide 8: Model Matematika & Metrik Evaluasi (dari Template Slide 3)
    s8 = slides[7]
    clear_template_body(s8)
    set_slide_title(s8, "Model Matematika & Metrik Evaluasi")
    add_card(
        s8, 0.70, 1.32, 5.80, 3.05,
        "Model 1: Ekstraksi Fitur & XGBoost",
        [
            "RMS = √( (1/N) Σ x[n]² ),  Crest = max|x[n]| / RMS",
            "FFT: X[k] = Σ x[n] · e^(−j 2π k n / N)",
            "Energi Spektral: E = Σ |X[k]|²",
            "XGBoost: ŷᵢ = Σₘ fₘ(xᵢ),  fₘ ∈ F (ensemble M pohon)",
        ],
        accent_color=TEAL,
        body_size=16,
    )
    add_card(
        s8, 6.80, 1.32, 5.80, 3.05,
        "Model 2: 1D-CNN & Cross-Entropy",
        [
            "Konvolusi 1D: zⱼ[t] = ReLU( Σₖ wⱼ,ₖ · x[t+k] + bⱼ )",
            "Global Pooling: gⱼ = (1/T) Σₜ zⱼ[t]  (AdaptiveAvgPool)",
            "Softmax: P(y=c | g) = exp(u_c) / Σ_m exp(u_m)",
            "Loss: L = − Σ_c y_c · log P(y=c | g)",
        ],
        accent_color=NAVY,
        body_size=16,
    )
    add_card(
        s8, 0.70, 4.55, 11.90, 1.95,
        "Metrik Evaluasi pada Test Set (10 Kelas Seimbang)",
        [
            "Accuracy = (Jumlah Prediksi Benar) / (Total Sampel Uji = 342)",
            "Macro F1-Score = (1/10) Σ_c  2 · (Precision_c · Recall_c) / (Precision_c + Recall_c)",
        ],
        accent_color=GREEN,
        body_size=17,
    )
    set_notes(
        s8,
        "Slide ini merangkum formulasi matematis kedua pendekatan. Model 1 menghitung RMS, Crest Factor, dan spektrum FFT untuk XGBoost, sedangkan Model 2 menerapkan konvolusi 1D dan Softmax Cross-Entropy. Evaluasi memakai Accuracy dan Macro F1-Score.",
    )

    # Slide 9: Code Model (dari Template Slide 4)
    s9 = slides[8]
    clear_template_body(s9)
    set_slide_title(s9, "Code Model (Python: scikit-learn, XGBoost, PyTorch)")
    add_code_card(
        s9, 0.65, 1.32, 5.90, 5.20,
        "Model 1: Fitur + XGBoost (src/features.py)",
        [
            "def extract_window_features(w, fs=48000):",
            "    rms = np.sqrt(np.mean(w ** 2))",
            "    crest = np.max(np.abs(w)) / max(rms, 1e-12)",
            "    freqs, mag = compute_fft_spectrum(w, fs=fs)",
            "    energy = np.sum(mag ** 2)",
            "    return np.array([mean, rms, std, kurt,",
            "        skew, ptp, crest, peak_f, peak_m, energy])",
            "",
            "# Notebook 03: Tuning pada Validation Set",
            "xgb = XGBClassifier(n_estimators=200,",
            "    max_depth=3, learning_rate=0.1)",
            "xgb.fit(F_train, y_train)",
        ],
        accent_color=TEAL,
        font_size=13,
    )
    add_code_card(
        s9, 6.78, 1.32, 5.90, 5.20,
        "Model 2: 1D-CNN (src/cnn_model.py)",
        [
            "class CNN1D(nn.Module):",
            "    def __init__(self, num_classes=10):",
            "        super().__init__()",
            "        self.features = nn.Sequential(",
            "            nn.Conv1d(1, 16, 15, stride=2, padding=7),",
            "            nn.BatchNorm1d(16), nn.ReLU(), nn.MaxPool1d(2),",
            "            nn.Conv1d(16, 32, 9, padding=4), ... ,",
            "            nn.Conv1d(64, 128, 3, padding=1),",
            "            nn.AdaptiveAvgPool1d(1),",
            "        )",
            "        self.classifier = nn.Sequential(",
            "            nn.Flatten(), nn.Dropout(0.3),",
            "            nn.Linear(128, 64), nn.ReLU(),",
            "            nn.Linear(64, num_classes))",
        ],
        accent_color=NAVY,
        font_size=13,
    )
    set_notes(
        s9,
        "Implementasi dibangun modular dalam Python 3.14 menggunakan scikit-learn, XGBoost, dan PyTorch. Kode inti ekstraktor fitur dan kelas CNN1D dipisahkan di folder src agar konsisten antara training, evaluasi, dan GUI.",
    )

    # Slide 10: Hasil Evaluasi Akhir (Test Set — 342 Sampel)
    s10 = slides[9]
    clear_template_body(s10)
    set_slide_title(s10, "Hasil: 1D-CNN 100% Akurat & 3,4x Lebih Cepat")

    rows_data = [
        ["Model", "Pendekatan", "Test Accuracy", "Macro F1-Score", "Inferensi (ms/sampel)"],
        ["1D-CNN (PyTorch)", "Deep Learning (End-to-End)", "100.00%", "1.0000", "0.26 ms"],
        ["Logistic Regression", "ML Klasik (11 Fitur)", "95.61%", "0.9558", "0.88 ms"],
        ["Random Forest", "ML Klasik (11 Fitur)", "95.03%", "0.9495", "0.98 ms"],
        ["XGBoost", "ML Klasik (11 Fitur)", "95.03%", "0.9489", "0.89 ms"],
    ]
    tbl_shape = s10.shapes.add_table(5, 5, Inches(0.70), Inches(1.32), Inches(11.90), Inches(2.55))
    table = tbl_shape.table
    col_widths = [Inches(2.55), Inches(3.25), Inches(1.90), Inches(2.00), Inches(2.20)]
    for ci, cw in enumerate(col_widths):
        table.columns[ci].width = cw

    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = NAVY
            elif r_idx == 1:
                cell.fill.fore_color.rgb = HIGHLIGHT_BG
            else:
                cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 0 else LIGHT_BG
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx < 2 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = val
            run.font.name = FONT_NAME
            run.font.size = Pt(16)
            run.font.bold = r_idx in (0, 1)
            run.font.color.rgb = WHITE if r_idx == 0 else (GREEN if r_idx == 1 else DARK_TEXT)

    add_picture_fit(
        s10,
        FIG_DIR / "model_comparison.png",
        0.70, 4.05, 11.90, 2.60,
        caption="Konsisten dengan temuan Zhang et al. (2017): 1D-CNN melampaui fitur statistik manual pada CWRU.",
    )
    set_notes(
        s10,
        "Pada 342 sampel uji, 1D-CNN meraih akurasi 100% dan Macro F1 1.0000 dengan waktu inferensi 0,26 ms per sampel, sekitar 3,4 kali lebih cepat daripada ML klasik yang membutuhkan waktu komputasi FFT.",
    )

    # Slide 11: Analisis Confusion Matrix
    s11 = slides[10]
    clear_template_body(s11)
    set_slide_title(s11, "Hasil: Analisis Confusion Matrix (Test Set)")
    add_picture_fit(
        s11,
        FIG_DIR / "cm_all_models.png",
        0.55, 1.25, 6.75, 5.45,
        caption="Confusion Matrix 4 model pada Test Set (342 sampel).",
    )
    add_card(
        s11, 7.50, 1.35, 5.15, 5.20,
        "Temuan Error Analysis",
        [
            "1D-CNN memprediksi 342/342 sampel tepat (0 kesalahan).",
            "Kelas Normal, IR_007, IR_021, dan OR_007 nyaris 100% di semua model.",
            "ML Klasik masih tertukar di Ball_007 vs Ball_021 (4–5 sampel).",
            "Fitur statistik global kehilangan pola impuls lokal antar keparahan cacat.",
        ],
        accent_color=TEAL,
        body_size=17,
    )
    set_notes(
        s11,
        "Jika kita bedah confusion matrix, model ML klasik sebagian besar tertukar antara tingkat keparahan Ball_007 dan Ball_021 karena fitur statistik rata-rata menghilangkan detail impuls lokal, sedangkan 1D-CNN menangkapnya sempurna.",
    )

    # Slide 12: Demo Sistem (Desktop GUI)
    s12 = add_uny_content_slide(prs, "Demo Sistem: Desktop GUI (app_gui.py)", 12, logo_bytes)
    add_card(
        s12, 0.70, 1.28, 5.80, 1.85,
        "Aplikasi Native (Tkinter + Matplotlib)",
        [
            "Pilih sampel Test Set (filter kelas / acak) atau file .mat mentah.",
            "Bandingkan langsung 4 model secara real-time.",
        ],
        accent_color=NAVY,
        body_size=16,
    )
    add_card(
        s12, 6.75, 1.28, 5.85, 1.85,
        "Output Diagnostik Interaktif",
        [
            "Menampilkan prediksi kelas, confidence (%), dan latensi (ms).",
            "Plot sinyal waktu, FFT (0–10 kHz), dan probabilitas 10 kelas.",
        ],
        accent_color=TEAL,
        body_size=16,
    )
    add_picture_fit(
        s12,
        FIG_DIR / "demo_inference.png",
        0.70, 3.25, 11.90, 3.40,
        caption="Output inferensi interaktif: Sampel Test #0 -> Prediksi Normal (Confidence 100.0%).",
    )
    set_notes(
        s12,
        "Untuk demo dan pengujian langsung, kami membangun aplikasi desktop Tkinter di app_gui.py. Pengguna dapat memilih sampel Test Set atau file mat mentah dan membandingkan keempat model secara interaktif.",
    )

    # Slide 13: Kesimpulan, Kelebihan-Keterbatasan & Saran
    s13 = add_uny_content_slide(prs, "Kesimpulan, Kelebihan–Keterbatasan & Saran", 13, logo_bytes)
    add_card(
        s13, 0.65, 1.32, 3.85, 5.20,
        "Kesimpulan Utama",
        [
            "1D-CNN meraih Akurasi 100% & Macro F1 1.0000 pada Test Set.",
            "Inferensi 1D-CNN 0,26 ms/sampel, >3x lebih cepat dari ML klasik.",
            "Split kronologis menjamin evaluasi valid bebas data leakage.",
        ],
        accent_color=GREEN,
        body_size=16,
    )
    add_card(
        s13, 4.74, 1.32, 3.85, 5.20,
        "Kelebihan & Keterbatasan",
        [
            "ML Klasik: fitur mudah diinterpretasi, namun akurasi ~95%.",
            "1D-CNN: fitur otomatis & 100% akurat, namun butuh lebih banyak epoch.",
            "Keterbatasan: dataset saat ini hanya pada beban motor 1 HP.",
        ],
        accent_color=NAVY,
        body_size=16,
    )
    add_card(
        s13, 8.83, 1.32, 3.85, 5.20,
        "Saran Pengembangan",
        [
            "Uji generalisasi lintas beban motor (cross-load 0–3 HP).",
            "Uji ketahanan terhadap noise sinyal industri nyata.",
            "Kuantisasi ONNX/INT8 untuk deployment pada edge device.",
        ],
        accent_color=ORANGE,
        body_size=16,
    )
    set_notes(
        s13,
        "Kesimpulannya, 1D-CNN unggul baik dari akurasi maupun kecepatan inferensi, sementara ML klasik unggul di interpretabilitas fitur. Ke depan, model perlu diuji pada variasi beban motor 0 hingga 3 HP.",
    )

    # Slide 14: Daftar Pustaka (IEEE Format - dari Template Slide 10)
    s14 = add_uny_content_slide(prs, "Daftar Pustaka (Referensi Ilmiah)", 14, logo_bytes)
    add_card(
        s14, 0.70, 1.35, 11.90, 5.15,
        "Referensi Utama (Format IEEE)",
        [
            "[1] W. A. Smith and R. B. Randall, \"Rolling element bearing diagnostics using the Case Western Reserve University data: A benchmark study,\" Mechanical Systems and Signal Processing, vol. 64–65, pp. 100–131, 2015.",
            "[2] W. Zhang, G. Peng, C. Li, Y. Chen, and Z. Zhang, \"A New Deep Learning Model for Fault Diagnosis with Good Anti-Noise and Domain Adaptation Ability on Raw Vibration Signals,\" Sensors, vol. 17, no. 2, p. 425, 2017.",
            "[3] T. Chen and C. Guestrin, \"XGBoost: A Scalable Tree Boosting System,\" in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785–794.",
            "[4] Case Western Reserve University Bearing Data Center, \"Seeded Fault Test Data,\" Kaggle Dataset: brjapon/cwru-bearing-datasets.",
        ],
        accent_color=TEAL,
        body_size=16,
    )
    set_notes(
        s14,
        "Berikut adalah daftar pustaka ilmiah yang menjadi acuan benchmark dataset CWRU, arsitektur 1D-CNN pada sinyal vibrasi mentah, serta algoritma XGBoost.",
    )

    # Slide 15: Penutup & Tanya Jawab
    s15 = prs.slides.add_slide(prs.slide_layouts[1])
    top_bar = s15.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.33), Inches(0.28))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = TEAL
    top_bar.line.fill.background()

    bot_bar = s15.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), Inches(13.33), Inches(0.55))
    bot_bar.fill.solid()
    bot_bar.fill.fore_color.rgb = NAVY
    bot_bar.line.fill.background()

    hero = s15.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.40), Inches(1.55), Inches(10.53), Inches(4.10)
    )
    hero.adjustments[0] = 0.05
    hero.fill.solid()
    hero.fill.fore_color.rgb = NAVY
    hero.line.fill.background()

    tb = s15.shapes.add_textbox(Inches(1.80), Inches(2.05), Inches(9.73), Inches(3.20))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(18)
    r1 = p1.add_run()
    r1.text = "Terima Kasih & Tanya Jawab"
    r1.font.name = FONT_NAME
    r1.font.size = Pt(36)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_after = Pt(14)
    r2 = p2.add_run()
    r2.text = "Klasifikasi Kerusakan Bearing Motor (CWRU Predictive Maintenance)"
    r2.font.name = FONT_NAME
    r2.font.size = Pt(20)
    r2.font.color.rgb = CYAN

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    r3 = p3.add_run()
    r3.text = "Muhammad Nur Wicaksono (24051030037)  |  Notebook 01–05  |  GUI (app_gui.py)"
    r3.font.name = FONT_NAME
    r3.font.size = Pt(17)
    r3.font.color.rgb = WHITE

    set_notes(
        s15,
        "Demikian presentasi proyek akhir Kecerdasan Buatan kami. Terima kasih atas perhatiannya, silakan jika ada pertanyaan atau diskusi.",
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PATH))
    print(f"Presentasi berhasil disimpan ke: {OUTPUT_PATH} (total {len(prs.slides)} slide)")


if __name__ == "__main__":
    build_presentation()
