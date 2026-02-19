import sqlite3
import os

DB_FILE = "courses.db"

def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """ 初始化数据库表 """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 创建课程表和用户设置表
    # source 用于区分本部、医学部与手动添加的课
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            name TEXT NOT NULL,
            day INTEGER NOT NULL,
            period INTEGER NOT NULL,
            location TEXT,
            weeks TEXT,
            exam_time TEXT,
            source TEXT DEFAULT 'PKU'
        )
        ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_settings (
            username TEXT PRIMARY KEY,
            total_weeks INTEGER DEFAULT 16,
            start_date TEXT DEFAULT '2025-02-17',
            last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_username ON courses (username)')
    conn.commit()
    conn.close()
    
def save_courses(username, course_list, source="PKU"):
    """
    保存课程数据 (覆盖更新模式)
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM courses WHERE username = ? AND source = ?", (username, source))
    insert_sql = '''
        INSERT INTO courses (username, name, day, period, location, weeks, exam_time, source)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        '''
    data_to_insert = []
    for c in course_list:
        data_to_insert.append((
            username,
            c['name'],
            c['day'],
            int(c['period']), # 确保是数字
            c.get('location', ''),
            c.get('weeks', ''),
            c.get('exam_time', ''),
            source
        ))
    cursor.executemany(insert_sql, data_to_insert)
    conn.commit()
    
def update_user_settings(username, total_weeks=None):
    """更新用户的学期设置"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("INSERT OR IGNORE INTO user_settings (username) VALUES (?)", (username,))
    if total_weeks:
        cursor.execute("UPDATE user_settings SET total_weeks = ? WHERE username = ?", (total_weeks, username))
    conn.commit()
    conn.close()
    
def get_courses_by_user(username):
    """查询测试用"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses WHERE username = ?", (username,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]