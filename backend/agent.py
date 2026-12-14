import json
from typing import Annotated
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from typing import TypedDict
from tools import tools

load_dotenv()

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = SystemMessage(content=(
    "Format answers in clean Markdown. Do not use LaTeX; write math in plain text "
    "using × and ÷. Keep answers concise. Call only the tools needed for the latest question."
))

def call_llm(state: AgentState):
    response = llm_with_tools.invoke([SYSTEM_PROMPT] + state["messages"])
    return {"messages": [response]}

tool_node = ToolNode(tools)

def should_continue(state: AgentState):
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END

graph = StateGraph(AgentState)
graph.add_node("llm", call_llm)
graph.add_node("tools", tool_node)
graph.set_entry_point("llm")
graph.add_conditional_edges("llm", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "llm")

checkpointer = MemorySaver()
app = graph.compile(checkpointer=checkpointer)

def run_agent(message: str, thread_id: str) -> dict:
    config = {"configurable": {"thread_id": thread_id}}
    result = app.invoke({"messages": [HumanMessage(content=message)]}, config=config)
    messages = result["messages"]

    final_response = ""
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and not (hasattr(msg, "tool_calls") and msg.tool_calls):
            final_response = msg.content
            break

    # The thread keeps the whole history, so only report this turn's tool calls
    turn_start = max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))

    tool_calls_log = []
    for i, msg in enumerate(messages[turn_start:], start=turn_start):
        if isinstance(msg, AIMessage) and hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_output = ""
                for j in range(i + 1, len(messages)):
                    if isinstance(messages[j], ToolMessage) and messages[j].tool_call_id == tc["id"]:
                        tool_output = messages[j].content
                        break
                tool_calls_log.append({
                    "tool": tc["name"],
                    "input": json.dumps(tc["args"]),
                    "output": str(tool_output)[:8000]
                })

    return {"response": final_response, "tool_calls": tool_calls_log}