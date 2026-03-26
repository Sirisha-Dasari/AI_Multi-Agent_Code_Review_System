# AI Multi-Agent Code Review System

## Project Summary

- Duration: 1.5 months
- Team Size: 1
- Technologies Used: Python, Groq API, LangChain

## Description

This project develops a multi-agent AI system for source code review.
Each agent focuses on a specific review dimension:

1. Bug detection
2. Code readability
3. Performance improvement opportunities

The system takes a code snippet as input and returns consolidated suggestions to improve code quality.
It demonstrates how Generative AI can support developers during code reviews by identifying potential issues and recommending actionable improvements.

This project also explores how multiple AI agents can collaborate to solve complex software engineering tasks.

## Week-Wise Execution Plan (6 Weeks)

### Week 1

1. Defined architecture for a multi-agent review system.
2. Finalized agent responsibilities and review output format.

### Week 2

1. Set up project structure and dependencies.
2. Implemented Streamlit UI for code snippet input.

### Week 3

1. Built Bug Agent for logic and defect detection.
2. Added Readability Agent for maintainability and clarity checks.

### Week 4

1. Added Performance Agent for optimization suggestions.
2. Implemented coordinator synthesis to combine all findings.

### Week 5

1. Improved prompts and response quality.
2. Added robust error handling for API and runtime failures.

### Week 6

1. Completed testing with sample code snippets.
2. Finalized docs and deployment-readiness setup.

## Features

1. Multi-agent code review (Bug, Readability, Performance)
2. Final consolidated summary from a lead synthesis agent
3. Language and review-focus selectors
4. Interactive tab-wise results in Streamlit
5. Secure API key handling using `.env`

## Live Demo

https://ai-multi-agent-code-review-system.streamlit.app/

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create local env file:

```bash
copy .env.example .env
```

3. Add your Groq key in `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_BASE_URL=https://api.groq.com/openai/v1
```

4. Run the app:

```bash
streamlit run app.py
```
