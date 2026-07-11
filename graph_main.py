from strands.multiagent import GraphBuilder

from agent.planner_agent import PlannerAgent
from agent.research_agent import ResearchAgent
from agent.critic_agent import CriticAgent
from agent.writer_agent import WriterAgent


planner = PlannerAgent().get_agent()
researcher = ResearchAgent().get_agent()
critic = CriticAgent().get_agent()
writer = WriterAgent().get_agent()
branch_log = []


def get_critic_status(state):
    critic_result = state.results.get("critic")

    if not critic_result:
        return "missing"

    critic_text = str(critic_result.result).lower()

    # Check "insufficient" first because it contains
    # the word "sufficient".
    if "status: insufficient" in critic_text:
        return "insufficient"

    if "status: sufficient" in critic_text:
        return "sufficient"

    return "unknown"

def critic_approved(state):
    status = get_critic_status(state)

    if status == "sufficient":
        branch_log.append(
            "Critic approved the research. "
            "Branch taken: Critic -> Writer."
        )
        return True

    return False


def critic_rejected(state):
    status = get_critic_status(state)

    if status == "insufficient":
        branch_log.append(
            "Critic found gaps in the research. "
            "Branch taken: Critic -> Researcher."
        )
        return True

    if status == "unknown":
        branch_log.append(
            "Critic did not return the expected status format."
        )

    if status == "missing":
        branch_log.append(
            "Critic result was missing from the graph state."
        )

    return False

builder = GraphBuilder()

builder.add_node(planner, "planner")
builder.add_node(researcher, "researcher")
builder.add_node(critic, "critic")
builder.add_node(writer, "writer")

builder.add_edge("planner", "researcher")
builder.add_edge("researcher", "critic")

builder.add_edge(
    "critic",
    "writer",
    condition=critic_approved
)

builder.add_edge(
    "critic",
    "researcher",
    condition=critic_rejected
)

builder.set_entry_point("planner")

builder.set_max_node_executions(8)

graph = builder.build()


topic = input("Enter research topic: ").strip()
language = input("Enter research language: ").strip()

if not topic:
    raise ValueError("Research topic cannot be empty.")

if not language:
    language = "English"

result = graph(
    f"""
Research topic: {topic}
Output language: {language}

Produce a structured research brief using the configured research-team
workflow.

The Planner must create exactly seven research questions.

The Researcher must answer all seven questions clearly and factually.
If this is another research pass, improve the research according to the
Critic's feedback instead of repeating the same material.

The Critic must review the research and return one of these exact values:

STATUS: sufficient

or

STATUS: insufficient

The Writer must create one final, well-structured research brief in
the requested language after the Critic approves the research.
"""
)

print("GRAPH STATUS")

print(result.status)

print("EXECUTION ORDER")


execution_order = [
    node.node_id
    for node in result.execution_order
]

print(" -> ".join(execution_order))

planner_node = result.results.get("planner")
researcher_node = result.results.get("researcher")
critic_node = result.results.get("critic")
writer_node = result.results.get("writer")

if planner_node:
    planner_text = planner_node.result.message["content"][0]["text"]

    print("PLANNER QUESTIONS")
    print(planner_text)

if researcher_node:
    researcher_text = researcher_node.result.message["content"][0]["text"]


    print("RESEARCHER NOTES")
    print(researcher_text)

if critic_node:
    critic_text = critic_node.result.message["content"][0]["text"]

    print("CRITIC REVIEW")
    
    print(critic_text)

print("FINAL RESEARCH BRIEF")


if writer_node:
    final_text = writer_node.result.message["content"][0]["text"]
    print(final_text)

else:
    print("Writer Agent did not execute.")

    print(
        "\nPossible reasons:\n"
        "1. The Critic did not return the expected status.\n"
        "2. The maximum node execution limit was reached.\n"
        "3. One of the graph nodes failed."
    )


print("EXECUTION LOG")


for index, node in enumerate(result.execution_order, start=1):
    print(
        f"{index}. {node.node_id.capitalize()} Agent executed."
    )

print("\nBranch decisions:")

if branch_log:
    for log_entry in branch_log:
        print(f"- {log_entry}")
else:
    print("- No branch decision was recorded.")

print("TOKEN USAGE")

print(result.accumulated_usage)