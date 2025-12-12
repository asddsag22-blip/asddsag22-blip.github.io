import sqlite3
import os
from datetime import datetime

DB_NAME = 'quiz.db'

def get_db_connection():
    """Получить подключение к базе данных"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Инициализация базы данных - создание всех таблиц"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')

    # Таблица статистики пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            games_played INTEGER DEFAULT 0,
            correct_answers INTEGER DEFAULT 0,
            best_score REAL DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Таблица тем/квизов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            icon TEXT,
            created_at TEXT NOT NULL
        )
    ''')

    # Таблица вопросов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id TEXT NOT NULL,
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            explanation TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (topic_id) REFERENCES topics (topic_id)
        )
    ''')

    # Таблица результатов игр
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS game_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            topic_id TEXT NOT NULL,
            score REAL NOT NULL,
            total_questions INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            played_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (topic_id) REFERENCES topics (topic_id)
        )
    ''')

    conn.commit()
    conn.close()
    print("База данных инициализирована успешно!")

def add_topic(topic_id, name, description=None, icon=None):
    """Добавить новую тему/квиз"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO topics (topic_id, name, description, icon, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (topic_id, name, description, icon, datetime.now().isoformat()))
        conn.commit()
        print(f"Тема '{name}' добавлена/обновлена!")
        return True
    except sqlite3.Error as e:
        print(f"Ошибка при добавлении темы: {e}")
        return False
    finally:
        conn.close()

def add_question(topic_id, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation=None):
    """Добавить вопрос к теме"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO questions (topic_id, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (topic_id, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation, datetime.now().isoformat()))
        conn.commit()
        print(f"Вопрос добавлен к теме '{topic_id}'!")
        return True
    except sqlite3.Error as e:
        print(f"Ошибка при добавлении вопроса: {e}")
        return False
    finally:
        conn.close()

def get_topic_questions(topic_id):
    """Получить все вопросы для темы"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM questions WHERE topic_id = ?
    ''', (topic_id,))
    
    questions = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in questions]

def get_all_topics():
    """Получить все темы"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM topics ORDER BY id')
    topics = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in topics]

if __name__ == '__main__':
    init_db()
    print("\nБаза данных готова к работе!")

