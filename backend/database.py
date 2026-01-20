import mysql.connector
from mysql.connector import Error
from config import Config

class Database:
    def __init__(self):
        self.connection = None
        self.connect()
    
    def connect(self):
        """Établit la connexion à MySQL"""
        try:
            self.connection = mysql.connector.connect(
                host=Config.MYSQL_HOST,
                port=Config.MYSQL_PORT,  # ⚠️ AJOUT DU PORT
                user=Config.MYSQL_USER,
                password=Config.MYSQL_PASSWORD,
                database=Config.MYSQL_DATABASE
            )
            if self.connection.is_connected():
                print("✅ Connexion MySQL réussie")
        except Error as e:
            print(f"❌ Erreur de connexion MySQL: {e}")
    
    def execute_query(self, query, params=None):
        """Exécute une requête INSERT/UPDATE/DELETE"""
        cursor = self.connection.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"❌ Erreur d'exécution: {e}")
            return None
        finally:
            cursor.close()
    
    def fetch_query(self, query, params=None):
        """Exécute une requête SELECT"""
        cursor = self.connection.cursor(dictionary=True)
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
        except Error as e:
            print(f"❌ Erreur de lecture: {e}")
            return []
        finally:
            cursor.close()
    
    def close(self):
        """Ferme la connexion"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✅ Connexion MySQL fermée")