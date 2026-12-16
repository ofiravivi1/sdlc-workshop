"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

import json
from pathlib import Path
from types import SimpleNamespace

import pyarrow as pa
import pytest
from streamlit.runtime.context import ContextProxy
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
    assert not app.table and not app.dataframe and not app.json
    assert not any("%" in e.value or "🏆" in e.value for e in app.markdown)

    charts = [e for e in app.main if "vega_lite_chart" in e.type]
    assert len(charts) == 1
    spec = json.loads(charts[0].proto.spec)
    assert [layer["mark"]["type"] for layer in spec["layer"]] == ["bar", "text", "text"]
    assert spec["layer"][0]["encoding"]["x"]["axis"]["labelAngle"] == 0
    assert [layer["encoding"]["x"]["sort"] for layer in spec["layer"]] == [["Sushi", "Pizza"]] * 3
    assert spec["layer"][1]["encoding"]["text"]["field"] == "Label"
    assert spec["layer"][2]["encoding"]["text"]["field"] == "Trophy"
    label, trophy = spec["layer"][1]["mark"], spec["layer"][2]["mark"]
    assert label["baseline"] == trophy["baseline"] == "bottom"
    assert trophy["dy"] < label["dy"] < 0


def test_title_and_question_are_centered():
    store.save({"question": "Lunch?", "options": ["A", "B"], "votes": {"A": 0, "B": 0}})
    app = run_app()

    assert app.subheader[0].value == "Lunch?"
    style = "h1, h3 { text-align: center !important; }"
    assert any(style in element.value for element in app.markdown)


def chart_of(app):
    (chart,) = [e for e in app.main if "vega_lite_chart" in e.type]
    return chart.proto


@pytest.mark.parametrize(
    "votes, rows",
    [
        ({"A": 1, "B": 3}, [["B", 3, "75%", "🏆"], ["A", 1, "25%", ""]]),
        (
            {"A": 2, "B": 1, "C": 2},
            [["A", 2, "40%", "🏆"], ["C", 2, "40%", "🏆"], ["B", 1, "20%", ""]],
        ),
        ({"A": 0, "B": 0}, [["A", 0, "0%", ""], ["B", 0, "0%", ""]]),
    ],
    ids=["single-leader", "tie", "zero-votes"],
)
def test_chart_receives_labels_and_trophies(votes, rows):
    store.save({"question": "Q?", "options": list(votes), "votes": votes})

    proto = chart_of(run_app())

    raw = proto.datasets[0].data.data if proto.datasets else proto.data.data
    data = pa.ipc.open_stream(raw).read_pandas()
    assert data[["Option", "Votes", "Label", "Trophy"]].values.tolist() == rows


@pytest.mark.parametrize(
    "theme, color", [("light", "#0054a3"), ("dark", "#83c9ff"), (None, "#1c83e1")]
)
def test_percentage_labels_are_readable_in_both_themes(monkeypatch, theme, color):
    monkeypatch.setattr(ContextProxy, "theme", property(lambda _: SimpleNamespace(type=theme)))
    store.save({"question": "Q?", "options": ["A", "B"], "votes": {"A": 1, "B": 3}})

    spec = json.loads(chart_of(run_app()).spec)

    assert spec["layer"][1]["mark"]["color"] == color


def test_long_option_names_are_cut_to_the_width_of_their_bar():
    store.save({"question": "Q?", "options": ["A", "B"], "votes": {"A": 1, "B": 3}})

    spec = json.loads(chart_of(run_app()).spec)

    axis = spec["layer"][0]["encoding"]["x"]["axis"]
    assert axis["labelLimit"] == {"expr": "bandwidth('x')"}


def test_hovering_a_bar_shows_the_option_and_its_votes():
    store.save({"question": "Q?", "options": ["A", "B"], "votes": {"A": 1, "B": 3}})

    spec = json.loads(chart_of(run_app()).spec)

    tooltip = spec["layer"][0]["encoding"].get("tooltip", [])
    assert [item["field"] for item in tooltip] == ["Option", "Votes"]


def test_invalid_poll_shows_an_error():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza")
    app.button[0].click().run()

    assert "two options" in app.error[0].value
    assert store.load() is None
