from streamlit.testing.v1 import AppTest


def test_streamlit_app_runs_and_answers():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    assert not app.exception
    app.chat_input[0].set_value("hello").run()
    assert not app.exception
    texts = [element.value for element in app.text]
    assert any("budgeting coach" in t for t in texts)
