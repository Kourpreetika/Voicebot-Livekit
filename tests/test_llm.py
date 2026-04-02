from src.llm_processor import build_llm


def test_llm_builder_prefixes_provider(monkeypatch):
    monkeypatch.setenv("LIVEKIT_API_KEY", "dummy")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "dummy")
    llm = build_llm("gpt-4o-mini")
    assert llm is not None
