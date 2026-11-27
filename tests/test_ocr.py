from pathlib import Path
from types import SimpleNamespace

from instatrip import ocr


class _FakeEngine:
    def __init__(self, results):
        self._results = results

    def __call__(self, path):
        txts, scores = self._results[Path(path).name]
        return SimpleNamespace(txts=txts, scores=scores)


def test_ocr_images_filters_low_confidence_and_dedups(monkeypatch, tmp_path):
    engine = _FakeEngine({
        "a.jpg": (("Architecture", "noise"), (0.9, 0.1)),
        "b.jpg": (("Architecture",), (0.95,)),
        "c.jpg": (None, None),
        "d.jpg": (("clés API dans .env", "ラグジュアリー"), (0.8, 0.7)),
    })
    monkeypatch.setattr(ocr, "_engine", lambda: engine)

    paths = []
    for name in ("a.jpg", "b.jpg", "c.jpg", "d.jpg"):
        p = tmp_path / name
        p.write_bytes(b"x")
        paths.append(p)

    out = ocr.ocr_images(paths, min_confidence=0.4)

    assert out == ["Architecture", "clés API dans .env | ラグジュアリー"]
