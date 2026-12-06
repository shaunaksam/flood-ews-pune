import pytest
from sqlalchemy import create_engine, text

import telegram_bot as tb


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("REPORT_HASH_SALT", "test-salt")
    monkeypatch.delenv("SUBSCRIBER_ALERTS_ENABLED", raising=False)
    eng = create_engine(f"sqlite:///{tmp_path / 'bot.db'}")
    tb.init_db(eng)
    sent = []
    bot = tb.Bot(eng, lambda lon, lat: (34, "Ward 34"), lambda m, p: sent.append((m, p)) or {"ok": True}, admin_chat_id=777)
    return eng, bot, sent


def msg(chat, **kw):
    return {"message": {"chat": {"id": chat, "type": "private"}, **kw}}


def cb(chat, data):
    return {"callback_query": {"id": "x", "data": data, "message": {"chat": {"id": chat, "type": "private"}}}}


def count(eng, table):
    with eng.connect() as c:
        return c.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()


def test_rain_report_cooldown_per_ward(env):
    eng, bot, sent = env
    bot.handle_update(msg(1, location={"longitude": 73.85, "latitude": 18.5}))
    bot.handle_update(cb(1, "rain:3"))
    bot.handle_update(cb(1, "rain:3"))
    assert count(eng, "rain_reports") == 1


def test_reporter_is_stored_only_as_a_hash(env):
    eng, bot, _ = env
    bot.handle_update(msg(123456789, location={"longitude": 73.85, "latitude": 18.5}))
    bot.handle_update(cb(123456789, "rain:2"))
    with eng.connect() as c:
        who = c.execute(text("SELECT reporter FROM rain_reports")).scalar()
    assert "123456789" not in who and len(who) >= 16


def test_alert_draft_needs_threshold_and_is_not_repeated(env):
    eng, bot, sent = env
    bot.record_observations([("Shivajinagar", 5.0)], "test")
    assert not sent
    bot.record_observations([("Shivajinagar", 41.1)], "test")
    assert len(sent) == 1 and "DRAFT" in sent[0][1]["text"]
    bot.record_observations([("Shivajinagar", 45.0)], "test")
    assert len(sent) == 1


def test_sending_is_owner_only_and_switched_off_by_default(env, monkeypatch):
    eng, bot, sent = env
    with eng.begin() as c:
        c.execute(text("INSERT INTO tg_subscribers (reporter, chat_id, ward, created_at) VALUES ('r', 1000, 5, :t)"), {"t": tb.now_utc()})
    bot.record_observations([("Shivajinagar", 41.1)], "test")
    sent.clear()
    bot.handle_update(msg(555, text="/sendalert"))
    assert "owner only" in sent[-1][1]["text"]
    bot.handle_update(msg(777, text="/sendalert"))
    assert "switched off" in sent[-1][1]["text"]
    assert all(p.get("chat_id") != 1000 for _, p in sent)
    monkeypatch.setenv("SUBSCRIBER_ALERTS_ENABLED", "1")
    bot.handle_update(msg(777, text="/sendalert"))
    assert any(p.get("chat_id") == 1000 for _, p in sent)
