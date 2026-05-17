from typing import Optional, Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class State(TypedDict):
    chat_history: Annotated[list, add_messages]
    query: str
    context: Optional[list[str]]
    response: str
    rewritten_query: str