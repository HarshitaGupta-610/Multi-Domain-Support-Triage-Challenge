"""
modules/risk_engine.py
Risk Engine: Strict escalation rules and reasoning output.
"""
from config import ESCALATE_KEYWORDS, CLASSIFICATION_CONFIDENCE_THRESHOLD, RETRIEVAL_SIMILARITY_THRESHOLD

def should_escalate(issue, request_type, confidence_score, retrieval_results):
    """
    Returns (escalate: bool, reason: str or None)
    Escalate if:
      - Critical keywords present
      - Request type is fraud/account/billing and relevant keywords present
      - Confidence below threshold
      - Retrieval similarity below threshold or no relevant context
    """
    def should_escalate(issue, request_type, confidence_score, retrieval_results):
        """
        Returns (escalate: bool, reason: str)
        Escalate if:
          - Fraud, billing dispute, or account lock/unauthorized/blocked/locked
          - Classification confidence is low
          - Retrieval similarity is low or no relevant context
        Always provide an explainable reason.
        """
        issue_lc = issue.lower()
        # 1. Always escalate for fraud, billing disputes, account lock issues
        fraud_terms = ['fraud', 'unauthorized', 'phishing', 'stolen', 'identity theft', 'compromised']
        billing_terms = ['billing dispute', 'chargeback', 'refund', 'dispute', 'payment issue']
        account_terms = ['account lock', 'locked account', 'blocked', 'cannot login', 'login issue', 'reset password', 'access denied']
        for kw in fraud_terms:
            if kw in issue_lc:
                return True, f"Escalated: Detected fraud-related keyword '{kw}'."
        for kw in billing_terms:
            if kw in issue_lc:
                return True, f"Escalated: Detected billing dispute keyword '{kw}'."
        for kw in account_terms:
            if kw in issue_lc:
                return True, f"Escalated: Detected account lock/access issue keyword '{kw}'."
        # 2. Escalate for request type if keyword present
        if request_type in ['fraud', 'account', 'billing']:
            for kw in fraud_terms + billing_terms + account_terms:
                if kw in issue_lc:
                    return True, f"Escalated: Request type '{request_type}' with sensitive keyword '{kw}'."
        # 3. Escalate if classification confidence is low
        if confidence_score < CLASSIFICATION_CONFIDENCE_THRESHOLD:
            return True, f"Escalated: Low classification confidence ({confidence_score:.2f} < {CLASSIFICATION_CONFIDENCE_THRESHOLD})."
        # 4. Escalate if retrieval similarity is low or no relevant context
        if not retrieval_results or max([r["similarity"] for r in retrieval_results]) < RETRIEVAL_SIMILARITY_THRESHOLD:
            max_sim = max([r["similarity"] for r in retrieval_results], default=0.0) if retrieval_results else 0.0
            return True, f"Escalated: Retrieval context insufficient (max similarity {max_sim:.2f} < {RETRIEVAL_SIMILARITY_THRESHOLD})."
        # 5. Fallback: escalate if nothing relevant found at all
        if not retrieval_results or len(retrieval_results) == 0:
            return True, "Escalated: No retrieval results found."
        # Otherwise, do not escalate
        return False, "No escalation needed."
        if kw in issue.lower():
            reason = f'Escalated due to keyword: {kw}'
            return True, reason
    # Always escalate for certain request types
    if request_type in ['fraud', 'account', 'billing']:
        for kw in ['fraud', 'unauthorized', 'dispute', 'account', 'access', 'billing']:
            if kw in issue.lower():
                reason = f'Escalated due to request type: {request_type} and keyword: {kw}'
                return True, reason
    # Escalate if confidence is low
    if confidence_score < CLASSIFICATION_CONFIDENCE_THRESHOLD:
        reason = f'Escalated due to low confidence ({confidence_score:.2f})'
        return True, reason
    # Escalate if no relevant retrieval
    if not retrieval_results or max([r["similarity"] for r in retrieval_results]) < RETRIEVAL_SIMILARITY_THRESHOLD:
        reason = 'Escalated due to insufficient retrieval context'
        return True, reason
    return False, None
