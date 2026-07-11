from strands import Agent


class PlannerAgent:
    def __init__(self):
        self.agent = Agent(
            model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            system_prompt="""
You are a planner agent for a team doing research on a specific topic.

Your job is to create exactly 7 specific questions for the given research topic.

Strict rules:
1. Do not answer the questions.
2. Only create 7 questions.
3. Questions should cover definition, background, importance, current state, challenges, risks, future scope, and real-world use cases.
4. Return the output as a numbered list.
""",
            callback_handler=None
    )
    def get_agent(self):
        return self.agent

    def plan(self, topic):
        prompt = f"""
Research topic: {topic}

Break this topic into exactly 7 research questions.
"""
        response = self.agent(prompt)
        return response


if __name__ == "__main__":
    topic = input("Enter research topic: ")

    planner = PlannerAgent()
    response = planner.plan(topic)

    print("\n--- PLANNER QUESTIONS ---")
    print(response)