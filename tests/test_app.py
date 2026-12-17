"""The desktop launcher, without opening a window."""
import importlib
import json
import urllib.request

import numpy as np
import pytest

import nuscope as ns

pytest.importorskip("fastapi")


@pytest.fixture
def app(tmp_path, monkeypatch):
    import nuscope.app as mod
    monkeypatch.setenv("NUSCOPE_HOME", str(tmp_path / "home"))
    yield importlib.reload(mod)
    monkeypatch.undo()
    importlib.reload(mod)


def test_recent_folders_newest_first_and_only_existing(app, tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    for f in (a, b, a):
        app.remember(f)
    assert app.recent() == [str(a.resolve()), str(b.resolve())]
    b.rmdir()
    assert app.recent() == [str(a.resolve())]


def test_studio_serves_a_folder_then_stops(app, tmp_path):
    data = tmp_path / "data"
    ns.save(ns.Dataset.from_array(np.eye(8, dtype=np.float32), pixel_size_nm=1.0, name="eye"), data / "eye.nxs")
    s = app.Studio()
    url = s.open(data / "eye.nxs")                 # a file opens the folder it is in
    lib = json.loads(urllib.request.urlopen(url + "api/library", timeout=10).read())
    assert [e["name"] for e in lib["entries"]] == ["eye.nxs"]
    assert app.recent() == [str(data.resolve())]
    s.close()
    with pytest.raises(OSError):
        urllib.request.urlopen(url + "api/library", timeout=2)


def test_studio_refuses_a_missing_folder(app, tmp_path):
    with pytest.raises(FileNotFoundError):
        app.Studio().open(tmp_path / "nope")


def test_start_page_escapes_paths(app, tmp_path):
    page = app.start_page([str(tmp_path / 'x"><script>')], error="<b>bad</b>")
    assert "<script>" not in page and "&lt;b&gt;bad" in page and "Open data folder" in page


def test_self_test_passes_and_leaves_your_key_and_recent_folders_alone(app, tmp_path, monkeypatch):
    pytest.importorskip("globus_sdk"), pytest.importorskip("nuance_datacite")
    monkeypatch.setenv("EMDATABRIDGE_HOME", str(tmp_path / "mine"))
    assert app.self_test(str(tmp_path / "report.json")) == 0
    report = json.loads((tmp_path / "report.json").read_text())
    assert report["ok"] and report["missing"] == {} and set(report["saved"].values()) == {"signed"}
    assert not (tmp_path / "mine").exists() and app.recent() == []
