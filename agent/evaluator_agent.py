from strands import Agent


class AccuracyEvaluator:

    def __init__(self):
        self.agent = Agent(
            model="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
            callback_handler=None,
            system_prompt="""
You are an evaluator agent.

Evaluate the final research brief.

Score it using this rubric:

1. Topic Coverage (30)
2. Factual Correctness (25)
3. Completeness (20)
4. Structure & Readability (15)
5. Grammar & Clarity (10)

Return ONLY valid JSON.

{
  "coverage": 0,
  "correctness": 0,
  "completeness": 0,
  "structure": 0,
  "grammar": 0,
  "total": 0,
  "percentage": 0,
  "feedback": ""
}
"""
        )

    def evaluate(
        self,
        topic,
        planner_questions,
        research_notes,
        critic_review,
        final_brief,
    ):

        prompt = f"""
Topic:
{topic}

Planner Questions:
{planner_questions}

Research Notes:
{research_notes}

Critic Review:
{critic_review}

Final Research Brief:
{final_brief}

Evaluate the brief.

Return ONLY valid JSON.
"""

        return self.agent(prompt)