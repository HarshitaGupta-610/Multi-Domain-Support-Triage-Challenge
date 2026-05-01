"""
modules/classifier.py
Hybrid classification: rule-based keywords + semantic similarity (sentence-transformers)
"""
import re
from sentence_transformers import SentenceTransformer, util
from config import REQUEST_TYPES, PRODUCT_AREAS

class Classifier:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        # Rule-based keyword dictionaries
        self.request_keywords = {
            'faq': ['how', 'what', 'where', 'when', 'can I', 'help'],
            'billing': ['invoice', 'payment', 'charge', 'refund', 'billing', 'dispute'],
            'technical': ['error', 'bug', 'issue', 'crash', 'not working', 'fail'],
            'account': ['login', 'account', 'access', 'password', 'profile', 'locked'],
            'fraud': ['fraud', 'unauthorized', 'phishing', 'stolen', 'identity theft', 'compromised']
        }
        self.product_keywords = {
            'hackerrank': ['hackerrank', 'coding', 'assessment'],
            'claude': ['claude', 'ai', 'anthropic'],
            'visa': ['visa', 'card', 'payment', 'transaction']
        }
        self.request_types = REQUEST_TYPES
        self.product_areas = PRODUCT_AREAS

    def classify(self, issue):
        issue_lower = issue.lower()
        # Rule-based classification
        request_type = self._rule_based_classify(issue_lower, self.request_keywords, self.request_types)
        product_area = self._rule_based_classify(issue_lower, self.product_keywords, self.product_areas)
        # Semantic fallback if not found
        if not request_type:
            request_type = self._semantic_classify(issue, self.request_types)
        if not product_area:
            product_area = self._semantic_classify(issue, self.product_areas)
        return request_type, product_area

    def _rule_based_classify(self, text, keyword_dict, labels):
        for label in labels:
            for kw in keyword_dict.get(label, []):
                if re.search(rf'\b{re.escape(kw)}\b', text):
                    return label
        return None

    def _semantic_classify(self, text, labels):
        emb_issue = self.model.encode(text, convert_to_tensor=True)
        emb_labels = self.model.encode(labels, convert_to_tensor=True)
        sims = util.pytorch_cos_sim(emb_issue, emb_labels)[0].cpu().numpy()
        idx = sims.argmax()
        if sims[idx] > 0.5:
            return labels[idx]
        return None# modules/classifier.py
"""
Classification Engine: Multi-label classification using rule-based and semantic similarity.
"""
import re
from sentence_transformers import SentenceTransformer, util
from sklearn.preprocessing import MultiLabelBinarizer
from config import REQUEST_TYPES, PRODUCT_AREAS

class Classifier:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.request_keywords = {
            'faq': ['how', 'what', 'where', 'when', 'can I', 'help'],
            'billing': ['invoice', 'payment', 'charge', 'refund', 'billing', 'dispute'],
            'technical': ['error', 'bug', 'issue', 'crash', 'not working', 'fail'],
            'account': ['login', 'account', 'access', 'password', 'profile', 'locked'],
            'fraud': ['fraud', 'unauthorized', 'phishing', 'stolen', 'identity theft', 'compromised']
        }
        self.product_keywords = {
            'hackerrank': ['hackerrank', 'coding', 'assessment'],
            'claude': ['claude', 'ai', 'anthropic'],
            'visa': ['visa', 'card', 'payment', 'transaction']
        }
        self.request_types = REQUEST_TYPES
        self.product_areas = PRODUCT_AREAS

    def classify(self, issue):
        issue_lower = issue.lower()
        # Rule-based
        request_type = self._rule_based_classify(issue_lower, self.request_keywords, self.request_types)
        product_area = self._rule_based_classify(issue_lower, self.product_keywords, self.product_areas)
        # Semantic fallback if not found
        if not request_type:
            request_type = self._semantic_classify(issue, self.request_types)
        if not product_area:
            product_area = self._semantic_classify(issue, self.product_areas)
        return request_type, product_area

    def _rule_based_classify(self, text, keyword_dict, labels):
        for label in labels:
            for kw in keyword_dict.get(label, []):
                if re.search(rf'\b{re.escape(kw)}\b', text):
                    return label
        return None

    def _semantic_classify(self, text, labels):
        emb_issue = self.model.encode(text, convert_to_tensor=True)
        emb_labels = self.model.encode(labels, convert_to_tensor=True)
        sims = util.pytorch_cos_sim(emb_issue, emb_labels)[0].cpu().numpy()
        idx = sims.argmax()
        if sims[idx] > 0.5:
            return labels[idx]
        return None
