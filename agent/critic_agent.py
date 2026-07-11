from strands import Agent


class CriticAgent:
    def __init__(self):
        self.agent = Agent(
            model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            system_prompt="""
You are a Critic Agent.

Your job is to review research notes and decide if they are good enough
for writing a final research brief.

Check:
1. Are all planner questions answered?
2. Are the answers clear?
3. Are important points missing?
4. Is the research too shallow?

Return your answer in this exact format:

STATUS: sufficient OR insufficient

FEEDBACK:
your short feedback here
""",     
            callback_handler=None
        )
    def get_agent(self):
        return self.agent
    
    def review(self, questions, research_notes):
        prompt = f"""
Planner Questions:
{questions}

Research Notes:
{research_notes}

Review the research notes.
"""
        response = self.agent(prompt)
        return response