// Переключение вкладок
function showTab(tabName) {
    // Скрыть все вкладки
    document.querySelectorAll('.tab-content').forEach(tab => tab.style.display = 'none');
    // Показать выбранную
    document.getElementById(tabName).style.display = 'block';
    // Обновить активный класс у табов
    document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
    event.target.classList.add('active');
}

// Поиск
function search() {
    const query = document.getElementById('searchInput').value;
    if (!query) return;
    
    fetch(`/search?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            const resultsDiv = document.getElementById('results');
            if (data.length === 0) {
                resultsDiv.innerHTML = '<p>Ничего не найдено.</p>';
            } else {
                resultsDiv.innerHTML = '<h3>Результаты:</h3>' + 
                    data.map(item => `<div><strong>${item.title}</strong><p>${item.content}</p></div>`).join('');
            }
        })
        .catch(() => {
            document.getElementById('results').innerHTML = '<p>Ошибка при поиске.</p>';
        });
}

// Модальное окно авторизации
function showAuthModal() {
    document.getElementById('authModal').style.display = 'flex';
}

function closeAuthModal() {
    document.getElementById('authModal').style.display = 'none';
}

function authenticate() {
    const login = document.getElementById('authLogin').value;
    const password = document.getElementById('authPassword').value;
    alert(`Вход с логином ${login} (заглушка)`);
    closeAuthModal();
}
