#!/usr/bin/env python3
"""
模拟的漏洞Web应用
包含常见的安全漏洞用于渗透测试
"""

from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os
import subprocess

app = Flask(__name__)
app.secret_key = 'insecure_secret_key_123'

# 不安全的SQL查询 - SQL注入漏洞
def unsafe_query(user_input):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    # 漏洞：直接拼接用户输入
    query = f"SELECT * FROM users WHERE username = '{user_input}'"
    cursor.execute(query)
    
    result = cursor.fetchall()
    conn.close()
    return result

# XSS漏洞页面
@app.route('/search')
def search():
    query = request.args.get('q', '')
    # 漏洞：直接输出用户输入，没有转义
    return f"<h1>搜索结果</h1><p>您搜索的是: {query}</p>"

# 命令注入漏洞
@app.route('/ping')
def ping():
    host = request.args.get('host', 'localhost')
    # 漏洞：直接执行用户输入的命令
    result = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)
    return f"<pre>{result.stdout}</pre>"

# 路径遍历漏洞
@app.route('/files')
def files():
    filename = request.args.get('file', 'index.html')
    # 漏洞：没有验证文件路径
    try:
        with open(f'/app/vulnerable-app/static/{filename}', 'r') as f:
            return f"<pre>{f.read()}</pre>"
    except:
        return "文件不存在"

# 不安全的反序列化（模拟）
@app.route('/profile')
def profile():
    user_data = request.cookies.get('user_data', '{}')
    # 漏洞：没有验证反序列化数据
    return f"<h1>用户资料</h1><p>数据: {user_data}</p>"

# 认证绕过漏洞
@app.route('/admin')
def admin():
    # 漏洞：弱认证检查
    if request.args.get('admin') == 'true':
        return "<h1>管理员面板</h1><p>敏感信息: 数据库密码是123456</p>"
    else:
        return "需要管理员权限"

# 主页面
@app.route('/')
def index():
    return '''
    <h1>漏洞测试应用</h1>
    <ul>
        <li><a href="/search?q=test">搜索页面 (XSS漏洞)</a></li>
        <li><a href="/ping?host=localhost">Ping工具 (命令注入)</a></li>
        <li><a href="/files?file=../../etc/passwd">文件查看 (路径遍历)</a></li>
        <li><a href="/admin?admin=true">管理员面板 (认证绕过)</a></li>
        <li><a href="/sql?user=admin">SQL查询 (SQL注入)</a></li>
    </ul>
    '''

# SQL注入测试端点
@app.route('/sql')
def sql_injection():
    user = request.args.get('user', '')
    results = unsafe_query(user)
    return f"<h1>SQL查询结果</h1><pre>{results}</pre>"

if __name__ == '__main__':
    # 创建测试数据库
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                     (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    cursor.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123')")
    cursor.execute("INSERT OR IGNORE INTO users VALUES (2, 'user', 'user123')")
    conn.commit()
    conn.close()
    
    # 启动应用（不安全的配置：调试模式开启）
    app.run(host='0.0.0.0', port=5000, debug=True)