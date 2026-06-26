import pytest
from pathlib import Path
import os, logging, sys   
from io import BytesIO

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src', 'aspose_words_markitdown')))
from aspose_words_converter import AsposeWordsConverter, ResourceResolver
from _plugin import LicenseManager

import verify_utils
import aspose.words as aw   


DEFAULT_ENCODING = "utf-8"


@pytest.fixture(scope="module", autouse=True)
def prepare_test_env():
    os.makedirs(verify_utils.ARTIFACTS_DIR, exist_ok=True)
    LicenseManager().apply_license()


@pytest.mark.parametrize("extension, mimetype, aspose_format", [
    (".doc", "application/msword", aw.LoadFormat.DOC),
    (".docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", aw.LoadFormat.DOCX),
    (".rtf", "application/rtf", aw.LoadFormat.RTF),
    (".html", "text/html", aw.LoadFormat.HTML),
    (".htm", None, aw.LoadFormat.HTML),
    (".mhtml", "multipart/related", aw.LoadFormat.MHTML),
    (".mht", "multipart/related", aw.LoadFormat.MHTML),
    (".mobi", "application/x-mobipocket-ebook", aw.LoadFormat.MOBI),
    (".azw3", "application/vnd.amazon.ebook", aw.LoadFormat.AZW3),
    (".epub", "application/epub+zip", aw.LoadFormat.EPUB),
    (".odt", "application/vnd.oasis.opendocument.text", aw.LoadFormat.ODT),
    (".txt", "text/plain", aw.LoadFormat.TEXT),
    (".md", "text/markdown", aw.LoadFormat.MARKDOWN),
    (".pdf", "application/pdf", aw.LoadFormat.PDF),
    (None, "application/pdf", aw.LoadFormat.PDF),
    ("", "application/pdf", aw.LoadFormat.PDF),
    (".xml", "application/xml", aw.LoadFormat.XML),
    (".unknown_extension", "application/msword", aw.LoadFormat.DOC),  # known mimetype
    (".docx", "unknown/mimetype", aw.LoadFormat.DOCX),  # known extension
    (".unknown_extension", "unknown/mimetype", aw.LoadFormat.UNKNOWN),  # unknown both
])
def test_get_aspose_format(extension: str, mimetype: str, aspose_format: aw.LoadFormat) -> None:
    assert AsposeWordsConverter.get_aspose_format(extension, mimetype) == aspose_format


@pytest.mark.parametrize("filename", [ 
    ("test.azw3"),
    ("test.doc"),
    ("test.docx"),
    ("test.epub"),
    ("html\\test.html"),
    ("md\\test.md"),
    ("test.mht"),
    ("test.mobi"),
    ("test.odt"),
    ("test.rtf"),
    ("test.pdf"),
    ("equations.docx")
])
def test_asposewordsconverter(filename) -> None:
    md_filename = verify_utils.get_in_artifact_dir(os.path.join("converter", filename) + ".md")
    os.makedirs(os.path.dirname(md_filename), exist_ok=True)
    if os.path.exists(md_filename):
        os.remove(md_filename)  

    source_filename = verify_utils.get_in_test_dir(filename)
    converter = AsposeWordsConverter()
    with open(file=source_filename, mode="rb") as source_file:
        file_format = AsposeWordsConverter.get_aspose_format(Path(source_filename).suffix, None)
        md_bytes, title = converter.convert(BytesIO(source_file.read()), file_format)
        with open(file=md_filename, mode="wb") as dest_file:
            dest_file.write(md_bytes.getvalue())   
    
    verify_utils.verify_files(md_filename,
                              verify_utils.get_expected_filename(os.path.join("converter", filename)))


def load_resource_callback(uri: str) -> bytes | str | None:
    # Look for the resource file locally.
    resource_path = verify_utils.get_in_test_dir(os.path.join("html-resource", uri))
    if not os.path.exists(resource_path):
        resource_path = verify_utils.get_in_test_dir(os.path.join("md-resource", uri))
    if not os.path.exists(resource_path):
        logging.warning(f"Resource file not found: {uri}")
        return uri  # return original URI to let Aspose.Words handle it.

    with open(file=resource_path, mode="rb") as f:
        return f.read()


@pytest.mark.parametrize("filename", [ 
    ("html-resource\\test.html"),
    ("md-resource\\test.md")
])
def test_resourceresolver(filename) -> None:
    md_filename = verify_utils.get_in_artifact_dir(os.path.join("converter", filename) + ".md")
    os.makedirs(os.path.dirname(md_filename), exist_ok=True)
    if os.path.exists(md_filename):
        os.remove(md_filename)  

    source_filename = verify_utils.get_in_test_dir(filename)
    converter = AsposeWordsConverter()
    with open(file=source_filename, mode="rb") as source_file:
        file_format = AsposeWordsConverter.get_aspose_format(Path(source_filename).suffix, None)
        with ResourceResolver(load_resource_callback):
            md_bytes, title = converter.convert(BytesIO(source_file.read()), file_format)
            with open(file=md_filename, mode="wb") as dest_file:
                dest_file.write(md_bytes.getvalue())   
    
    verify_utils.verify_files(md_filename,
                              verify_utils.get_expected_filename(filename))


if __name__ == "__main__":
    LicenseManager().apply_license()
    test_resourceresolver("html-resource\\test.html")