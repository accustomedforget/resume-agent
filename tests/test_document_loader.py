import unittest
from io import BytesIO

from docx import Document

from document_loader import parse_docx


def docx_bytes(document: Document) -> bytes:
    stream = BytesIO()
    document.save(stream)
    return stream.getvalue()


class ParseDocxTest(unittest.TestCase):
    def test_includes_headers_and_footers(self) -> None:
        document = Document()
        section = document.sections[0]
        section.header.paragraphs[0].text = "手机：13900001111"
        section.footer.paragraphs[0].text = "邮箱：candidate@example.com"
        document.add_paragraph("项目经历")
        document.add_paragraph("项目 A")

        text = parse_docx(docx_bytes(document))

        self.assertIn("手机：13900001111", text)
        self.assertIn("项目经历", text)
        self.assertIn("邮箱：candidate@example.com", text)


if __name__ == "__main__":
    unittest.main()
