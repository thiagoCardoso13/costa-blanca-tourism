from streamlit.testing.v1 import AppTest


def test_app_starts():
    app = AppTest.from_file("../app.py").run(timeout=30)

    assert not app.exception
    assert app.title[0].value == "Costa Blanca Tourism"
