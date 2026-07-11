from strands.multiagent import GraphBuilder

from agent.planner_agent import PlannerAgent
from agent.research_agent import ResearchAgent
from agent.critic_agent import CriticAgent
from agent.writer_agent import WriterAgent


branch_log = []


def extract_text(node_result):
    if not node_result:
        return ""

    try:
        return node_result.result.message["content"][0]["text"]
    except (AttributeError, KeyError, IndexError, TypeError):
        return str(node_result.result)


def get_critic_status(state):
    critic_result = state.results.get("critic")

    if not critic_result:
        return "missing"

    critic_text = extract_text(critic_result).lower()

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

    return False


def build_graph():
    planner = PlannerAgent().get_agent()
    researcher = ResearchAgent().get_agent()
    critic = CriticAgent().get_agent()
    writer = WriterAgent().get_agent()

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

    return builder.build()


def run_research(topic, language="English"):
    branch_log.clear()

    graph = build_graph()

    result = graph(
        f"""
Research topic: {topic}
Output language: {language}

Use the configured research-team workflow.

The Planner must create exactly seven research questions.

The Researcher must answer all questions clearly and factually.

The Critic must return:

STATUS: sufficient

or

STATUS: insufficient

If the research is insufficient, improve it using the Critic's feedback.

The Writer must produce one final structured research brief.
"""
    )

    planner_text = extract_text(result.results.get("planner"))
    researcher_text = extract_text(result.results.get("researcher"))
    critic_text = extract_text(result.results.get("critic"))
    writer_text = extract_text(result.results.get("writer"))

    execution_order = [
        node.node_id for node in result.execution_order
    ]

    return {
        "topic": topic,
        "language": language,
        "result": result,
        "planner_text": planner_text,
        "researcher_text": researcher_text,
        "critic_text": critic_text,
        "writer_text": writer_text,
        "execution_order": execution_order,
        "branch_log": branch_log.copy(),
        "token_usage": result.accumulated_usage
    }


def display_research_output(research_data):
    print("\n--- GRAPH STATUS ---")
    print(research_data["result"].status)

    print("\n--- EXECUTION ORDER ---")
    print(" -> ".join(research_data["execution_order"]))

    print("\n--- PLANNER QUESTIONS ---")
    print(research_data["planner_text"])

    print("\n--- RESEARCHER NOTES ---")
    print(research_data["researcher_text"])

    print("\n--- CRITIC REVIEW ---")
    print(research_data["critic_text"])

    print("\n--- FINAL RESEARCH BRIEF ---")
    print(research_data["writer_text"])

    print("\n--- BRANCH LOG ---")
    for log in research_data["branch_log"]:
        print("-", log)

    print("\n--- TOKEN USAGE ---")
    print(research_data["token_usage"])


if __name__ == "__main__":
    topic = input("Enter research topic: ").strip()
    language = input("Enter research language: ").strip()

    if not topic:
        raise ValueError("Research topic cannot be empty.")

    if not language:
        language = "English"

    research_data = run_research(topic, language)
    display_research_output(research_data)