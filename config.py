# config.py

# Thresholds and constants for the Support Triage Agent

# --- Thresholds ---
# Minimum similarity score for retrieval to be considered relevant (0–1)
RETRIEVAL_SIMILARITY_THRESHOLD = 0.65
# Minimum confidence score for auto-response (0–1)
CLASSIFICATION_CONFIDENCE_THRESHOLD = 0.7
# Chunk size for document splitting (tokens/characters)
CHUNK_SIZE = 350
# Number of top chunks to retrieve
TOP_K = 3

# --- Escalation ---
# Keywords that always trigger escalation
ESCALATE_KEYWORDS = [
    'fraud', 'unauthorized', 'account access', 'locked account', 'billing dispute',
    'chargeback', 'stolen', 'phishing', 'identity theft', 'compromised', 'refund',
    'dispute', 'blocked', 'reset password', 'cannot login', 'login issue', 'security breach'
]

# --- Classification ---
REQUEST_TYPES = ['faq', 'billing', 'technical', 'account', 'fraud']
PRODUCT_AREAS = ['hackerrank', 'claude', 'visa']

# --- Logging ---
LOG_FILE = 'output/log.txt'

# --- Output ---
OUTPUT_COLUMNS = [
    'ticket_id',
    'request_type',
    'product_area',
    'decision',
    'confidence_score',
    'response'
]
