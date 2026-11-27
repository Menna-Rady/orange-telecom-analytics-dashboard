"""Render rag-n8n/architecture.png from the Orange palette (no network needed)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H = 1600, 900
ORANGE = "#FF7900"
DARK = "#1A1A1A"
PANEL = "#242424"
WHITE = "#FFFFFF"
GREY = "#9A9A9A"


def font(size: int, bold: bool = False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    candidates = [Path("C:/Windows/Fonts") / name, Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf")]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def box(draw, x, y, w, h, label, accent=False):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=PANEL, outline=ORANGE if accent else "#3A3A3A", width=2)
    draw.text((x + 16, y + 12), label, font=font(21, accent), fill=ORANGE if accent else WHITE)


def arrow(draw, x1, y1, x2, y2):
    draw.line([x1, y1, x2, y2], fill=ORANGE, width=3)
    draw.polygon([(x2, y2), (x2 - 9, y2 - 14), (x2 + 9, y2 - 14)], fill=ORANGE)
    for offset in (0, 12, 24):
        cy = y1 + offset
        if cy < y2 - 20:
            draw.ellipse([x1 - 4, cy - 4, x1 + 4, cy + 4], fill=WHITE)


def main():
    image = Image.new("RGB", (W, H), DARK)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, W, 6], fill=ORANGE)
    draw.text((70, 46), "RAG in n8n", font=font(54, True), fill=WHITE)
    draw.text((70, 112), "Two workflows: index private documents, then answer Telegram questions from them", font=font(24), fill=GREY)

    headers = [(90, "Add Data — manual", [("Execute Workflow trigger", True), ("Google Drive: search files", False), ("Download file1", False), ("Qdrant: insert vectors", True)])]
    headers.append((830, "Retrieve Data — Telegram", [("Telegram trigger", True), ("AI Agent · Gemini + OpenRouter", True), ("Vector store tool", False), ("Telegram: send text", True)]))

    for x, title, nodes in headers:
        draw.text((x, 180), title, font=font(28, True), fill=ORANGE)
        y = 240
        for index, (label, accent) in enumerate(nodes):
            box(draw, x, y, 620, 74, label, accent)
            if index < len(nodes) - 1:
                arrow(draw, x + 30, y + 74, x + 30, y + 112)
            y += 112

    draw.text((90, 700), "Default Data Loader + OpenAI Embeddings feed the Qdrant insert node", font=font(21), fill=GREY)
    draw.text((830, 700), "Simple Memory holds conversation context · OpenAI Embeddings1 feeds Qdrant1", font=font(21), fill=GREY)
    draw.text((90, 800), "All credentials, folder IDs, chat IDs and Qdrant details are placeholders in the published JSON", font=font(21, True), fill=ORANGE)
    image.save(ROOT / "architecture.png")
    print(f"wrote {ROOT / 'architecture.png'}")


if __name__ == "__main__":
    main()
