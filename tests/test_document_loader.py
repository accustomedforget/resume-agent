import io
import unittest
import zipfile
from unittest.mock import patch

import document_loader


class DocumentLoaderTest(unittest.TestCase):
    def test_invalid_docx_raises_value_error(self) -> None:
        with self.assertRaisesRegex(ValueError, "无法解析 docx 文件"):
            document_loader.load_document(b"not a zip file", "resume.docx")

    def test_docx_uncompressed_size_limit_is_enforced(self) -> None:
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            archive.writestr("word/document.xml", "xx")

        with patch.object(document_loader, "MAX_DOCX_UNCOMPRESSED_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "docx 解压后过大"):
                document_loader.load_document(data.getvalue(), "resume.docx")

    def test_raw_document_size_limit_is_enforced(self) -> None:
        with patch.object(document_loader, "MAX_DOCUMENT_BYTES", 1):
            with self.assertRaisesRegex(ValueError, "文件过大"):
                document_loader.load_document(b"xx", "resume.txt")


if __name__ == "__main__":
    unittest.main()
