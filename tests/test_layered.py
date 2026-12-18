"""Every diagram is laid out in layers (dot), never force-directed (sfdp),
however large it is or however long dot takes."""
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from owl2uml import aspect, dot as dotmod                       # noqa: E402
from owl2uml.dot import dot_available, render_dot_svg, to_dot  # noqa: E402
from owl2uml.parse import parse_ontology                      # noqa: E402
from owl2uml.postprocess import postprocess                   # noqa: E402

pytestmark = pytest.mark.skipif(not dot_available(), reason="needs graphviz")


def big_model(tmp_path, n=600, hub=200):
    """n classes; the first ``hub`` are all direct subclasses of one class."""
    lines = ["@prefix : <http://ex.org/big#> .",
             "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
             "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
             "<http://ex.org/big> a owl:Ontology .",
             ":Entity a owl:Class ."]
    for i in range(n):
        parent = ":Entity" if i < hub else f":C{(i * 7) % i}"
        lines.append(f":C{i} a owl:Class ; rdfs:subClassOf {parent} .")
    p = tmp_path / "big.ttl"
    p.write_text("\n".join(lines))
    m = parse_ontology(str(p))
    postprocess(m)
    return m


def test_large_ontology_stays_layered(tmp_path):
    m = big_model(tmp_path)
    assert len(m.classes) > 500        # the old sfdp threshold
    src = to_dot(m)
    assert "overlap=" not in src
    assert "mclimit" in src            # cheaper crossing minimization
    render_dot_svg(m, aspect=1.4)
    used = [m.drawing["program"], *m.drawing["args"]]
    assert not any("sfdp" in a for a in used)


def test_timeout_falls_back_to_rough_layering(tmp_path, monkeypatch):
    m = big_model(tmp_path, n=120, hub=60)
    real = dotmod._run_engine
    calls = []

    def run(dot, engine, src, env, timeout, extra=None):
        calls.append((engine, extra))
        if not extra:
            raise subprocess.TimeoutExpired(dot, timeout)
        return real(dot, engine, src, env, timeout, extra)

    monkeypatch.setattr(dotmod, "_run_engine", run)
    monkeypatch.setattr(dotmod.twopass, "positioned", lambda *a, **k: None)  # skip two-pass
    svg = render_dot_svg(m)
    assert "<svg" in svg
    assert [c[0] for c in calls] == ["dot", "dot"]
    assert calls[1][1] == dotmod._ROUGH_ATTRS
    assert "-Kdot" in m.drawing["args"]


def test_fit_budget_keeps_best_so_far(tmp_path):
    m = big_model(tmp_path, n=150, hub=120)
    d, env = dotmod._gv()
    text = lambda o: to_dot(m, layout=o)  # noqa: E731
    opts, report = aspect.fit(m, text, d, env, 1.4, budget=1e-9)
    assert report["steps"] == []          # only the first attempt ran
    assert report["start"] == report["ratio"]
