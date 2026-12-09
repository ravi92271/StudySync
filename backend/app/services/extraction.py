"""Turn uploaded files into plain text/markdown for StudySync.

PowerPoint files are read slide by slide: text, tables, speaker notes, and
pictures. Pictures are described by a local vision model (via Ollama) so that
diagrams and screenshots end up in the notes too.
"""
import base64
import hashlib
import logging
import os
from io import BytesIO

from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

logger = logging.getLogger(__name__)

# Any Ollama model that accepts images works (e.g. "gemma3:4b", "qwen2.5vl:3b", "llava").
# Install one with `ollama pull gemma3:4b`, or override with STUDYSYNC_VISION_MODEL.
VISION_MODEL = os.getenv("STUDYSYNC_VISION_MODEL", "gemma3:4b")

MIN_IMAGE_SIDE = 100   # skip icons, bullets, and decorative slivers
MAX_IMAGE_SIDE = 1024  # downscale big pictures so the vision model stays fast
MAX_IMAGES = 30        # cap per deck so uploads don't run forever

IMAGE_PROMPT = (
    "This image comes from a lecture slide. Describe what it shows in 1-3 sentences "
    "so a student could study from the description. If it is a chart, diagram, or "
    "table, state what it represents and its key labels or takeaways. If it contains "
    "text, transcribe the important text. If it is purely decorative (a logo, stock "
    "photo, or background), reply with exactly: DECORATIVE"
)


def _prepare_image(blob: bytes) -> str | None:
    """Return a base64 PNG for the vision model, or None if the image is unusable."""
    try:
        with Image.open(BytesIO(blob)) as img:
            if min(img.size) < MIN_IMAGE_SIDE:
                return None
            img = img.convert("RGB")
            img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
            out = BytesIO()
            img.save(out, format="PNG")
            return base64.b64encode(out.getvalue()).decode("ascii")
    except Exception:  # unsupported formats such as EMF/WMF, corrupt images
        return None


def _describe_image(model: ChatOllama, b64_png: str) -> str:
    message = HumanMessage(
        content=[
            {"type": "text", "text": IMAGE_PROMPT},
            {"type": "image_url", "image_url": f"data:image/png;base64,{b64_png}"},
        ]
    )
    return str(model.invoke([message]).content).strip()


def _iter_shapes(shapes):
    """Yield every shape, descending into groups."""
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from _iter_shapes(shape.shapes)
        else:
            yield shape


def extract_pptx(data: bytes) -> str:
    """Read a .pptx file and return markdown with text, notes, and image descriptions."""
    prs = Presentation(BytesIO(data))

    vision: ChatOllama | None = None
    vision_failed = False
    seen: set[str] = set()
    images_read = 0
    images_skipped = 0
    sections: list[str] = []

    for number, slide in enumerate(prs.slides, start=1):
        title = slide.shapes.title.text.strip() if slide.shapes.title is not None and slide.shapes.title.has_text_frame else ""
        lines = [f"## Slide {number}" + (f": {title}" if title else "")]

        for shape in _iter_shapes(slide.shapes):
            if shape.has_text_frame and shape != slide.shapes.title:
                text = "\n".join(p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip())
                if text:
                    lines.append(text)

            elif getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                    lines.append("| " + " | ".join(cells) + " |")

            elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                digest = hashlib.sha1(shape.image.blob).hexdigest()
                if digest in seen:  # same logo/image repeated on many slides
                    continue
                seen.add(digest)
                b64 = _prepare_image(shape.image.blob)
                if b64 is None:
                    continue
                if images_read >= MAX_IMAGES or vision_failed:
                    images_skipped += 1
                    continue
                try:
                    if vision is None:
                        vision = ChatOllama(model=VISION_MODEL, num_ctx=4096)
                    description = _describe_image(vision, b64)
                except Exception as exc:
                    logger.warning("Vision model %s failed: %s", VISION_MODEL, exc)
                    vision_failed = True
                    images_skipped += 1
                    continue
                images_read += 1
                if description and description.upper().strip(". ") != "DECORATIVE":
                    lines.append(f"[Image: {description}]")

        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame
            if notes is not None and notes.text.strip():
                lines.append(f"Speaker notes: {notes.text.strip()}")

        sections.append("\n\n".join(lines))

    if images_skipped:
        reason = (
            f"the vision model '{VISION_MODEL}' was unavailable"
            if vision_failed else "the per-deck image limit was reached"
        )
        sections.append(f"[Note: {images_skipped} image(s) were not described because {reason}.]")

    return "\n\n".join(sections)