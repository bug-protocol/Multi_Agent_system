from strands import Agent


class WriterAgent:
    def __init__(self):
        self.agent = Agent(
            model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            system_prompt="""
You are a Writer Agent.

Your job is to create the final structured research brief using:
1. The research topic
2. Planner questions
3. Researcher notes
4. Critic feedback

Rules:
1. Do not create new unrelated information.
2. Write clearly and professionally.
3. Structure the brief with headings.
4. Mention that the brief is based on Planner questions, Researcher notes, and Critic review.
""",
            callback_handler=None
        )

    def get_agent(self):
        return self.agent
    
    def write(self, topic, questions, research_notes, critic_feedback):
        prompt = f"""
Research Topic:
{topic}

Planner Questions:
{questions}

Research Notes:
{research_notes}

Critic Feedback:
{critic_feedback}

Create the final structured research brief.
"""
        response = self.agent(prompt)
        return response