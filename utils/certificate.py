from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import textwrap


def generate_certificate(
    template_path,
    text_template,
    user_data,
    result_data,
    output_path
):

    img = Image.open(template_path)
    draw = ImageDraw.Draw(img)

    width, height = img.size

    # =========================
    # FONTS
    # =========================
    name_font = ImageFont.truetype("arial.ttf", 70)
    text_font = ImageFont.truetype("arial.ttf", 32)
    small_font = ImageFont.truetype("arial.ttf", 28)

    # =========================
    # USER NAME (CENTER - HIGHER)
    # =========================
    fullname = user_data["fullname"]

    name_bbox = draw.textbbox((0, 0), fullname, font=name_font)
    name_width = name_bbox[2] - name_bbox[0]

    name_x = (width - name_width) / 2
    name_y = height / 2 - 190   # 🔥 TEPAROQ KO‘TARILDI

    draw.text(
        (name_x, name_y),
        fullname,
        fill="black",
        font=name_font
    )

    # =========================
    # UNDERLINE
    # =========================
    line_y = name_y + 100

    draw.line(
        [(name_x, line_y), (name_x + name_width, line_y)],
        fill="black",
        width=3
    )

    # =========================
    # TEXT (AUTO WRAP INSIDE BOX)
    # =========================
    max_width_chars = 55  # 🔥 qator uzunligi

    wrapped_text = textwrap.fill(text_template, width=max_width_chars)

    text_bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=text_font)
    text_width = text_bbox[2] - text_bbox[0]

    text_x = (width - text_width) / 2
    text_y = line_y + 20

    # RAMKA (TEXT BOX)
    padding = 2

    box_x1 = text_x - padding
    box_y1 = text_y - padding
    box_x2 = text_x + text_width + padding
    box_y2 = text_y + (len(wrapped_text.split("\n")) * 40) + padding

    draw.rectangle(
        [(box_x1, box_y1), (box_x2, box_y2)],
        outline="white",
        width=2
    )

    draw.multiline_text(
        (text_x, text_y),
        wrapped_text,
        fill="black",
        font=text_font,
        align="center"
    )

    # =========================
    # RESULT (SCORE)
    # =========================
    """score_text = f"Natija: {result_data['score']}/{result_data['total']} ({result_data['title']})"

    score_bbox = draw.textbbox((0, 0), score_text, font=text_font)
    score_width = score_bbox[2] - score_bbox[0]

    score_x = (width - score_width) / 2
    score_y = text_y + 180

    draw.text(
        (score_x, score_y),
        score_text,
        fill="black",
        font=text_font
    )"""

    # =========================
    # DATE (RIGHT SIDE + UP)
    # =========================
    today = datetime.now().strftime("%Y-%m-%d")

    draw.text(
        (width - 1000, height - 160),   # 🔥 o‘ngga + tepaga
        f"Sana: {today}",
        fill="black",
        font=small_font
    )

    # =========================
    # SAVE
    # =========================
    img.save(output_path)