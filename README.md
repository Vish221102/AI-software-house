## Agentic AI Software House

An autonomous, multi-agent Software Development Life Cycle (SDLC) pipeline powered by CrewAI and Google Gemini 2.5 Flash. 

## Project Overview
This system replaces traditional single-prompt code generation with a role-based Multi-Agent System (MAS). It features a Product Manager, a Junior Developer, and a Senior QA Engineer that autonomously plan, write, and debug Python applications.

## Key Features
Cybernetic Feedback Loop:The QA Agent utilizes an Abstract Syntax Tree (AST) approach to autonomously self-heal syntax and import errors before saving the final file.

Environment-Aware Generation:Implements local environment introspection (`importlib.metadata`) to eliminate external dependency hallucinations.

Automated Asset Integration:Capable of generating complex GUIs (`pygame`, `tkinter`) mapping to local visual assets.

## Tech Stack
Framework:CrewAI, LangChain
LLM:Google Gemini 2.5 Flash
Python Libraries:python-chess, pygame (for generated artifacts)

## Known Limitations & Future Scope
Context Compounding:Complex state-machine logic can trigger cloud API rate limits (`429 RESOURCE_EXHAUSTED`). Mitigated via `max_rpm` throttling.

Future Work:Integration of a Test-Driven Development (TDD) Agent to execute `pytest` assertions for functional business-logic validation.