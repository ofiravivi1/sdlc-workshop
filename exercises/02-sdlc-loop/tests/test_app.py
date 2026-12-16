"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from poll import store

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def poll_file(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DEFAULT_PATH", tmp_path / "poll.json")


def run_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_create_a_poll_then_vote():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    assert app.subheader[0].value == "Lunch?"

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    assert store.load()["votes"] == {"Pizza": 0, "Sushi": 1}
    assert "1 votes so far" in app.caption[0].value
    assert not app.text

    charts = [e for e in app.main if "vega_lite_chart" in e.type]
    assert len(charts) == 1
    spec = json.loads(charts[0].proto.spec)
    assert [layer["mark"]["type"] for layer in spec["layer"]] == ["bar", "text", "text"]
    assert spec["layer"][0]["encoding"]["x"]["axis"]["labelAngle"] == 0
    assert [layer["encoding"]["x"]["sort"] for layer in spec["layer"]] == [["Sushi", "Pizza"]] * 3
    assert spec["layer"][1]["encoding"]["text"]["field"] == "Label"
    assert spec["layer"][2]["encoding"]["text"]["field"] == "Trophy"


def test_title_and_question_are_centered():
    app = run_app()

    assert any("h1, h3 { text-align: center" in element.value for element in app.markdown)


def test_invalid_poll_shows_an_error():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza")
    app.button[0].click().run()

    assert "two options" in app.error[0].value
    assert store.load() is None
