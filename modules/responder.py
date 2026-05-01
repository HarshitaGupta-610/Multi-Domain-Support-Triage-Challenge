"""
modules/responder.py
Response Engine: Strictly grounded, no hallucination. Guardrails block unsupported/hallucinated answers.
"""
def generate_response(issue, retrieval_results, escalate):
    """
    Guardrail: Only answer if context is relevant and sufficient. Block hallucination, escalate if uncertain.
    """
    # Guardrail 1: Escalate if flagged by risk engine or no retrieval
    if escalate or not retrieval_results:
        return 'Cannot confirm answer from available information. Escalating to support team.'
    # Guardrail 2: Check if context is actually relevant to the issue
    context = retrieval_results[0]['chunk']
    sim = retrieval_results[0]['similarity'] if retrieval_results else 0.0
    # Heuristic: context must mention at least one keyword from the issue
    import re
    issue_keywords = [w for w in re.findall(r'\w+', issue.lower()) if len(w) > 3]
    context_lc = context.lower() if context else ''
    relevant = any(kw in context_lc for kw in issue_keywords)
    # Guardrail 3: Only respond if context is relevant and similarity is high
    if context and relevant and sim > 0.5:
        return f"Based on our documentation: {context.strip()}"
    # Otherwise, block unsupported/hallucinated answers and escalate
    return 'Cannot confirm answer from available information. Escalating to support team.'
