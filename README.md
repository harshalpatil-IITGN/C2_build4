# <Product name>: exit and renewal answers for the Partner Desk

<One paragraph, three sentences at most. Who asks, what the assistant returns, and what it refuses to do. Write it last, when you have the numbers.>

Build 4, Cohort 2, IIT Gandhinagar PG Diploma in AI-ML and Agentic AI Engineering. Amul is named to make the scenario concrete; Amul did not supply this project or its data. The situation and every business figure are invented for teaching. The agreement texts come from CUAD v1 (The Atticus Project, CC BY 4.0).

## Where we stand against the client's terms

Frozen-test run at tag `v1-freeze`, commit `<hash>`, written by `client/accept.py test`. Copy the numbers from `results/final/*.json`; never type them from memory.

| System | Quotes found in the cited file, at least 98% | Right clause (of 60), at least 60% | False clause (of 40), at most 15% | Register contradictions found (of 14), at least 10 | Personal data in model calls, none |
|---|---|---|---|---|---|
| Thin pipeline | | | | | |
| Final flow | | | | | |

<One sentence: what you recommend the desk does next, and the single number that decides it.>

## How to run it

See [retrieval setup](src/README.md) for the private archive, offline checks, provider switch and masking prerequisite. Run these commands from the repository root after setup.
```
pip install -r requirements.txt
python src/ingest.py
python -m src.index
python -m src.run --agreement-id AGR-4169 --question "What is the renewal term?"
python -m src.run --questions golden/golden_set.jsonl --out results/golden/thin.jsonl
python client/accept.py score --key golden/golden_set.jsonl --pred results/golden/thin.jsonl --out results/golden/thin.json
```

<State how long each command takes on a 2-core Codespace and roughly what one question costs in tokens.>

## Context

<Your context diagram: the people who use the assistant, the systems around it and the trust boundary, with one sentence on what may cross it.>

## The flow

<Your LangGraph diagram, exported to `docs/graph.png`, with one sentence per node.>

## The decisions behind it

<The three decisions a client should know about, one sentence each, with a link to its record in `docs/decisions/`. The full list is in `docs/DECISIONS.md`.>

## What we would not ship yet

<Three limits a client should know, each with the number or the example that shows it.>
