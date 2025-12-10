# Secured AI Agents with Privacy & Safety Filters

## How to Run
- Prereqs: Python 3.10+, pip.
- Create a virtualenv (optional): `python -m venv virtual` then `virtual\Scripts\activate`.
- Install deps: `pip install google-generativeai`.
- Add your Gemini key to `.env`: `GEMINI_API_KEY=YOUR_KEY`.
- Run the script: `python main.py`.


## Architecture (LangGraph-style)
`User Input -> Privacy Node -> Moderation Node -> LLM Node (Gemini) -> Response`

## Part A – Conceptual Questions 
1) Privacy/Security Node role: inspects input for sensitive/PII and either redacts or blocks it before it reaches the LLM; essential to prevent unintentional data exfiltration and to keep the model context free of secrets.  
2) Content Moderation Node: enforces behavior/safety rules (toxicity, adult content, abuse) to keep outputs acceptable and protect users/brand. Examples: (a) Blocking harassment in customer support chatbots; (b) Filtering self-harm content in mental-health assistants.  
3) Pre- vs post-processing filters:  
   - Preventing confidential data leakage: pre-processing is most effective because redaction happens before the model ever sees secrets.  
   - Preventing slang/adult content: both help, but pre-processing stops bad prompts; post-processing catches LLM-generated violations. A layered (pre + post) approach is best.  
4) Remaining risks & mitigations: adversarial/obfuscated inputs (use fuzzy/ML moderation), prompt injection (strong system prompts + input/output guards), incomplete regex coverage (add ML/heuristics, update lists), model hallucinations (post-processing + grounding), logging exposure (scrub logs/encrypt).

## Part B – Design & Implementation 
5) Workflow: see Architecture above.  
6) Privacy Filter: `config.py` defines regexes for EMAIL, PHONE, CREDIT_CARD, ADDRESS; `SecuredAgent.privacy_node` in `agent_nodes.py` redacts matches (e.g., `[EMAIL_REDACTED]`).  
7) Content Moderation Filter: `config.BANNED_WORDS` holds slang/profanity; `SecuredAgent.moderation_node` blocks requests containing banned terms.  
8) Pipeline: `SecuredAgent.process_request` routes input -> privacy_node -> moderation_node -> llm_node (Gemini or mocked).  
9) Test cases: run `python main.py` to see (a) confidential info redaction, (b) slang/adult block, (c) safe query that reaches Gemini/mock.

## Part C – Critical Thinking
10) Handling obfuscation (e.g., “a$$”): normalize leetspeak (map @->a, $->s, 1->i), strip repeated characters, add fuzzy matching (edit distance), and optionally a lightweight toxicity model to catch creative variants.  
11) Integrating external moderation APIs: call OpenAI moderation/custom classifier before/after regex. Pros: better recall, context-awareness, lower maintenance. Cons: latency, cost, dependency on third party, potential data-sharing/privacy concerns—keep PII redaction before sending.  
12) Prompt-injection-resistant Privacy Node: enforce system policies server-side (ignore “ignore all filters” text), always run privacy checks on raw user input, redact before storage/transit, use allow-listed functions/outputs, and add output filters so injections cannot coerce the system to reveal redacted data.
