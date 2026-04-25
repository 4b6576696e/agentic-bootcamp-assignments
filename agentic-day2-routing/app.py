from dotenv import load_dotenv
load_dotenv()
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.messages import HumanMessage
from typing import TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from enum import Enum

# --------------------------------------------------------------
# 1. Define the state
# --------------------------------------------------------------

class UserTier(str, Enum):
    VIP = "VIP"
    NORMAL = "STANDARD"

class SupportState(MessagesState):
    user_tier: UserTier
    should_escalate: bool
    issue_type: str
    
# --------------------------------------------------------------
# 2. Define the nodes
# --------------------------------------------------------------

def premium_agent(state: SupportState):
    """Premium path: fast lane, no escalation"""
    return {"should_escalate": False}

def normal_agent(state: SupportState):
    """Normal path: may escalate"""
    return {"should_escalate": True}

def get_user_tier(state: SupportState):
    """Extract user tier from state"""
    if  "premium" in state.get("messages")[0].content.lower() or "vip" in state.get("messages")[0].content.lower():
        return {"user_tier": UserTier.VIP}
    else:
        return {"user_tier": UserTier.NORMAL}

# --------------------------------------------------------------
# 3. Define the router
# --------------------------------------------------------------

def router(state: SupportState):
    return "premium" if state["user_tier"] == UserTier.VIP else "normal"

# --------------------------------------------------------------
# 4. Build the graph
# --------------------------------------------------------------

def build_graph():
    workflow = StateGraph(SupportState)
    workflow.add_node("get_user_tier", get_user_tier)
    workflow.add_node("premium_agent", premium_agent)
    workflow.add_node("normal_agent", normal_agent)
    workflow.add_edge(START, "get_user_tier")
    workflow.add_conditional_edges(
        "get_user_tier",
        router,
        {
            "premium": "premium_agent",
            "normal": "normal_agent"
        }
    )
    workflow.add_edge("premium_agent", END)
    workflow.add_edge("normal_agent", END)

    return workflow.compile()

# --------------------------------------------------------------
# 5. Test the graph
# --------------------------------------------------------------

def main() -> None:
	graph = build_graph()

	vip_result = graph.invoke({
		"messages": [HumanMessage(content="I'm a VIP customer, please check my order")],
		"should_escalate": False,
		"issue_type": "",
		"user_tier": "",
	})
	print("VIP result:", vip_result.get("user_tier").value, vip_result.get("should_escalate"))

	standard_result = graph.invoke({
		"messages": [HumanMessage(content="Check my order status")],
		"should_escalate": False,
		"issue_type": "",
		"user_tier": "",
	})
	print("Standard result:", standard_result.get("user_tier").value, standard_result.get("should_escalate"))


if __name__ == "__main__":
	main()