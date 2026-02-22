from passlib.context import CryptContext
import sqlite3
import os

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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
            pku_weeks INTEGER DEFAULT 16,
            bjmu_weeks INTEGER DEFAULT 18,
            start_date TEXT DEFAULT '2025-02-17',
            last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 用户账户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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

def create_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 检查用户是否存在
    if cursor.fetchone():
        conn.close()
        return False 
    
    # 加密密码并存储
    hashed_pw = pwd_context.hash(password)
    cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hashed_pw))
    conn.commit()
    conn.close()
    return True

# 验证用户登录
def verify_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return False # 用户不存在
    
    # 验证密码哈希
    return pwd_context.verify(password, row['password_hash'])

def update_user_settings(username, pku_weeks=16, bjmu_weeks=18):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO user_settings (username) VALUES (?)", (username,))
    cursor.execute("""
        UPDATE user_settings 
        SET pku_weeks = ?, bjmu_weeks = ? 
        WHERE username = ?
    """, (pku_weeks, bjmu_weeks, username))
    conn.commit()
    conn.close()

def get_user_settings(username):
    """ 获取用户的学期设置（如总周数） """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT total_weeks FROM user_settings WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def get_courses_by_user(username):
    """查询测试用"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM courses WHERE username = ?", (username,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]