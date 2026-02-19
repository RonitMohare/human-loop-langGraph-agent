import streamlit as st
import os
from dotenv import load_dotenv
import google.generativeai as genai
from typing import TypedDict
from langgraph.graph import StateGraph, END

# ----------------------------
# Page Config
# ----------------------------
st.set_page_config(layout="wide")

# ----------------------------
# Initialize Session State
# ----------------------------
if "plan_state" not in st.session_state:
    st.session_state.plan_state = None

if "execution_result" not in st.session_state:
    st.session_state.execution_result = None

# ----------------------------
# Load API
# ----------------------------
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("API Key missing.")
    st.stop()

genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

# ----------------------------
# Agent State
# ----------------------------
class AgentState(TypedDict):
    task: str
    plan: str

# ----------------------------
# Planner Node
# ----------------------------
def planner_node(state: AgentState):
    response = model.generate_content(
        f"""
        You are a planning agent.
        Break the following task into clear numbered steps.

        Task: {state['task']}
        """
    )

    return {
        "task": state["task"],
        "plan": response.text
    }

# ----------------------------
# Build Planner Graph
# ----------------------------
workflow = StateGraph(AgentState)
workflow.add_node("planner", planner_node)
workflow.set_entry_point("planner")
workflow.add_edge("planner", END)
planner_graph = workflow.compile()

# ----------------------------
# UI
# ----------------------------
st.title("LangGraph Human-in-the-Loop Agent")

task_input = st.text_input("Enter your task:")

# ----------------------------
# Generate Plan
# ----------------------------
if st.button("Generate Plan"):
    if task_input.strip() != "":
        state = planner_graph.invoke({"task": task_input})
        st.session_state.plan_state = state
        st.session_state.execution_result = None

# ----------------------------
# Show Plan + Approval
# ----------------------------
if st.session_state.plan_state:

    st.subheader("Generated Plan")
    st.write(st.session_state.plan_state["plan"])

    col1, col2 = st.columns(2)

    # Approve
    with col1:
        if st.button("Approve Plan ✅"):
            response = model.generate_content(
                f"""
                You are an execution agent.
                Execute the following approved plan step-by-step
                and generate detailed final output.

                Plan:
                {st.session_state.plan_state['plan']}
                """
            )

            st.session_state.execution_result = response.text

    # Reject
    with col2:
        if st.button("Reject Plan ❌"):
            st.session_state.plan_state = None
            st.session_state.execution_result = None
            st.warning("Plan Rejected.")

# ----------------------------
# Show Execution Result
# ----------------------------
if st.session_state.execution_result:
    st.subheader("Final Output")
    st.write(st.session_state.execution_result)
