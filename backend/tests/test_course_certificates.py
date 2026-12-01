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


def test_generating_existing_certificate_replaces_legacy_pdf() -> None:
    from datetime import datetime

    from app.modules.courses.application.use_cases import ManageCourseInscriptionsUseCase

    inscription = SimpleNamespace(
        id=9,
        course_id=11,
        attended_at=datetime(2026, 8, 31),
        names="Franz Paul",
        lastname="Guzmán Galarza",
    )
    course = _course("Cálculo de la responsabilidad patronal")
    course.id = 11
    existing = SimpleNamespace(
        id=4,
        course_id=11,
        course_inscription_id=9,
        certificate_code="CUR-11-000009",
        pdf_path="storage/courses/certificates/11/CUR-11-000009.pdf",
    )

    class Repository:
        def get_inscription(self, _inscription_id: int):
            return inscription

        def get_certificate_by_inscription(self, _inscription_id: int):
            return existing

        def get_course(self, _course_id: int):
            return course

        def upsert_certificate(self, **kwargs):
            existing.pdf_path = kwargs["pdf_path"]
            return existing

    class Storage:
        saved: bytes | None = None

        def save_certificate_pdf(self, _course_id: int, _code: str, content: bytes) -> str:
            self.saved = content
            return "https://storage.example/new-certificate.pdf"

    storage = Storage()
    use_case = ManageCourseInscriptionsUseCase(
        repository=Repository(),
        notifier=SimpleNamespace(),
        storage=storage,
        certificate_generator=SimplePdfCertificateGenerator(),
    )

    refreshed = use_case.generate_certificate(inscription.id)

    assert refreshed is existing
    assert refreshed.pdf_path == "https://storage.example/new-certificate.pdf"
    assert storage.saved is not None
    assert b"/Subtype /Image" in storage.saved
