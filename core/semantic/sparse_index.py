"""
Разреженные индексы для семантического поиска.
"""
import json
from typing import Dict, List, Set
from collections import defaultdict

class SparseIndex:
    """Разреженный индекс для быстрого поиска"""
    
    def __init__(self):
        self.index = defaultdict(set)  # term -> doc_ids
        self.doc_terms = {}  # doc_id -> {term: weight}
        self.doc_metadata = {}  # doc_id -> metadata
        
    def add_document(self, doc_id: str, terms: Dict[str, float], metadata: Dict = None):
        """Добавить документ с разреженными термами"""
        self.doc_terms[doc_id] = terms
        if metadata:
            self.doc_metadata[doc_id] = metadata
            
        for term, weight in terms.items():
            self.index[term].add(doc_id)
    
    def search(self, query_terms: Dict[str, float], k: int = 10) -> List[Dict]:
        """Поиск по разреженному индексу"""
        scores = defaultdict(float)
        
        # Собираем все документы, содержащие термы из запроса
        for q_term, q_weight in query_terms.items():
            for doc_id in self.index.get(q_term, []):
                if doc_id in self.doc_terms:
                    doc_weight = self.doc_terms[doc_id].get(q_term, 0)
                    scores[doc_id] += q_weight * doc_weight
        
        # Нормализуем и сортируем
        max_score = max(scores.values()) if scores else 1.0
        results = [
            {
                'id': doc_id,
                'score': score / max_score,
                'metadata': self.doc_metadata.get(doc_id, {})
            }
            for doc_id, score in scores.items()
        ]
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:k]
    
    def prune(self, threshold: float = 0.01):
        """Обрезать редкие термы"""
        to_remove = []
        for term, docs in self.index.items():
            if len(docs) < threshold * len(self.doc_terms):
                to_remove.append(term)
        
        for term in to_remove:
            del self.index[term]
            
        return len(to_remove)
    
    def save(self, path: str):
        """Сохранить индекс"""
        data = {
            'index': {k: list(v) for k, v in self.index.items()},
            'doc_terms': self.doc_terms,
            'doc_metadata': self.doc_metadata
        }
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
    
    def load(self, path: str):
        """Загрузить индекс"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.index = {k: set(v) for k, v in data['index'].items()}
            self.doc_terms = data['doc_terms']
            self.doc_metadata = data.get('doc_metadata', {})
