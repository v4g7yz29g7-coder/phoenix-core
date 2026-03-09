"""
Управление базой знаний.
"""
import json
from typing import List, Dict

class KnowledgeBase:
    def __init__(self, path: str = "knowledge_base.json"):
        self.path = path
        self.data = self._load()
    
    def _load(self) -> List[Dict]:
        try:
            with open(self.path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def save(self):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def get_all(self) -> List[Dict]:
        return self.data
    
    def get_by_id(self, id: int) -> Dict:
        for item in self.data:
            if item.get('id') == id:
                return item
        return None
    
    def add(self, item: Dict) -> int:
        item['id'] = len(self.data) + 1
        self.data.append(item)
        self.save()
        return item['id']
    
    def update(self, id: int, updates: Dict) -> bool:
        for i, item in enumerate(self.data):
            if item.get('id') == id:
                self.data[i].update(updates)
                self.save()
                return True
        return False
    
    def delete(self, id: int) -> bool:
        self.data = [item for item in self.data if item.get('id') != id]
        self.save()
        return True
