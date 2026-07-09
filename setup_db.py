import pymysql
from config import Config

def setup_database():
    # Connect without specifying a database first
    try:
        conn = pymysql.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            port=Config.MYSQL_PORT,
            autocommit=True
        )
        cursor = conn.cursor()
        
        print("Connected to MySQL successfully.")

        # 1. Create Database
        cursor.execute("CREATE DATABASE IF NOT EXISTS cookie_security")
        cursor.execute("USE cookie_security")
        print("Database 'cookie_security' ready.")

        # 2. Create Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role ENUM('admin', 'user') DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("Table 'users' ready.")

        # 3. Create Policies Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS policies (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                enforce_secure BOOLEAN DEFAULT TRUE,
                enforce_httponly BOOLEAN DEFAULT TRUE,
                enforce_samesite BOOLEAN DEFAULT TRUE,
                preferred_samesite VARCHAR(20) DEFAULT 'Strict',
                is_active BOOLEAN DEFAULT TRUE,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        print("Table 'policies' ready.")

        # 4. Create Vulnerabilities Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vulnerabilities (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                domain VARCHAR(255) NOT NULL,
                cookie_name VARCHAR(255) NOT NULL,
                issues TEXT NOT NULL,
                severity ENUM('HIGH', 'MEDIUM', 'LOW') NOT NULL,
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            )
        """)
        print("Table 'vulnerabilities' ready.")

        # 5. Create Logs Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                action VARCHAR(255) NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            )
        """)
        print("Table 'logs' ready.")

        # 6. Insert Seed Data
        cursor.execute("INSERT IGNORE INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
        cursor.execute("INSERT IGNORE INTO users (username, password, role) VALUES ('user', 'user123', 'user')")
        
        cursor.execute("SELECT COUNT(*) FROM policies")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO policies (name, enforce_secure, enforce_httponly, enforce_samesite, preferred_samesite) 
                VALUES ('Global Security Standard', TRUE, TRUE, TRUE, 'Strict')
            """)
        
        print("Seed data inserted.")
        print("\nDatabase setup completed successfully!")

    except Exception as e:
        print(f"Error during database setup: {e}")
    finally:
        if 'conn' in locals() and conn.open:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    setup_database()
