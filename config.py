import os
import pymysql

class Config:
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY') or 'dev-key-12345'
    
    # DB settings for MySQL
    MYSQL_HOST = os.getenv('MYSQL_HOST') or 'localhost'
    MYSQL_USER = os.getenv('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD') or ''
    MYSQL_DATABASE = os.getenv('MYSQL_DATABASE') or 'cookie_security'
    MYSQL_PORT = int(os.getenv('MYSQL_PORT') or 3306)

class Database(object):
    def __init__(self):
        self.params = {
            "host": Config.MYSQL_HOST,
            "user": Config.MYSQL_USER,
            "password": Config.MYSQL_PASSWORD,
            "db": Config.MYSQL_DATABASE,
            "port": Config.MYSQL_PORT,
            "cursorclass": pymysql.cursors.DictCursor,
            "autocommit": True
        }

    def connect(self):
        """ Connect to the MySQL database """
        try:
            return pymysql.connect(**self.params)
        except Exception as error:
            raise error

    def execute(self, query, params=None):
        """ Execute Update/Delete/Insert request """
        conn = None
        cursor = None
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            return cursor.lastrowid
        except Exception as error:
            raise error
        finally:
            if cursor: cursor.close()
            if conn: conn.close()

    def executeAndReturnId(self, query, params=None):
        return self.execute(query, params)

    def fetchone(self, query, params=None):
        conn = None
        cursor = None
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchone()
        except Exception as error:
            raise error
        finally:
            if cursor: cursor.close()
            if conn: conn.close()

    def fetchall(self, query, params=None):
        conn = None
        cursor = None
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Exception as error:
            raise error
        finally:
            if cursor: cursor.close()
            if conn: conn.close()