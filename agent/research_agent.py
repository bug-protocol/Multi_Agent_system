from strands import Agent


class ResearchAgent:
    def __init__(self):
        self.agent = Agent(
            model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            system_prompt="""
            You are a Researcher Agent.

            Your job is to answer the research questions provided by the Planner.

            Rules:
            1. Answer each question clearly and accurately.
            2. Keep each answer concise but informative.
            3. Do not create new questions.
            4. Do not write the final research brief.
            5. Maintain the same numbering as the input questions.
            """,
            
            callback_handler=None
        )
    
    def get_agent(self):
        return self.agent
    
    def research(self, questions):
        prompt = f"""
Research the following questions and provide concise research notes.

Questions:
{questions}
"""
        response = self.agent(prompt)
        return response