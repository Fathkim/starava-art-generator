
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "outputs" / "batch_ga_weight_002"

SAMPLES = [
    "animal_001",
    "vehicle_026",
    "nature_046",
    "object_066",
    "symbol_086"
]

MAX_WIDTH = 1600
PADDING = 35
TITLE_HEIGHT = 65

def main():
    images = []

    for name in SAMPLES:
        path = OUTPUT_DIR / name / f"{name}_shape_comparison.png"

        if not path.exists():
            raise FileNotFoundError(f"File tidak ditemukan: {path}")

        image = Image.open(path).convert("RGB")
        ratio = MAX_WIDTH / image.width
        new_height = int(image.height * ratio)

        image = image.resize(
            (MAX_WIDTH, new_height),
            Image.Resampling.LANCZOS
        )

        images.append((name, image))

    total_height = PADDING

    for _, image in images:
        total_height += TITLE_HEIGHT + image.height + PADDING

    canvas = Image.new(
        "RGB",
        (MAX_WIDTH + 2 * PADDING, total_height),
        "white"
    )

    draw = ImageDraw.Draw(canvas)

    try:
        font = ImageFont.truetype("Arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()

    y = PADDING

    for name, image in images:
        draw.text(
            (PADDING, y),
            name.upper(),
            fill="black",
            font=font
        )

        y += TITLE_HEIGHT

        canvas.paste(image, (PADDING, y))

        y += image.height + PADDING

    output_path = OUTPUT_DIR / "visual_summary_five_categories.png"

    canvas.save(output_path)

    print("=" * 50)
    print("VISUAL SUMMARY COMPLETED")
    print("=" * 50)
    print("Total samples:", len(images))
    print("Output:", output_path)


if __name__ == "__main__":
    main()
