// Глобальные переменные игры
let currentGame = {
    questions: [],
    currentStats: 0,
    score: 0,
    topicId: ''
};

const API_URL = 'http://localhost:5000/api';

// Навигация
function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    document.getElementById(screenId).classList.add('active');
}

function showMain() {
    showScreen('main-screen');
}

function showProfile() {
    showScreen('profile-screen');
    loadUserData();
    loadStats(); // Сразу грузим статистику
}

function selectTopic(id) {
    alert("Бу оонньуу сотору баар буолуо!");
}

// === ЛОГИКА ИГРЫ ===

async function startQuiz(topicId) {
    currentGame.topicId = topicId;
    currentGame.score = 0;
    currentGame.currentStats = 0;
    
    // Показываем экран загрузки или сразу экран игры
    showScreen('game-screen');
    document.getElementById('question-text').textContent = "Ыйытыылары хомуйабыт...";
    
    try {
        const response = await fetch(`${API_URL}/questions/${topicId}`);
        const data = await response.json();
        
        if (data.length > 0) {
            currentGame.questions = data;
            renderQuestion();
        } else {
            alert('Боппуруостар суохтар!');
            showMain();
        }
    } catch (error) {
        console.error(error);
        alert('Сервергэ холбонор кыаллыбата');
        showMain();
    }
}

function renderQuestion() {
    const q = currentGame.questions[currentGame.currentStats];
    const total = currentGame.questions.length;
    
    // Обновляем интерфейс
    document.getElementById('q-counter').textContent = `Ыйытыы ${currentGame.currentStats + 1} / ${total}`;
    document.getElementById('score-counter').textContent = `Счет: ${currentGame.score}`;
    document.getElementById('question-text').textContent = q.question;
    
    // Сбрасываем кнопки
    document.querySelectorAll('.game-buttons .btn').forEach(btn => {
        btn.disabled = false;
        btn.style.opacity = '1';
    });
    
    document.getElementById('feedback').style.display = 'none';
    document.getElementById('next-btn').style.display = 'none';
    document.querySelector('.game-buttons').style.display = 'flex';
}

function handleAnswer(userAnswer) {
    const q = currentGame.questions[currentGame.currentStats];
    const isCorrect = userAnswer === q.correct_answer;
    
    const feedback = document.getElementById('feedback');
    const btns = document.querySelectorAll('.game-buttons .btn');
    
    // Блокируем кнопки
    btns.forEach(btn => btn.disabled = true);
    
    if (isCorrect) {
        currentGame.score++;
        feedback.textContent = `Маладьыас! ✅ ${q.explanation || ''}`;
        feedback.style.backgroundColor = "#d4edda";
        feedback.style.color = "#155724";
    } else {
        feedback.textContent = `Сыыһа! ❌ ${q.explanation || ''}`;
        feedback.style.backgroundColor = "#f8d7da";
        feedback.style.color = "#721c24";
    }
    
    feedback.style.display = 'block';
    document.getElementById('next-btn').style.display = 'inline-block';
}

function nextQuestion() {
    currentGame.currentStats++;
    
    if (currentGame.currentStats < currentGame.questions.length) {
        renderQuestion();
    } else {
        finishGame();
    }
}

// === ОБНОВЛЕННАЯ ЛОГИКА ИГРЫ ===

async function finishGame() {
    showScreen('result-screen');
    const total = currentGame.questions.length;
    const percentage = Math.round((currentGame.score / total) * 100);
    
    // Показываем счет
    document.getElementById('final-score').textContent = `${currentGame.score} / ${total}`;
    
    // Сообщение в зависимости от результата
    let msg = "";
    if (percentage === 100) msg = "Туйгун! 🏆 (Отлично!)";
    else if (percentage >= 50) msg = "Куһаҕана суох! 👍 (Неплохо!)";
    else msg = "Өссө боруобалаа! 💪 (Попробуй еще!)";
    
    document.getElementById('result-message').textContent = msg;
    
    // Сохраняем статистику на сервер (фоном)
    await updateServerStats(currentGame.score, percentage);
}

// Добавьте эту функцию для правильного выхода в меню
function exitToMain() {
    // Сбрасываем текущую игру
    currentGame = {
        questions: [],
        currentStats: 0,
        score: 0,
        topicId: ''
    };
    
    // Возвращаемся на главный экран
    showMain();
}

// === РАБОТА С ПРОФИЛЕМ ===

async function updateServerStats(score, percentage) {
    try {
        // Сначала получаем текущую статистику
        const currentStatsRes = await fetch(`${API_URL}/stats`);
        const currentStats = await currentStatsRes.json();
        
        const newGamesPlayed = (currentStats.games_played || 0) + 1;
        const newCorrectAnswers = (currentStats.correct_answers || 0) + score;
        const currentBest = currentStats.best_score || 0;
        
        // Отправляем обновление
        await fetch(`${API_URL}/stats`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                games_played: newGamesPlayed,
                correct_answers: newCorrectAnswers,
                best_score: Math.max(currentBest, percentage)
            })
        });
        
    } catch (e) {
        console.error("Ошибка обновления статистики", e);
    }
}

async function saveProfile() {
    const username = document.getElementById('username').value.trim();
    const email = document.getElementById('email').value.trim();

    if (!username || !email) {
        showMessage('Толлоруҥ', 'error');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/profile`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ username, email })
        });

        if (response.ok) {
            showMessage('Бигэргэннэ!', 'success');
            localStorage.setItem('username', username);
            localStorage.setItem('email', email);
        } else {
            showMessage('Алҕас таҕыста', 'error');
        }
    } catch (error) {
        showMessage('Сервер арахсан турар', 'error');
    }
}

async function loadUserData() {
    const username = localStorage.getItem('username');
    const email = localStorage.getItem('email');
    if (username) document.getElementById('username').value = username;
    if (email) document.getElementById('email').value = email;

    try {
        const response = await fetch(`${API_URL}/profile`);
        if (response.ok) {
            const data = await response.json();
            if (data.username) {
                document.getElementById('username').value = data.username;
                document.getElementById('email').value = data.email || '';
            }
        }
    } catch (e) {}
}

async function loadStats() {
    try {
        const response = await fetch(`${API_URL}/stats`);
        if (response.ok) {
            const data = await response.json();
            document.getElementById('games-played').textContent = data.games_played || 0;
            document.getElementById('correct-answers').textContent = data.correct_answers || 0;
            document.getElementById('best-score').textContent = (data.best_score || 0) + '%';
        }
    } catch (e) {
        console.error(e);
    }
}

function showMessage(text, type) {
    const el = document.getElementById('profile-message');
    el.textContent = text;
    el.className = `message ${type}`;
    el.style.display = 'block';
    setTimeout(() => el.style.display = 'none', 3000);
}