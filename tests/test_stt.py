from src.stt_engine import build_stt


def test_stt_builder_returns_instance(monkeypatch):
    monkeypatch.setenv("LIVEKIT_API_KEY", "dummy")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "dummy")
    stt = build_stt()
    assert stt is not None
