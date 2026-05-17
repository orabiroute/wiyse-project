from agents import *
from models import State
from langgraph.graph import StateGraph, START, END
from langsmith import traceable

class workflow:
    def __init__(self):
        self.rewrite_query = rewrite_qury
        self.response_agent = response_agent
        self.retriever_agent = retriever_agent

    def build_graph(self):
        graph = StateGraph(State)

        # Build Nodes
        graph.add_node("rewrite_query", self.rewrite_query)
        graph.add_node("response_agent", self.response_agent)
        graph.add_node("retriver_agent", self.retriever_agent)

        # Connection between nodes
        graph.add_edge(START, "rewrite_query")
        graph.add_edge("rewrite_query", "retriver_agent")
        graph.add_edge("retriver_agent", "response_agent")
        graph.add_edge("response_agent", END)

        return graph.compile()
    @traceable(project_name="private school")
    def run(self, inital_state: State):
        graph = self.build_graph()
        result = graph.invoke(inital_state)
        return result