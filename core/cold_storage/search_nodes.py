"""
Специализированные ноды для поиска по холодным данным.
"""
import asyncio
import json
from typing import List, Dict, Any, Optional
from .snapshot_manager import SnapshotManager

class SearchNode:
    """Нода для поиска по холодным данным"""

    def __init__(self, node_id: str, snapshot_manager: SnapshotManager):
        self.node_id = node_id
        self.snapshots = snapshot_manager
        self.is_online = True
        self.current_load = 0.0
        self.searches_performed = 0

    async def search(self, query: str, snapshot_ids: List[str] = None) -> Dict:
        """Поиск по указанным снапшотам"""
        self.searches_performed += 1
        self.current_load += 0.1

        try:
            results = []
            targets = snapshot_ids or self.snapshots.list_snapshots()[:5]

            for snap_info in targets[:3]:  # Ограничиваем для скорости
                snapshot = self.snapshots.get_snapshot(snap_info['id'])
                if snapshot:
                    # Поиск в снапшоте
                    data = snapshot.get('data', {})
                    if query.lower() in json.dumps(data).lower():
                        results.append({
                            'snapshot_id': snap_info['id'],
                            'name': snap_info['name'],
                            'data': data
                        })

            return {
                'node_id': self.node_id,
                'results': results,
                'searches': self.searches_performed
            }
        finally:
            self.current_load -= 0.1

    async def health_check(self) -> Dict:
        """Проверка здоровья ноды"""
        return {
            'node_id': self.node_id,
            'online': self.is_online,
            'load': self.current_load,
            'searches': self.searches_performed,
            'snapshots': len(self.snapshots.list_snapshots())
        }


class SearchNodeCluster:
    """Кластер поисковых нод для холодных данных"""

    def __init__(self, min_nodes: int = 1):
        self.nodes = []
        self.min_nodes = min_nodes
        self.snapshot_manager = SnapshotManager()

    def add_node(self, node_id: str = None) -> SearchNode:
        """Добавить ноду в кластер"""
        if not node_id:
            node_id = f"search_node_{len(self.nodes) + 1}"

        node = SearchNode(node_id, self.snapshot_manager)
        self.nodes.append(node)
        return node

    async def query_remote(self, query: str, snapshot_ids: List[str] = None) -> List[Dict]:
        """Распределённый поиск по всем нодам"""
        if len(self.nodes) < self.min_nodes:
            raise RuntimeError(f"Need at least {self.min_nodes} nodes, have {len(self.nodes)}")

        # Запускаем поиск на всех нодах параллельно
        tasks = [node.search(query, snapshot_ids) for node in self.nodes]
        results = await asyncio.gather(*tasks)

        # Объединяем результаты
        combined = []
        for node_result in results:
            combined.extend(node_result.get('results', []))

        return combined

    async def get_cluster_health(self) -> Dict:
        """Получить состояние кластера"""
        healths = await asyncio.gather(*[node.health_check() for node in self.nodes])

        return {
            'total_nodes': len(self.nodes),
            'active_nodes': len([h for h in healths if h['online']]),
            'avg_load': sum(h['load'] for h in healths) / len(healths) if healths else 0,
            'total_searches': sum(h['searches'] for h in healths),
            'total_snapshots': sum(h['snapshots'] for h in healths),
            'nodes': healths
        }
