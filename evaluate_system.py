import json
import re
from datetime import datetime
from pathlib import Path

from graph_main import run_research
from agent.evaluator_agent import AccuracyEvaluator


def extract_agent_text(agent_result):
    if not agent_result:
        return ""

    try:
        return agent_result.message["content"][0]["text"]
    except (AttributeError, KeyError, IndexError, TypeError):
        return str(agent_result)


def parse_evaluation_json(text):
    cleaned = text.strip()

    cleaned = re.sub(
        r"^```json\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    cleaned = re.sub(
        r"\s*```$",
        "",
        cleaned,
    )

    try:
        return json.loads(cleaned)

    except json.JSONDecodeError as original_error:
        match = re.search(
            r"\{.*\}",
            cleaned,
            flags=re.DOTALL,
        )

        if match:
            return json.loads(match.group())

        raise ValueError(
            "Evaluator did not return valid JSON.\n\n"
            f"Response:\n{cleaned}"
        ) from original_error


def validate_evaluation(evaluation):
    required_scores = {
        "coverage": 30,
        "correctness": 25,
        "completeness": 20,
        "structure": 15,
        "grammar": 10,
    }

    total = 0

    for field, maximum in required_scores.items():
        score = evaluation.get(field)

        if not isinstance(score, (int, float)):
            raise ValueError(
                f"Invalid score for '{field}': {score}"
            )

        if score < 0 or score > maximum:
            raise ValueError(
                f"'{field}' must be between 0 and {maximum}."
            )

        total += score

    evaluation["total"] = total
    evaluation["percentage"] = round(total, 2)
    evaluation["result"] = "PASS" if total >= 70 else "FAIL"

    return evaluation


def generate_report(research_data, evaluation):
    execution_order = " -> ".join(
        research_data["execution_order"]
    )

    branch_logs = research_data.get("branch_log", [])

    branch_text = (
        "\n".join(f"- {entry}" for entry in branch_logs)
        if branch_logs
        else "- No branch decision recorded."
    )

    report = f"""# Research Team Evaluation Report

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

**Topic:** {research_data["topic"]}

**Language:** {research_data["language"]}

## Quality Score

| Category | Score |
|---|---:|
| Topic coverage | {evaluation["coverage"]}/30 |
| Factual correctness | {evaluation["correctness"]}/25 |
| Completeness | {evaluation["completeness"]}/20 |
| Structure | {evaluation["structure"]}/15 |
| Grammar | {evaluation["grammar"]}/10 |
| **Total** | **{evaluation["total"]}/100** |

**Percentage:** {evaluation["percentage"]}%

**Result:** {evaluation["result"]}

## Evaluator Feedback

{evaluation.get("feedback", "No feedback provided.")}

## Execution Order

```text
{execution_order}
{branch_text}
{research_data["token_usage"]}
{research_data["writer_text"]}
"""
    report_path = Path("evaluation_report.md")

    report_path.write_text(
        report,
        encoding="utf-8",
    )

    return report_path

def run_evaluation():
    topic = input("Enter research topic: ").strip()
    language = input("Enter research language: ").strip()
    
    if not topic:
        raise ValueError("Research topic cannot be empty.")

    if not language:
        language = "English"

    print("\nRunning research graph...")

    research_data = run_research(
        topic=topic,
        language=language,
    )

    if not research_data["writer_text"]:
        raise RuntimeError(
            "Writer Agent did not generate a final brief."
        )

    print("Research completed. Running evaluation...")

    evaluator = AccuracyEvaluator()

    evaluation_result = evaluator.evaluate(
        topic=research_data["topic"],
        planner_questions=research_data["planner_text"],
        research_notes=research_data["researcher_text"],
        critic_review=research_data["critic_text"],
        final_brief=research_data["writer_text"],
    )

    evaluation_text = extract_agent_text(
        evaluation_result
    )

    evaluation = parse_evaluation_json(
        evaluation_text
    )

    evaluation = validate_evaluation(
        evaluation
    )

    report_path = generate_report(
        research_data=research_data,
        evaluation=evaluation,
    )

    print("\n--- EVALUATION SCORE ---")
    print(f"Coverage:      {evaluation['coverage']}/30")
    print(f"Correctness:   {evaluation['correctness']}/25")
    print(f"Completeness:  {evaluation['completeness']}/20")
    print(f"Structure:     {evaluation['structure']}/15")
    print(f"Grammar:       {evaluation['grammar']}/10")

    print(f"\nOverall score: {evaluation['percentage']}%")
    print("Result:", evaluation["result"])

    print("\nReport generated:")
    print(report_path.resolve())
    
if __name__ == "__main__":
    run_evaluation()