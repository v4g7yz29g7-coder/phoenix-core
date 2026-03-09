"""
Управление снапшотами для холодного хранения.
OpenSearch Searchable Snapshots.
"""
import json
import time
import hashlib
from typing import Dict, List, Optional
from pathlib import Path

class SnapshotManager:
    """Менеджер снапшотов для холодного хранения"""

    def __init__(self, storage_path: str = "cold_storage"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        self.snapshots = self._load_index()

    def _load_index(self) -> Dict:
        """Загрузить индекс снапшотов"""
        index_file = self.storage_path / "snapshots.json"
        if index_file.exists():
            with open(index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _save_index(self):
        """Сохранить индекс снапшотов"""
        index_file = self.storage_path / "snapshots.json"
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(self.snapshots, f, ensure_ascii=False, indent=2)

    def create_snapshot(self, name: str, data: Dict, metadata: Dict = None) -> str:
        """Создать снапшот данных"""
        snapshot_id = hashlib.sha256(f"{name}_{time.time()}".encode()).hexdigest()[:16]

        snapshot = {
            'id': snapshot_id,
            'name': name,
            'created': time.time(),
            'metadata': metadata or {},
            'data': data
        }

        # Сохраняем снапшот в отдельный файл
        snapshot_file = self.storage_path / f"{snapshot_id}.json"
        with open(snapshot_file, 'w', encoding='utf-8') as f:
            json.dump(snapshot, f, ensure_ascii=False)

        # Обновляем индекс
        self.snapshots[snapshot_id] = {
            'id': snapshot_id,
            'name': name,
            'created': snapshot['created'],
            'metadata': snapshot['metadata'],
            'file': str(snapshot_file)
        }
        self._save_index()

        return snapshot_id

    def get_snapshot(self, snapshot_id: str) -> Optional[Dict]:
        """Получить снапшот по ID"""
        if snapshot_id not in self.snapshots:
            return None

        snapshot_info = self.snapshots[snapshot_id]
        with open(snapshot_info['file'], 'r', encoding='utf-8') as f:
            return json.load(f)

    def list_snapshots(self, pattern: str = None) -> List[Dict]:
        """Список всех снапшотов"""
        snapshots = list(self.snapshots.values())

        if pattern:
            snapshots = [
                s for s in snapshots
                if pattern.lower() in s['name'].lower()
            ]

        return sorted(snapshots, key=lambda x: x['created'], reverse=True)

    def delete_snapshot(self, snapshot_id: str) -> bool:
        """Удалить снапшот"""
        if snapshot_id not in self.snapshots:
            return False

        # Удаляем файл
        snapshot_file = self.storage_path / f"{snapshot_id}.json"
        if snapshot_file.exists():
            snapshot_file.unlink()

        # Удаляем из индекса
        del self.snapshots[snapshot_id]
        self._save_index()

        return True

    def search_snapshots(self, query: str, limit: int = 10) -> List[Dict]:
        """Поиск по снапшотам"""
        results = []
        query = query.lower()

        for snapshot_id in list(self.snapshots.keys())[:limit]:
            snapshot = self.get_snapshot(snapshot_id)
            if not snapshot:
                continue

            # Поиск в метаданных
            metadata = snapshot.get('metadata', {})
            if any(query in str(v).lower() for v in metadata.values()):
                results.append(snapshot)
                continue

            # Поиск в данных (упрощённо)
            data_str = json.dumps(snapshot.get('data', {}))
            if query in data_str.lower():
                results.append(snapshot)

        return results
