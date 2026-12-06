import numpy as np
from bs4 import BeautifulSoup

import maharain_parse as mp


def table(month="August", year=2025):
    head = "".join(f"<th>{d}</th>" for d in range(1, 32))
    rows = [("1", "Pune", "Pune city", "City", "135.1", ["2.5", "0.3"] + ["0"] * 29),
            ("2", "", "", "Keshav nagar", "135.1", ["-", "1"] + ["0"] * 29)]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{e}</td>{''.join(f'<td>{v}</td>' for v in vals)}</tr>" for a, b, c, d, e, vals in rows)
    return (f"<table><tr><th colspan='36'>Circlewise Daily Rainfall (in m.m.) of District for the month of {month}-{year}</th></tr>"
            f"<tr><th>Sr</th><th>District</th><th>Taluka</th><th>Circle</th><th>Taluka Normal RainFall</th>{head}</tr>{body}</table>")


def test_parses_daily_values_and_fills_blank_cells():
    df = mp.parse_table(BeautifulSoup(table(), "html.parser").find("table"))
    assert set(df["circle"]) == {"City", "Keshav nagar"}
    keshav = df[df["circle"] == "Keshav nagar"].set_index("date")
    assert (keshav["taluka"] == "Pune city").all() and keshav["district"].iloc[0] == "Pune"
    assert np.isnan(keshav.loc["2025-08-01", "rain_mm"]) and keshav.loc["2025-08-02", "rain_mm"] == 1.0


def test_short_month_skips_impossible_days():
    df = mp.parse_table(BeautifulSoup(table("September", 2025), "html.parser").find("table"))
    assert df["date"].max().day == 30


def test_non_daily_table_is_ignored():
    assert mp.parse_table(BeautifulSoup("<table><tr><th>Season report</th></tr></table>", "html.parser").find("table")) is None
