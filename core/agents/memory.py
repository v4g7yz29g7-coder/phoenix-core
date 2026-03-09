"""
Долговременная память для AI-агентов.
OpenSearch 3.5 Agentic Conversation Memory.
"""
import json
import time
from typing import List, Dict, Any, Optional
from collections import deque

class AgenticMemory:
    """Память агента с поддержкой долговременного хранения"""
    
    def __init__(self, max_short_term: int = 100):
        self.short_term = deque(maxlen=max_short_term)  # Недавние взаимодействия
        self.long_term = {}  # Долговременные знания
        self.embeddings = {}  # Векторные представления для поиска
        
    def add_interaction(self, user_input: str, agent_response: str, context: Dict = None):
        """Добавить взаимодействие в память"""
        interaction = {
            'timestamp': time.time(),
            'user': user_input,
            'agent': agent_response,
            'context': context or {},
            'id': f"mem_{len(self.short_term)}_{int(time.time())}"
        }
        
        self.short_term.append(interaction)
        
        # Если взаимодействие важное, сохраняем в долговременную
        if self._is_important(interaction):
            self._promote_to_long_term(interaction)
    
    def _is_important(self, interaction: Dict) -> bool:
        """Определить, важно ли взаимодействие для долговременной памяти"""
        # Пока простая эвристика: длина ответа или ключевые слова
        response = interaction['agent']
        return len(response) > 200 or any(
            kw in response.lower() 
            for kw in ['важно', 'ключевое', 'запомни', 'learn', 'remember']
        )
    
    def _promote_to_long_term(self, interaction: Dict):
        """Переместить в долговременную память"""
        mem_id = interaction['id']
        self.long_term[mem_id] = interaction
        
        # Создаём эмбеддинг (заглушка, позже заменим на реальный)
        self.embeddings[mem_id] = [0.0] * 384  # placeholder
    
    def recall(self, query: str, limit: int = 5) -> List[Dict]:
        """Вспомнить релевантные взаимодействия"""
        results = []
        
        # Поиск по короткой памяти (последние)
        for interaction in reversed(self.short_term):
            if query.lower() in interaction['user'].lower() or query.lower() in interaction['agent'].lower():
                results.append(interaction)
                if len(results) >= limit:
                    break
        
        return results
    
    def get_conversation_context(self, turns: int = 5) -> str:
        """Получить контекст для продолжения разговора"""
        context = []
        for interaction in list(self.short_term)[-turns:]:
            context.append(f"User: {interaction['user']}")
            context.append(f"Agent: {interaction['agent']}")
        return '\n'.join(context)
    
    def save(self, path: str = "agent_memory.json"):
        """Сохранить память в файл"""
        data = {
            'short_term': list(self.short_term),
            'long_term': self.long_term,
            'embeddings': self.embeddings
        }
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load(self, path: str = "agent_memory.json"):
        """Загрузить память из файла"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.short_term = deque(data['short_term'], maxlen=self.short_term.maxlen)
                self.long_term = data['long_term']
                self.embeddings = data['embeddings']
        except FileNotFoundError:
            pass
