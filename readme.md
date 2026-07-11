# Research Team Multi-Agent System

## Overview

This project is a multi-agent research system built using the Strands Agents SDK.

It takes a research topic from the user and produces one structured research brief using multiple specialized agents.

## Agent Roles

### Planner Agent

Breaks the research topic into exactly seven research questions.

### Researcher Agent

Answers the questions created by the Planner and prepares research notes.

### Critic Agent

Reviews the research for completeness and quality.

It returns:

```text
STATUS: sufficient
```

or:

```text
STATUS: insufficient
```

### Writer Agent

Combines the approved research into one final structured research brief.

## Workflow Pattern

This project uses a graph-based multi-agent pattern.

```text
User Topic
    |
    v
Planner
    |
    v
Researcher
    |
    v
Critic
   / \
  /   \
Insufficient  Sufficient
 |               |
 v               v
Researcher      Writer
                 |
                 v
        Final Research Brief
```

A graph was chosen because it provides:

* Fixed and clear agent responsibilities
* Conditional routing
* Support for loops
* Easy execution tracking

## Conditional Branch

If the Critic marks the research as insufficient, the graph routes the work back to the Researcher.

If the Critic approves the research, the graph sends it to the Writer.

## Maximum Iteration Guard

The graph uses a maximum node execution limit to prevent an infinite loop between the Researcher and Critic.

```python
builder.set_max_node_executions(8)
```

## Project Structure

```text
Multi_Agent_system/
│
├── agent/
│   ├── planner_agent.py
│   ├── research_agent.py
│   ├── critic_agent.py
│   └── writer_agent.py
│
├── graph_main.py
├── requirements.txt
└── README.md
```

## Requirements

* Python 3.12 or 3.13
* AWS account with Amazon Bedrock access
* AWS CLI configured
* Strands Agents SDK

Install dependencies:

```bash
pip install strands-agents boto3
```

## AWS Login

For AWS SSO:

```bash
aws sso login
```

Make sure the configured AWS region supports the selected Bedrock model.

## Run the Project

```bash
python graph_main.py
```

Enter a topic and language:

```text
Enter research topic: Transformers
Enter research language: English
```

## Output

The system displays:

* Graph status
* Agent execution order
* Planner questions
* Researcher notes
* Critic review
* Final research brief
* Branch decisions
* Token usage

Example execution path:

```text
planner -> researcher -> critic -> writer
```

If more research is required:

```text
planner -> researcher -> critic -> researcher -> critic -> writer
```



