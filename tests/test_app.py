from pathlib import Path

from streamlit.testing.v1 import AppTest

# Absolute path: newer Streamlit resolves relative paths against this test file, older ones against the cwd.
APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_streamlit_app_runs_and_answers():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception
    app.chat_input[0].set_value("hello").run()
    assert not app.exception
    texts = [element.value for element in app.text]
    assert any("budgeting coach" in t for t in texts)
