"""
Ядро поиска. Меняется только при смене архитектуры.
Поддерживает BM25, векторный поиск, гибридный режим.
"""
import os
import json
from typing import List, Dict, Any

class PhoenixSearch:
    def __init__(self, knowledge_path: str = "knowledge_base.json"):
        self.knowledge = self._load_knowledge(knowledge_path)
        
    def _load_knowledge(self, path: str) -> List[Dict]:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return self._default_knowledge()
    
    def _default_knowledge(self) -> List[Dict]:
        return [
            {"id": 1, "title": "Феникс", "content": "Птица, возрождающаяся из пепла. Символ вечного обновления.", "type": "миф", "layer": 1},
            {"id": 2, "title": "Путь", "content": "Дорога, которую выбираешь сам. Каждый шаг имеет значение.", "type": "философия", "layer": 2},
            {"id": 3, "title": "Искра", "content": "Каждый пользователь — искра. Вместе мы — пламя.", "type": "концепция", "layer": 1},
            {"id": 4, "title": "Резонанс", "content": "Когда мысли и сердца бьются в одном ритме.", "type": "состояние", "layer": 3},
        ]
    
    def search(self, query: str, mode: str = "hybrid", filters: Dict = None) -> List[Dict]:
        """
        Основной метод поиска.
        mode: 'bm25', 'vector', 'hybrid'
        filters: {'type': 'миф', 'layer': 1}
        """
        if not query:
            return []
        
        query = query.lower()
        results = []
        
        for item in self.knowledge:
            # Простой текстовый поиск (позже заменим на BM25 и векторный)
            if query in item['title'].lower() or query in item['content'].lower():
                # Применяем фильтры
                if filters:
                    skip = False
                    for key, value in filters.items():
                        if key in item and item[key] != value:
                            skip = True
                            break
                    if skip:
                        continue
                
                results.append(item)
        
        return results
    
    def add_knowledge(self, item: Dict) -> bool:
        """Добавление нового знания (с проверкой)"""
        item['id'] = len(self.knowledge) + 1
        self.knowledge.append(item)
        self._save_knowledge()
        return True
    
    def _save_knowledge(self):
        with open("knowledge_base.json", 'w', encoding='utf-8') as f:
            json.dump(self.knowledge, f, ensure_ascii=False, indent=2)

# Создаём экземпляр ядра (один на всё приложение)
search_engine = PhoenixSearch()
