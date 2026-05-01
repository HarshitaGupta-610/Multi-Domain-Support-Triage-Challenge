# modules/logger.py
"""
Logging System: Logs each step to output/log.txt
"""
import os
from config import LOG_FILE

def log_structured(ticket_id, classification, retrieval_results, similarity, escalation_reason, decision):
    """
    Write a readable, explainable log for each ticket.
    """
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Ticket ID: {ticket_id}\n")
        f.write(f"Classification: request_type={classification[0]}, product_area={classification[1]}\n")
        f.write(f"Retrieved Documents (top 3):\n")
        for idx, res in enumerate(retrieval_results[:3]):
            f.write(f"  {idx+1}. [Sim={res['similarity']}] Source: {res['source']}\n     Chunk: {res['chunk'][:120].replace('\n',' ')}\n")
        f.write(f"Max Similarity Score: {similarity}\n")
        f.write(f"Escalation Reason: {escalation_reason}\n")
        f.write(f"Final Decision: {decision}\n")
        f.write(f"{'='*60}\n")
