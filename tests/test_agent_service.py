import json

from backend.app.services import agent


class FakeResponse:
    text = '```json\n{"status": "COMPLETE", "items": []}\n```'


class FakeModels:
    def generate_content(self, **kwargs):
        return FakeResponse()


class FakeClient:
    models = FakeModels()


def test_interpret_order_parses_json_and_strips_markdown(monkeypatch, catalog):
    monkeypatch.setattr(agent, "Client", FakeClient())

    result = agent.interpret_order("two shirts wash", catalog, "YK_LAUNDRY", "BRANCH_1")

    assert result == {"status": "COMPLETE", "items": []}


def test_interpret_order_sends_context_to_llm(monkeypatch, catalog):
    captured = {}

    class CapturingModels:
        def generate_content(self, **kwargs):
            captured.update(kwargs)
            return FakeResponse()

    class CapturingClient:
        models = CapturingModels()

    monkeypatch.setattr(agent, "Client", CapturingClient())
    agent.interpret_order("two shirts wash", catalog, "YK_LAUNDRY", "BRANCH_1")

    assert captured["model"] == "gemini-3.6-flash"
    assert "YK_LAUNDRY" in captured["contents"]
    assert "BRANCH_1" in captured["contents"]
    assert json.dumps(catalog, ensure_ascii=False) in captured["contents"]


def test_test_llm_returns_provider_text(monkeypatch):
    monkeypatch.setattr(agent, "Client", FakeClient())

    assert agent.test_llm() == FakeResponse.text
