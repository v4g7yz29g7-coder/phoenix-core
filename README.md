# 🐦‍🔥 Единый образ Феникс

## Что внутри
- API-шлюз (Flask) с SQLite для искр
- Все знания (из последней версии)
- Портал (статический HTML)

## Запуск
```bash
docker build -t phoenix .
docker run -p 8080:8080 phoenix
API endpoints
GET /api/knowledge — все знания

GET /api/search?q=... — поиск

POST /api/vote — голосование

GET /api/profile/:id — профиль

POST /api/profile — создать профиль
После запуска открой http://localhost:8080
