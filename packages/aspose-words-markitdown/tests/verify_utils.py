import os
import pytest
import logging

from pathlib import Path
from difflib import Differ


DIFF_TOOL = os.getenv("DIFF_TOOL_PATH", "X:\\Tools\\WinMerge\\WinMergeU.exe")
TESTS_DIR = os.path.join(Path(__file__).parent, "test_files")
EXPECTED_DIR = os.path.join(Path(__file__).parent, "expected_files")
ARTIFACTS_DIR = os.path.join(Path(__file__).parent, "artifacts")


def get_in_test_dir(filename: str) -> str:
    return os.path.join(TESTS_DIR, filename)


def get_expected_filename(filename: str) -> str:
    return os.path.join(EXPECTED_DIR, filename + ".md")


def get_in_artifact_dir(filename: str) -> str:
    return os.path.join(ARTIFACTS_DIR, filename)


def verify_files(md_filename: str, expected_filename: str) -> None:
    with open(md_filename, "r", encoding="utf-8") as f:
        md_text = f.read()    
    with open(expected_filename, "r", encoding="utf-8") as f:
        expected_text = f.read()    
    
    if (md_text != expected_text):
        d = Differ()
        diff = d.compare(md_text.split(), expected_text.split())
        logging.warning("\n".join(diff))

        os.system(f"{DIFF_TOOL} {md_filename} {expected_filename}")
        pytest.fail("Files are not equal.")
