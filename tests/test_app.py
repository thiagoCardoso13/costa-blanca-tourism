from streamlit.testing.v1 import AppTest


def run():
    return AppTest.from_file("../app.py").run(timeout=60)


def test_app_shows_the_figures_without_errors():
    app = run()

    assert not app.exception
    assert app.title[0].value == "Costa Blanca Tourism"
    assert len(app.metric) == 7
    assert not any("nan" in metric.value + metric.delta for metric in app.metric)


def test_every_comparison_year_and_measure_works():
    app = run()
    years = app.selectbox[0].options
    assert "2020" not in years

    for year in years:
        app.selectbox[0].set_value(int(year)).run(timeout=60)
        assert not app.exception
        assert not any("nan" in metric.value + metric.delta for metric in app.metric)
    for measure in app.selectbox[1].options:
        app.selectbox[1].set_value(measure).run(timeout=60)
        assert not app.exception
