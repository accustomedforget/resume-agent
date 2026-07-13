import types
import unittest
from unittest.mock import patch

import app_streamlit


class FakeSessionState(dict):
    def __getattr__(self, name: str):
        try:
            return self[name]
        except KeyError as e:
            raise AttributeError(name) from e

    def __setattr__(self, name: str, value) -> None:
        self[name] = value


class FakeUploadedFile:
    name = "resume.txt"
    size = 12

    def getvalue(self) -> bytes:
        return b"file content"


class StreamlitUploadStateTest(unittest.TestCase):
    def test_upload_append_preserves_live_text_area_edits(self) -> None:
        session_state = FakeSessionState(
            {
                "resume_text": "stale canonical text",
                "resume_text_nonce": 0,
                "resume_text__w0": "live text area edit",
                "resume_processed_sigs": [],
            }
        )
        fake_streamlit = types.SimpleNamespace(session_state=session_state)

        with patch.object(app_streamlit, "st", fake_streamlit):
            with patch.object(app_streamlit, "parse_uploaded_file", return_value="uploaded file text"):
                added = app_streamlit.process_new_uploads(
                    [FakeUploadedFile()],
                    "resume",
                    "resume_text",
                )

        self.assertEqual(["resume.txt"], added)
        self.assertEqual(
            "live text area edit\n\n--- 来自 resume.txt ---\n\nuploaded file text",
            session_state["resume_text"],
        )
        self.assertEqual(session_state["resume_text"], session_state["resume_text__w0"])


if __name__ == "__main__":
    unittest.main()
