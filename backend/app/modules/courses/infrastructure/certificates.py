from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from app.modules.courses.domain.entities import Course, CourseInscription

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
CERTIFICATE_BACKGROUND = ASSETS_DIR / "fondo.webp"
PAGE_SIZE = landscape(A4)
PAGE_WIDTH, PAGE_HEIGHT = PAGE_SIZE


def _fit_lines(text: str, font_name: str, max_size: float, min_size: float, width: float) -> tuple[float, list[str]]:
    normalized = " ".join((text or "").split())
    size = max_size
    while size > min_size and stringWidth(normalized, font_name, size) > width:
        size -= 0.5
    lines = simpleSplit(normalized, font_name, size, width) or [""]
    return size, lines


def _draw_centered_lines(
    pdf: canvas.Canvas,
    text: str,
    *,
    y: float,
    width: float,
    font_name: str,
    max_size: float,
    min_size: float,
    leading: float,
    max_lines: int,
) -> float:
    size, lines = _fit_lines(text, font_name, max_size, min_size, width)
    if len(lines) > max_lines:
        # Keep the text within the template's reserved area even for unusually long titles.
        size = min_size
        lines = simpleSplit(" ".join((text or "").split()), font_name, size, width)
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            last = lines[-1]
            while last and stringWidth(f"{last}…", font_name, size) > width:
                last = last[:-1].rstrip()
            lines[-1] = f"{last}…"

    pdf.setFont(font_name, size)
    for index, line in enumerate(lines):
        pdf.drawCentredString(PAGE_WIDTH / 2, y - index * leading, line)
    return y - len(lines) * leading


class SimplePdfCertificateGenerator:
    def generate(
        self,
        course: Course,
        inscription: CourseInscription,
        certificate_code: str,
    ) -> bytes:
        if not CERTIFICATE_BACKGROUND.is_file():
            raise FileNotFoundError(f"No se encontró el fondo del certificado: {CERTIFICATE_BACKGROUND}")

        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=PAGE_SIZE, pageCompression=0)
        pdf.drawImage(
            ImageReader(str(CERTIFICATE_BACKGROUND)),
            0,
            0,
            width=PAGE_WIDTH,
            height=PAGE_HEIGHT,
            preserveAspectRatio=False,
            mask="auto",
        )

        safe_width = PAGE_WIDTH - 220
        participant_name = " ".join(part for part in (inscription.names, inscription.lastname or "") if part).strip()
        _draw_centered_lines(
            pdf,
            participant_name,
            y=PAGE_HEIGHT - 229,
            width=safe_width,
            font_name="Helvetica-Bold",
            max_size=28,
            min_size=18,
            leading=30,
            max_lines=2,
        )

        title_bottom = _draw_centered_lines(
            pdf,
            course.title,
            y=PAGE_HEIGHT - 335,
            width=safe_width,
            font_name="Helvetica-Bold",
            max_size=23,
            min_size=15,
            leading=25,
            max_lines=3,
        )

        course_dates = " – ".join(value for value in (course.date_course, course.date_course_final) if value)
        if course_dates:
            _draw_centered_lines(
                pdf,
                f"{course_dates}  ·  {certificate_code}  ·  {datetime.now().strftime('%d/%m/%Y')}",
                y=title_bottom + 10,
                width=safe_width,
                font_name="Helvetica",
                max_size=11,
                min_size=9,
                leading=12,
                max_lines=1,
            )

        pdf.save()
        return buffer.getvalue()
