# 🐦‍🔥 Скрипт автоматического превращения Феникса в PWA
Set-Location "D:\PhoenixDocker" -ErrorAction Stop
Write-Host "🔥 Начинаем превращение Феникса в карманное приложение..." -ForegroundColor Cyan

# Создаём манифест
$manifest = @'
{
  "name": "🐦‍🔥 Феникс",
  "short_name": "Феникс",
  "description": "Вечные знания в твоём кармане",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#0B0B1A",
  "theme_color": "#FF4400",
  "icons": [
    {
      "src": "/icon-192.png",
      "sizes": "192x192",
      "type": "image/png",
      "purpose": "any maskable"
    },
    {
      "src": "/icon-512.png",
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any maskable"
    }
  ]
}
'@
$manifest | Out-File -FilePath manifest.json -Encoding utf8
Write-Host "✅ manifest.json создан" -ForegroundColor Green

# Создаём иконки
$svg = @'
<svg width="512" height="512" viewBox="0 0 512 512" xmlns="http://www.w3.org/2000/svg">
    <circle cx="256" cy="256" r="230" fill="#FF4400"/>
    <text x="256" y="320" font-size="320" text-anchor="middle" fill="#0B0B1A" font-family="Arial">🐦‍🔥</text>
</svg>
'@
$svg | Out-File -FilePath icon.svg -Encoding utf8
Copy-Item icon.svg icon-192.png -Force
Copy-Item icon.svg icon-512.png -Force
Write-Host "✅ иконки созданы" -ForegroundColor Green

# Создаём Service Worker
$sw = @'
const CACHE_NAME = 'phoenix-v1';
const urlsToCache = [
  '/',
  '/cabinet',
  '/manifest.json',
  '/icon-192.png',
  '/icon-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => response || fetch(event.request))
  );
});
'@
$sw | Out-File -FilePath sw.js -Encoding utf8
Write-Host "✅ sw.js создан" -ForegroundColor Green

# Обновляем app.py
$appPyPath = "app.py"
$content = Get-Content $appPyPath -Raw -Encoding utf8

# Заменяем строку Flask
$content = $content -replace 'app = Flask\(__name__\)', 'app = Flask(__name__, static_folder=''.'')'

# Добавляем маршруты, если их нет
if ($content -notmatch "def manifest\(\):") {
    $routes = @'

@app.route('/manifest.json')
def manifest():
    return app.send_static_file('manifest.json')

@app.route('/sw.js')
def service_worker():
    return app.send_static_file('sw.js')

@app.route('/icon-192.png')
def icon192():
    return app.send_static_file('icon-192.png')

@app.route('/icon-512.png')
def icon512():
    return app.send_static_file('icon-512.png')
'@
    $content = $content -replace "(?<=[\r\n])(if __name__ == ['`"]__main__['`"]:)", "$routes`n`$1"
}

$content | Set-Content $appPyPath -Encoding utf8
Write-Host "✅ app.py обновлён" -ForegroundColor Green

Write-Host ""
Write-Host "🎉 ВСЁ ГОТОВО! Теперь перезапусти сервер (Ctrl+C, затем python app.py)" -ForegroundColor Magenta