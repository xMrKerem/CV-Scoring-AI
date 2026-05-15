from functools import lru_cache
from io import BytesIO


def _build_converter(do_ocr: bool):
    try:
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import PdfPipelineOptions
        from docling.document_converter import DocumentConverter, PdfFormatOption
    except ImportError as exc:
        raise RuntimeError(
            "Docling yüklü değil. PDF parsing için `docling` bağımlılığı gerekli."
        ) from exc

    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_ocr = do_ocr
    pipeline_options.force_backend_text = not do_ocr
    pipeline_options.do_table_structure = False
    pipeline_options.generate_page_images = False
    pipeline_options.generate_picture_images = False

    return DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
        }
    )


@lru_cache(maxsize=2)
def _get_converter(do_ocr: bool):
    return _build_converter(do_ocr)


def warmup_pdf_parser():
    _get_converter(False)


def _convert_with_docling(file_bytes: bytes, do_ocr: bool) -> str:
    try:
        from docling.datamodel.base_models import DocumentStream
    except ImportError as exc:
        raise RuntimeError(
            "Docling datamodel bileşenleri yüklenemedi. Kurulumu kontrol edin."
        ) from exc

    converter = _get_converter(do_ocr)
    stream = DocumentStream(name="document.pdf", stream=BytesIO(file_bytes))
    result = converter.convert(stream)

    if not getattr(result, "document", None):
        return ""

    text = result.document.export_to_markdown(strict_text=True) or ""
    return text.strip()


def extract_text_from_pdf_bytes(file_bytes: bytes) -> str:
    if not file_bytes:
        return ""

    fast_text = _convert_with_docling(file_bytes, do_ocr=False)
    if len(fast_text.split()) >= 20:
        return fast_text

    return _convert_with_docling(file_bytes, do_ocr=True)
