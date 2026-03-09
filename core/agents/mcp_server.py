"""
MCP (Model Context Protocol) сервер для общения с AI-агентами.
OpenSearch 3.2+ совместимость.
"""
import asyncio
import json
from typing import Dict, Any, Optional

class MCPServer:
    """Сервер для протокола контекста моделей"""
    
    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.connections = []
        self.context_store = {}
        
    async def start(self):
        """Запуск MCP-сервера"""
        server = await asyncio.start_server(
            self.handle_connection, self.host, self.port
        )
        print(f"✅ MCP Server running on {self.host}:{self.port}")
        return server
    
    async def handle_connection(self, reader, writer):
        """Обработка входящего соединения от агента"""
        addr = writer.get_extra_info('peername')
        self.connections.append(writer)
        
        try:
            while True:
                data = await reader.read(4096)
                if not data:
                    break
                    
                message = json.loads(data.decode())
                response = await self.process_message(message, addr)
                
                writer.write(json.dumps(response).encode())
                await writer.drain()
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
        finally:
            self.connections.remove(writer)
            writer.close()
            await writer.wait_closed()
    
    async def process_message(self, message: Dict, addr) -> Dict:
        """Обработка сообщения от агента"""
        msg_type = message.get('type')
        msg_id = message.get('id')
        
        if msg_type == 'context_request':
            # Агент запрашивает контекст
            context_id = message.get('context_id')
            return {
                'type': 'context_response',
                'id': msg_id,
                'context': self.context_store.get(context_id, {})
            }
        elif msg_type == 'context_update':
            # Агент обновляет контекст
            context_id = message.get('context_id')
            data = message.get('data', {})
            self.context_store[context_id] = data
            return {
                'type': 'context_ack',
                'id': msg_id,
                'status': 'updated'
            }
        else:
            return {
                'type': 'error',
                'id': msg_id,
                'error': f'Unknown message type: {msg_type}'
            }
    
    def broadcast(self, message: Dict):
        """Отправить сообщение всем подключенным агентам"""
        for writer in self.connections:
            try:
                writer.write(json.dumps(message).encode())
            except:
                pass
