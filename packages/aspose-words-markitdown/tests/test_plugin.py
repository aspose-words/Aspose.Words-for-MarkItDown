import pytest
import os, logging, sys

from markitdown import MarkItDown

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src', 'aspose_words_markitdown')))
from aspose_words_converter import ResourceResolver
from _plugin import LicenseManager

import verify_utils


DEFAULT_ENCODING = "utf-8"


@pytest.fixture(scope="module", autouse=True)
def prepare_test_env():
    os.makedirs(verify_utils.ARTIFACTS_DIR, exist_ok=True)
    LicenseManager().apply_license()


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
def test_plugin_convert(filename) -> None:
    md_filename = verify_utils.get_in_artifact_dir(filename + ".md")
    os.makedirs(os.path.dirname(md_filename), exist_ok=True)
    if os.path.exists(md_filename):
        os.remove(md_filename)  

    md = MarkItDown(enable_plugins=True)
    source_filename = verify_utils.get_in_test_dir(filename)
    result = md.convert(source_filename)
    with open(file=md_filename, mode="w", encoding=DEFAULT_ENCODING) as f:
        f.write(result.text_content)   
    
    verify_utils.verify_files(md_filename,
                              verify_utils.get_expected_filename(filename))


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
def test_plugin_resolve_resource(filename) -> None:
    md_filename = verify_utils.get_in_artifact_dir(filename + ".md")
    os.makedirs(os.path.dirname(md_filename), exist_ok=True)
    if os.path.exists(md_filename):
        os.remove(md_filename)  

    source_filename = verify_utils.get_in_test_dir(filename)
    md = MarkItDown(enable_plugins=True)
    with ResourceResolver(load_resource_callback):
        result = md.convert(source_filename)
    with open(file=md_filename, mode="w", encoding=DEFAULT_ENCODING) as f:
        f.write(result.text_content)   

    verify_utils.verify_files(md_filename,
                              verify_utils.get_expected_filename(filename))


if __name__ == "__main__":
    LicenseManager().apply_license()
    test_plugin_resolve_resource("html-resource\\test.html")