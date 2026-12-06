import imd_reader as ir


def test_text_layout():
    html = "<h5>Temperature and Rainfall across major cities (Updated on: 02-11-2026)</h5><div>Pune</div><div>33.3 oC 21.2 oC</div><div>41.1 mm</div><div>Mumbai</div>"
    out = ir.parse_homepage(html)
    assert out["rain_mm"] == 41.1 and out["tmax"] == 33.3 and out["tmin"] == 21.2
    assert str(out["updated_on"]) == "2026-11-02"


def test_superscript_degree_and_table():
    html = "<p>Updated on: 02-11-2026</p><table><tr><td>Pune</td><td>33.3<sup>o</sup>C</td><td>21.2<sup>o</sup>C</td><td>41.1 mm</td></tr></table>"
    assert ir.parse_homepage(html)["rain_mm"] == 41.1


def test_trace_counts_as_zero():
    html = "<p>(Updated on: 2-11-2026)</p><b>Pune</b> 33.3 \u00b0C 21.2 \u00b0C TRACE mm"
    assert ir.parse_homepage(html)["rain_mm"] == 0.0


def test_unknown_layout_returns_none_not_a_guess():
    assert ir.parse_homepage("<p>Updated on: 02-11-2026</p><p>Pune forecast</p>") is None
    assert ir.parse_homepage("<p>Pune 33.3 oC 21.2 oC 41.1 mm</p>") is None
