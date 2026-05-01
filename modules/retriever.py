"""
modules/retriever.py
Retrieval System: Loads corpus, chunks, embeds, and retrieves top-k relevant chunks using FAISS.
"""
import os
import glob
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from config import CHUNK_SIZE, TOP_K

class Retriever:
    def __init__(self, corpus_dir='data/corpus', model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.corpus_dir = corpus_dir
        self.chunks = []
        self.chunk_sources = []
        self.embeddings = None
        self.index = None
        self._load_and_index_corpus()

    def _load_and_index_corpus(self):
        texts = []
        for file in glob.glob(os.path.join(self.corpus_dir, '*')):
            with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                texts.extend(self._intelligent_chunk_text(content, file))
        # Remove empty/irrelevant chunks (e.g., too short)
        filtered = [(c, s) for c, s in texts if c and len(c.strip()) > 20]
        self.chunks = [t[0] for t in filtered]
        self.chunk_sources = [t[1] for t in filtered]
        if self.chunks:
            self.embeddings = self.model.encode(self.chunks, convert_to_numpy=True, show_progress_bar=True)
            dim = self.embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dim)
            self.index.add(self.embeddings)
        else:
            self.embeddings = np.zeros((1, 384), dtype='float32')
            self.index = faiss.IndexFlatL2(384)

    def _intelligent_chunk_text(self, text, source):
        """
        Chunk text by paragraphs, then sentences, keeping chunks between 200-500 characters.
        """
        import re
        min_len, max_len = 200, 500
        paragraphs = [p.strip() for p in re.split(r'\n{2,}', text) if p.strip()]
        chunks = []
        for para in paragraphs:
            if len(para) <= max_len:
                chunks.append((para, source))
            else:
                # Further split by sentences
                sents = re.split(r'(?<=[.!?]) +', para)
                chunk = ''
                for sent in sents:
                    if len(chunk) + len(sent) < max_len:
                        chunk += sent + ' '
                    else:
                        if len(chunk) >= min_len:
                            chunks.append((chunk.strip(), source))
                        chunk = sent + ' '
                if len(chunk.strip()) >= min_len:
                    chunks.append((chunk.strip(), source))
        return chunks

    def retrieve(self, query, top_k=TOP_K):
        if not self.chunks or not self.embeddings.any():
            return []
        query_emb = self.model.encode([query], convert_to_numpy=True)
        D, I = self.index.search(query_emb, top_k)
        results = []
        for idx, dist in zip(I[0], D[0]):
            if idx < len(self.chunks):
                sim = 1 / (1 + dist)  # Convert L2 to similarity
                results.append({'chunk': self.chunks[idx], 'source': self.chunk_sources[idx], 'similarity': sim})
        return results# modules/retriever.py
"""
Retrieval System: Loads corpus, chunks, embeds, and retrieves top-k relevant chunks using FAISS.
"""
import os
import glob
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from config import CHUNK_SIZE, TOP_K

class Retriever:
    def __init__(self, corpus_dir='data/corpus', model_name='all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
        self.corpus_dir = corpus_dir
        self.chunks = []
        self.chunk_sources = []
        self.embeddings = None
        self.index = None
        self._load_and_index_corpus()

    def _load_and_index_corpus(self):
        texts = []
        for file in glob.glob(os.path.join(self.corpus_dir, '*')):
            with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                texts.extend(self._chunk_text(content, file))
        self.chunks = [t[0] for t in texts]
        self.chunk_sources = [t[1] for t in texts]
        self.embeddings = self.model.encode(self.chunks, convert_to_numpy=True, show_progress_bar=True)
        dim = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dim)
        self.index.add(self.embeddings)

    def _chunk_text(self, text, source):
        # Simple chunking by sentences (could be improved)
        sentences = text.split('. ')
        chunks = []
        chunk = ''
        for sent in sentences:
            if len(chunk) + len(sent) < CHUNK_SIZE:
                chunk += sent + '. '
            else:
                chunks.append((chunk.strip(), source))
                chunk = sent + '. '
        if chunk:
            chunks.append((chunk.strip(), source))
        return chunks

    def retrieve(self, query, top_k=TOP_K):
        if not self.chunks or not self.embeddings.any():
            return []
        query_emb = self.model.encode([query], convert_to_numpy=True)
        k = min(top_k, len(self.chunks))
        D, I = self.index.search(query_emb, k)
        # Normalize similarity scores (0–1)
        max_dist = np.max(D) if D.size > 0 else 1.0
        min_dist = np.min(D) if D.size > 0 else 0.0
        results = []
        for idx, dist in zip(I[0], D[0]):
            if idx < len(self.chunks):
                # Lower L2 = more similar; normalize so best is 1, worst is 0
                norm_sim = 1.0 if max_dist == min_dist else 1 - (dist - min_dist) / (max_dist - min_dist)
                results.append({
                    'chunk': self.chunks[idx],
                    'source': self.chunk_sources[idx],
                    'similarity': round(norm_sim, 3)
                })
        return results
