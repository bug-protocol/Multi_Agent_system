from agent.planner_agent import PlannerAgent
from agent.research_agent import ResearchAgent
from agent.critic_agent import CriticAgent
from agent.writer_agent import WriterAgent

execution_log = []
topic = input("Enter research topic: ")

planner = PlannerAgent()
researcher = ResearchAgent()
critic = CriticAgent()
writer = WriterAgent()

questions = planner.plan(topic)
print(questions)
execution_log.append("Planner ran: created research questions.")

def is_research_sufficient(critic_feedback):
    feedback_text = str(critic_feedback).lower()
    return "status: sufficient" in feedback_text

max_iterations = 2
iteration = 0

while iteration < max_iterations:
    iteration += 1

    print(f"\n--- RESEARCH PASS {iteration} ---")
    research_notes = researcher.research(questions)
    execution_log.append(f"Researcher ran: completed research pass {iteration}.")

    print("\n--- CRITIC REVIEW ---")
    critic_feedback = critic.review(questions, research_notes)
    execution_log.append("Critic ran: reviewed research notes.")
    print(critic_feedback)

    if is_research_sufficient(critic_feedback):
        execution_log.append("Branch: Critic approved research -> moved to Writer.")
        break
    else:
        execution_log.append("Branch: Critic found gaps -> returned to Researcher.")

final_brief = writer.write(topic, questions, research_notes, critic_feedback)
print("\n--- FINAL RESEARCH BRIEF ---")
print(final_brief)
execution_log.append("Writer ran: created final research brief.")

print("\n--- EXECUTION LOG ---")
for step in execution_log:
    print("-", step)