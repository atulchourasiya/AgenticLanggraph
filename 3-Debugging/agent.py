from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode , tools_condition
from langchain_core.tools import tool
from langchain_core.messages import BaseMessage
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_ENDPOINT"] = os.getenv("LANGSMITH_ENDPOINT")
os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGSMITH_API_KEY")
os.environ["LANGSMITH_PROJECT"] = "LANGSMITH-AGENT-DEBUGGING_PROJECT"

model=init_chat_model("groq:openai/gpt-oss-20b")

class State(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]

def make_tool_graph():
    ## Graph With tool call
    
    @tool
    def add(a:float,b:float):
        """
        Add two numbers
        """
        return a + b
    tools=[add]
    tools_node=ToolNode(tools)

    model_with_tools=model.bind_tools(tools)
    
    def call_model(state: State):
        return {"messages":[model_with_tools.invoke(state["messages"])]}
    
    workflow=StateGraph(State)
    workflow.add_node("call_model",call_model)
    workflow.add_node("tools",tools_node)
    workflow.add_edge(START,"call_model")
    workflow.add_conditional_edges("call_model",tools_condition)
    workflow.add_edge("tools","call_model")

    return workflow.compile()


tool_agent = make_tool_graph()

response = tool_agent.invoke({"messages": [("user","Hello , what is the sum of  10 and 20 ?")]})