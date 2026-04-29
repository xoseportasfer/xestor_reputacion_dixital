import importlib
import sys
import types

import pytest


def _install_fake_dependencies():
    dotenv_module = types.ModuleType("dotenv")
    dotenv_module.load_dotenv = lambda *args, **kwargs: None
    dotenv_module.find_dotenv = lambda *args, **kwargs: ".env"
    sys.modules["dotenv"] = dotenv_module

    langchain_ollama_module = types.ModuleType("langchain_ollama")

    class ChatOllama:
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs

    langchain_ollama_module.ChatOllama = ChatOllama
    sys.modules["langchain_ollama"] = langchain_ollama_module

    messages_module = types.ModuleType("langchain_core.messages")

    class BaseMessage:
        def __init__(self, content="", name=None):
            self.content = content
            self.name = name

    class HumanMessage(BaseMessage):
        pass

    messages_module.BaseMessage = BaseMessage
    messages_module.HumanMessage = HumanMessage
    sys.modules["langchain_core.messages"] = messages_module

    prompts_module = types.ModuleType("langchain_core.prompts")
    prompts_module.ChatPromptTemplate = object
    prompts_module.MessagesPlaceholder = object
    sys.modules["langchain_core.prompts"] = prompts_module

    graph_module = types.ModuleType("langgraph.graph")
    graph_module.END = "__END__"

    class FakeCompiledApp:
        def stream(self, *_args, **_kwargs):
            return []

    class StateGraph:
        def __init__(self, *_args, **_kwargs):
            self.nodes = {}
            self.edges = []
            self.conditional_edges = []
            self.entry = None

        def add_node(self, name, node):
            self.nodes[name] = node

        def add_edge(self, src, dst):
            self.edges.append((src, dst))

        def add_conditional_edges(self, src, condition, mapping):
            self.conditional_edges.append((src, condition, mapping))

        def set_entry_point(self, entry):
            self.entry = entry

        def compile(self):
            return FakeCompiledApp()

    graph_module.StateGraph = StateGraph
    sys.modules["langgraph.graph"] = graph_module

    prebuilt_module = types.ModuleType("langgraph.prebuilt")

    class FakeAgent:
        def invoke(self, _state):
            return {"messages": [HumanMessage(content="fake agent response")]}

    prebuilt_module.create_react_agent = lambda *_args, **_kwargs: FakeAgent()
    sys.modules["langgraph.prebuilt"] = prebuilt_module

    tavily_module = types.ModuleType("langchain_community.tools.tavily_search")

    class TavilySearchResults:
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs

    tavily_module.TavilySearchResults = TavilySearchResults
    sys.modules["langchain_community.tools.tavily_search"] = tavily_module


@pytest.fixture
def crisis_module():
    _install_fake_dependencies()
    sys.modules.pop("gestor_reputacion_digital", None)
    return importlib.import_module("gestor_reputacion_digital")
