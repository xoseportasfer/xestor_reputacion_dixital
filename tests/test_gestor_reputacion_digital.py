def test_manager_node_routes_to_monitor_when_no_messages(crisis_module):
    result = crisis_module.manager_node({"messages": []})
    assert result == {"next": "monitor_de_redes"}


def test_manager_node_routes_to_analista_after_monitor(crisis_module):
    msg = crisis_module.HumanMessage(content="x", name="monitor_de_redes")
    result = crisis_module.manager_node({"messages": [msg]})
    assert result == {"next": "analista_de_sentimiento"}


def test_manager_node_routes_to_gabinete_after_analista(crisis_module):
    msg = crisis_module.HumanMessage(content="x", name="analista_de_sentimiento")
    result = crisis_module.manager_node({"messages": [msg]})
    assert result == {"next": "gabinete_de_crisis"}


def test_manager_node_finishes_after_gabinete(crisis_module):
    msg = crisis_module.HumanMessage(content="x", name="gabinete_de_crisis")
    result = crisis_module.manager_node({"messages": [msg]})
    assert result == {"next": "FINISH"}


def test_manager_node_fallbacks_to_monitor_for_unknown_actor(crisis_module):
    msg = crisis_module.HumanMessage(content="x", name="desconocido")
    result = crisis_module.manager_node({"messages": [msg]})
    assert result == {"next": "monitor_de_redes"}


def test_create_node_wraps_agent_response_as_named_human_message(crisis_module, monkeypatch):
    captured = {}

    class DummyAgent:
        def invoke(self, _state):
            return {"messages": [crisis_module.HumanMessage(content="saida do axente")]}

    def fake_create_react_agent(llm, tools, prompt):
        captured["llm"] = llm
        captured["tools"] = tools
        captured["prompt"] = prompt
        return DummyAgent()

    monkeypatch.setattr(crisis_module, "create_react_agent", fake_create_react_agent)

    node = crisis_module.create_node(
        llm=object(),
        tools=[],
        system_prompt="prompt",
        name="monitor_de_redes",
    )
    output = node({"messages": []})

    assert "messages" in output
    assert len(output["messages"]) == 1
    wrapped = output["messages"][0]
    assert wrapped.content == "saida do axente"
    assert wrapped.name == "monitor_de_redes"
    assert captured["tools"] == []
    assert captured["prompt"] == "prompt"
