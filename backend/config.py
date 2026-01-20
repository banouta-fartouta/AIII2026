import os

class Config:
    # Configuration MySQL XAMPP
    MYSQL_HOST = 'localhost'
    MYSQL_PORT = 3307  # ⚠️ TON PORT EST 3307!
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''  # ⚠️ Par défaut XAMPP n'a PAS de mot de passe
    MYSQL_DATABASE = 'job_assistant_db'
    
    # Configuration Ollama
    OLLAMA_API_URL = 'http://localhost:11434/api/generate'
    OLLAMA_MODEL = 'llama3.2:1b'
    
    # Configuration Flask
    SECRET_KEY = 'ton-secret-key-random-12345'
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max