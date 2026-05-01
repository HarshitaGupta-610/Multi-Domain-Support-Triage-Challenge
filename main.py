"""
main.py
Terminal-based Support Triage Agent Pipeline Controller
"""
import os
import pandas as pd
from config import OUTPUT_COLUMNS
from modules.classifier import Classifier
from modules.retriever import Retriever
from modules.risk_engine import should_escalate
from modules.responder import generate_response
from modules.logger import log_structured

def compute_confidence_score(similarity, request_type, product_area):
    """
    Combine normalized similarity (0-1) and classification certainty (1 if both labels, 0.5 if one, 0 if none).
    Returns a float in [0, 1].
    """
    if similarity is None:
        similarity = 0.0
    classified = 0
    if request_type and product_area:
        classified = 1.0
    elif request_type or product_area:
        classified = 0.5
    else:
        classified = 0.0
    # Weighted average: similarity (0.6), classified (0.4)
    score = 0.6 * similarity + 0.4 * classified
    return round(score, 2)

def main(input_csv, output_csv):
    classifier = Classifier()
    retriever = Retriever()
    df = pd.read_csv(input_csv)
    # If 'ticket_id' not present, generate one
    if 'ticket_id' not in df.columns:
        df['ticket_id'] = [f'ticket_{i+1}' for i in range(len(df))]
    # Map possible column names to expected ones
    # Use 'Issue' for 'issue' if present
    if 'issue' not in df.columns:
        if 'Issue' in df.columns:
            df['issue'] = df['Issue']
        else:
            raise ValueError('No issue or Issue column found in input CSV.')
    results = []
    for _, row in df.iterrows():
        ticket_id = row['ticket_id']
        issue = row['issue']
        # Classification
        request_type, product_area = classifier.classify(issue)
        # Retrieval
        retrieval_results = retriever.retrieve(issue)
        # Confidence scoring
        similarity = retrieval_results[0]['similarity'] if retrieval_results else 0.0
        confidence_score = compute_confidence_score(similarity, request_type, product_area)
        # Risk
        escalate, escalation_reason = should_escalate(issue, request_type, confidence_score, retrieval_results)
        # Response
        response = generate_response(issue, retrieval_results, escalate)
        # Decision
        decision = 'escalate' if escalate else 'respond'
        # Structured logging
        log_structured(
            ticket_id,
            (request_type, product_area),
            retrieval_results,
            similarity,
            escalation_reason,
            decision
        )
        results.append({
            'ticket_id': ticket_id,
            'request_type': request_type or '',
            'product_area': product_area or '',
            'decision': decision,
            'confidence_score': confidence_score,
            'response': response
        })
    out_df = pd.DataFrame(results, columns=OUTPUT_COLUMNS)
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    out_df.to_csv(output_csv, index=False)
    print(f'Processing complete. Output saved to {output_csv}')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Support Triage Agent')
    parser.add_argument('--input', required=True, help='Input CSV file path')
    parser.add_argument('--output', required=True, help='Output CSV file path')
    args = parser.parse_args()
    main(args.input, args.output)# main.py
"""
Terminal-based Support Triage Agent Pipeline Controller
"""
import os
import pandas as pd
from config import OUTPUT_COLUMNS
from modules.classifier import Classifier
from modules.retriever import Retriever
from modules.risk_engine import should_escalate
from modules.responder import generate_response
from modules.logger import log_step

def normalize_confidence(similarity, classified):
    # Simple normalization: average of similarity and classified (1 if classified, else 0.5)
    if similarity is None:
        similarity = 0.0
    return round((similarity + (1.0 if classified else 0.5)) / 2, 2)

def main(input_csv, output_csv):
    classifier = Classifier()
    retriever = Retriever()
    df = pd.read_csv(input_csv)
    results = []
    for _, row in df.iterrows():
        ticket_id = row['ticket_id']
        issue = row['issue']
        log_step(ticket_id, 'input', issue)
        # Classification
        request_type, product_area = classifier.classify(issue)
        log_step(ticket_id, 'classification', f'{request_type}, {product_area}')
        # Retrieval
        retrieval_results = retriever.retrieve(issue)
        log_step(ticket_id, 'retrieval', str(retrieval_results))
        # Confidence
        similarity = retrieval_results[0]['similarity'] if retrieval_results else 0.0
        classified = bool(request_type and product_area)
        confidence_score = normalize_confidence(similarity, classified)
        # Risk
        escalate, reason = should_escalate(issue, request_type, confidence_score, retrieval_results)
        log_step(ticket_id, 'risk', f'{escalate}, {reason}')
        # Response
        response = generate_response(issue, retrieval_results, escalate)
        log_step(ticket_id, 'response', response)
        # Decision
        decision = 'escalate' if escalate else 'respond'
        results.append({
            'ticket_id': ticket_id,
            'request_type': request_type or '',
            'product_area': product_area or '',
            'decision': decision,
            'confidence_score': confidence_score,
            'response': response
        })
    out_df = pd.DataFrame(results, columns=OUTPUT_COLUMNS)
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    out_df.to_csv(output_csv, index=False)
    print(f'Processing complete. Output saved to {output_csv}')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Support Triage Agent')
    parser.add_argument('--input', required=True, help='Input CSV file path')
    parser.add_argument('--output', required=True, help='Output CSV file path')
    args = parser.parse_args()
    main(args.input, args.output)
