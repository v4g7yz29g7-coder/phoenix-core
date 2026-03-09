"""
Политики жизненного цикла индексов (ISM - Index State Management).
"""
from typing import Dict, List, Any, Optional
from datetime import datetime

class ISMPolicy:
    """Политика управления жизненным циклом индекса"""

    def __init__(self, name: str):
        self.name = name
        self.states = []
        self.transitions = []

    def add_state(self, name: str, actions: List[Dict]) -> 'ISMPolicy':
        """Добавить состояние"""
        self.states.append({
            'name': name,
            'actions': actions
        })
        return self

    def add_transition(self, from_state: str, to_state: str, condition: Dict) -> 'ISMPolicy':
        """Добавить переход между состояниями"""
        self.transitions.append({
            'from': from_state,
            'to': to_state,
            'condition': condition
        })
        return self

    def to_dict(self) -> Dict:
        """Конвертировать в словарь"""
        return {
            'name': self.name,
            'states': self.states,
            'transitions': self.transitions
        }


class IndexStateManager:
    """Менеджер состояний индексов"""

    def __init__(self):
        self.policies = {}
        self.index_states = {}

    def create_policy(self, name: str) -> ISMPolicy:
        """Создать новую политику"""
        policy = ISMPolicy(name)
        self.policies[name] = policy
        return policy

    def apply_policy(self, index_name: str, policy_name: str) -> Dict:
        """Применить политику к индексу"""
        if policy_name not in self.policies:
            raise ValueError(f"Policy {policy_name} not found")

        self.index_states[index_name] = {
            'policy': policy_name,
            'current_state': self.policies[policy_name].states[0]['name'],
            'applied_at': datetime.now().isoformat(),
            'last_transition': None
        }

        return self.index_states[index_name]

    def check_transitions(self) -> List[Dict]:
        """Проверить все индексы на необходимость перехода"""
        transitions = []

        for index_name, state_info in self.index_states.items():
            policy = self.policies.get(state_info['policy'])
            if not policy:
                continue

            current_state = state_info['current_state']

            # Ищем переходы из текущего состояния
            for transition in policy.transitions:
                if transition['from'] == current_state:
                    # Проверяем условия
                    if self._check_condition(transition['condition'], index_name):
                        # Выполняем переход
                        state_info['current_state'] = transition['to']
                        state_info['last_transition'] = {
                            'from': current_state,
                            'to': transition['to'],
                            'at': datetime.now().isoformat()
                        }

                        transitions.append({
                            'index': index_name,
                            'from': current_state,
                            'to': transition['to']
                        })

        return transitions

    def _check_condition(self, condition: Dict, index_name: str) -> bool:
        """Проверить условие перехода"""
        cond_type = condition.get('type')

        if cond_type == 'min_index_age':
            days = condition.get('days', 90)
            # Проверяем возраст индекса (упрощённо)
            return True  # В реальности проверять дату создания

        elif cond_type == 'min_doc_count':
            min_docs = condition.get('min_docs', 1000)
            # Проверяем количество документов
            return True

        return False

    def get_index_state(self, index_name: str) -> Dict:
        """Получить состояние индекса"""
        return self.index_states.get(index_name, {})

    def get_all_states(self) -> Dict:
        """Получить все состояния"""
        return self.index_states
