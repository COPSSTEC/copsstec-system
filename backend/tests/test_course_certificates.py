import re
import zlib
from types import SimpleNamespace

from app.modules.courses.infrastructure.certificates import SimplePdfCertificateGenerator


def _pdf_text_streams(pdf: bytes) -> bytes:
    chunks = [pdf]
    for dictionary, stream in re.findall(rb"<<(.*?)>>\s*stream\r?\n(.*?)\r?\nendstream", pdf, re.DOTALL):
        if b"/FlateDecode" in dictionary:
            chunks.append(zlib.decompress(stream))
    return b"\n".join(chunks)


def _course(title: str = "Curso de seguridad") -> SimpleNamespace:
    return SimpleNamespace(
        title=title,
        date_course="31/08/2026",
        date_course_final="31/08/2026",
        capacitator="",
    )


def _inscription(names: str, lastname: str) -> SimpleNamespace:
    return SimpleNamespace(names=names, lastname=lastname)


def test_course_certificate_contains_background_and_personalized_data() -> None:
    pdf = SimplePdfCertificateGenerator().generate(
        _course(),
        _inscription("María Fernanda", "Guzmán Villavicencio"),
        "CUR-11-000009",
    )

    assert pdf.startswith(b"%PDF-")
    assert b"/Subtype /Image" in pdf
    content = _pdf_text_streams(pdf)
    assert b"Mar" in content and b"Fernanda" in content and b"Villavicencio" in content
    assert b"CUR-11-000009" in content


def test_course_certificate_keeps_long_name_and_title_inside_layout() -> None:
    long_name = "María Fernanda de los Ángeles" 
    long_lastname = "Guzmán Villavicencio de la Torre y Cárdenas"
    long_title = (
        "Cálculo avanzado de la responsabilidad patronal, prevención integral y gestión estratégica "
        "de riesgos laborales en organizaciones ecuatorianas"
    )
    pdf = SimplePdfCertificateGenerator().generate(
        _course(long_title),
        _inscription(long_name, long_lastname),
        "CUR-11-000009",
    )

    assert pdf.startswith(b"%PDF-")
    assert b"/Subtype /Image" in pdf
    content = _pdf_text_streams(pdf)
    assert b"Mar" in content and b"Fernanda" in content
    assert b"responsabilidad patronal" in content
    assert b"riesgos laborales" in content
