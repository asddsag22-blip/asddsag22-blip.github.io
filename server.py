from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
from database import get_db_connection, init_db
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Разрешаем запросы с любого источника

# Инициализация базы данных при запуске
init_db()

@app.route('/api/profile', methods=['GET'])
def get_profile():
    """Получить данные профиля"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Получаем последнего пользователя (для простоты, можно улучшить с авторизацией)
        cursor.execute('SELECT * FROM users ORDER BY id DESC LIMIT 1')
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return jsonify({
                'username': user['username'],
                'email': user['email']
            }), 200
        else:
            return jsonify({}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/profile', methods=['POST'])
def save_profile():
    """Сохранить данные профиля"""
    try:
        user_data = request.json
        username = user_data.get('username')
        email = user_data.get('email')

        if not username or not email:
            return jsonify({'error': 'Имя пользователя и email обязательны'}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Проверяем, существует ли пользователь
            cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
            existing = cursor.fetchone()
            
            if existing:
                # Обновляем существующего пользователя
                cursor.execute('''
                    UPDATE users SET username = ?, email = ? WHERE id = ?
                ''', (username, email, existing['id']))
                user_id = existing['id']
            else:
                # Создаём нового пользователя
                cursor.execute('''
                    INSERT INTO users (username, email, created_at)
                    VALUES (?, ?, ?)
                ''', (username, email, datetime.now().isoformat()))
                user_id = cursor.lastrowid
                
                # Создаём запись статистики для нового пользователя
                cursor.execute('''
                    INSERT INTO user_stats (user_id, games_played, correct_answers, best_score)
                    VALUES (?, 0, 0, 0)
                ''', (user_id,))
            
            conn.commit()
            conn.close()
            
            return jsonify({
                'message': 'Данные успешно сохранены',
                'profile': {'username': username, 'email': email}
            }), 200
        except sqlite3.IntegrityError as e:
            conn.close()
            return jsonify({'error': 'Пользователь с таким именем или email уже существует'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Получить статистику пользователя"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Получаем статистику последнего пользователя
        cursor.execute('''
            SELECT us.games_played, us.correct_answers, us.best_score
            FROM user_stats us
            JOIN users u ON us.user_id = u.id
            ORDER BY u.id DESC LIMIT 1
        ''')
        stats = cursor.fetchone()
        conn.close()
        
        if stats:
            return jsonify({
                'games_played': stats['games_played'] or 0,
                'correct_answers': stats['correct_answers'] or 0,
                'best_score': stats['best_score'] or 0
            }), 200
        else:
            return jsonify({
                'games_played': 0,
                'correct_answers': 0,
                'best_score': 0
            }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['POST'])
def update_stats():
    """Обновить статистику пользователя"""
    try:
        stats_data = request.json
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Получаем ID последнего пользователя
        cursor.execute('SELECT id FROM users ORDER BY id DESC LIMIT 1')
        user = cursor.fetchone()
        
        if not user:
            conn.close()
            return jsonify({'error': 'Пользователь не найден'}), 404
        
        user_id = user['id']
        
        # Получаем текущую статистику
        cursor.execute('SELECT * FROM user_stats WHERE user_id = ?', (user_id,))
        current_stats = cursor.fetchone()
        
        if current_stats:
            # Обновляем существующую статистику
            games_played = stats_data.get('games_played', current_stats['games_played'])
            correct_answers = stats_data.get('correct_answers', current_stats['correct_answers'])
            best_score = max(
                current_stats['best_score'] or 0,
                stats_data.get('best_score', 0)
            )
            
            cursor.execute('''
                UPDATE user_stats
                SET games_played = ?, correct_answers = ?, best_score = ?
                WHERE user_id = ?
            ''', (games_played, correct_answers, best_score, user_id))
        else:
            # Создаём новую запись статистики
            cursor.execute('''
                INSERT INTO user_stats (user_id, games_played, correct_answers, best_score)
                VALUES (?, ?, ?, ?)
            ''', (
                user_id,
                stats_data.get('games_played', 0),
                stats_data.get('correct_answers', 0),
                stats_data.get('best_score', 0)
            ))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Статистика обновлена',
            'stats': {
                'games_played': stats_data.get('games_played', 0),
                'correct_answers': stats_data.get('correct_answers', 0),
                'best_score': stats_data.get('best_score', 0)
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/topics', methods=['GET'])
def get_topics():
    """Получить все темы"""
    try:
        from database import get_all_topics
        topics = get_all_topics()
        return jsonify(topics), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/questions/<topic_id>', methods=['GET'])
def get_questions(topic_id):
    """Получить вопросы для темы"""
    try:
        from database import get_topic_questions
        questions = get_topic_questions(topic_id)
        
        # Преобразуем в удобный формат для фронтенда
        formatted_questions = []
        for q in questions:
            formatted_questions.append({
                'id': q['id'],
                'question': q['question_text'],
                'options': {
                    'A': q['option_a'],
                    'B': q['option_b'],
                    'C': q['option_c'],
                    'D': q['option_d']
                },
                'correct_answer': q['correct_answer'],
                'explanation': q['explanation']
            })
        
        return jsonify(formatted_questions), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Проверка работоспособности сервера"""
    return jsonify({'status': 'ok', 'message': 'Сервер работает'}), 200

if __name__ == '__main__':
    print('=' * 50)
    print('Сервер квиз-игры "Кругосветное путешествие"')
    print('=' * 50)
    print('Сервер запущен на http://localhost:5000')
    print('API endpoints:')
    print('  GET  /api/profile - получить профиль')
    print('  POST /api/profile - сохранить профиль')
    print('  GET  /api/stats   - получить статистику')
    print('  POST /api/stats   - обновить статистику')
    print('  GET  /api/topics  - получить все темы')
    print('  GET  /api/questions/<topic_id> - получить вопросы темы')
    print('=' * 50)
    app.run(debug=True, port=5000)
