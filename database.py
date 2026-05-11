import mysql.connector
import random
import string
import config
from datetime import datetime

def get_connection(use_db=True):
    try:
        if use_db:
            return mysql.connector.connect(
                host=config.DB_HOST,
                user=config.DB_USER,
                password=config.DB_PASSWORD,
                database=config.DB_NAME
            )
        return mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD
        )
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

def initialize_database():
    conn = get_connection(use_db=False)
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
        cursor.execute(f"USE {config.DB_NAME}")
        
        # Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role ENUM('Admin', 'User') NOT NULL
            )
        """)
        
        # Insert default Admin
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'Admin')")
        
        # Trains Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trains (
                train_no VARCHAR(10) PRIMARY KEY,
                train_name VARCHAR(100) NOT NULL,
                source VARCHAR(50) NOT NULL,
                destination VARCHAR(50) NOT NULL,
                date DATE NOT NULL,
                total_seats INT NOT NULL,
                available_seats INT NOT NULL,
                fare DECIMAL(10,2) DEFAULT 500.00
            )
        """)
        
        # Ensure fare column exists (for existing tables)
        try:
            cursor.execute("ALTER TABLE trains ADD COLUMN fare DECIMAL(10,2) DEFAULT 500.00")
        except:
            pass # Column already exists
        
        # Reservations Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                pnr VARCHAR(10) PRIMARY KEY,
                user_id INT NOT NULL,
                train_no VARCHAR(10) NOT NULL,
                passenger_name VARCHAR(100) NOT NULL,
                age INT NOT NULL,
                gender VARCHAR(10) NOT NULL,
                status VARCHAR(20) DEFAULT 'Pending Payment',
                booking_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (train_no) REFERENCES trains(train_no)
            )
        """)
        
        # Ensure booking_time column exists (for existing tables)
        try:
            cursor.execute("ALTER TABLE reservations ADD COLUMN booking_time DATETIME DEFAULT CURRENT_TIMESTAMP")
        except:
            pass # Column already exists
        
        # Payment Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payment (
                payment_id INT AUTO_INCREMENT PRIMARY KEY,
                pnr_number VARCHAR(10) NOT NULL,
                passenger_name VARCHAR(100) NOT NULL,
                train_number VARCHAR(10) NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                payment_status VARCHAR(20) NOT NULL,
                payment_method VARCHAR(50),
                payment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                transaction_id VARCHAR(100)
            )
        """)
        
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error initializing DB: {err}")
        return False
    finally:
        cursor.close()
        conn.close()

def authenticate(username, password):
    conn = get_connection()
    if not conn: return None
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, role FROM users WHERE username = %s AND password = %s", (username, password))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

def register_user(username, password, role='User'):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, password, role))
        conn.commit()
        return True
    except: return False
    finally:
        cursor.close()
        conn.close()

def add_train(train_no, train_name, source, destination, date, total_seats, fare=500):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO trains (train_no, train_name, source, destination, date, total_seats, available_seats, fare) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (train_no, train_name, source, destination, date, total_seats, total_seats, fare))
        conn.commit()
        return True
    except: return False
    finally:
        cursor.close()
        conn.close()

def delete_train(train_no):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM trains WHERE train_no=%s", (train_no,))
        conn.commit()
        return True
    except: return False
    finally:
        cursor.close()
        conn.close()

def get_all_trains():
    conn = get_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM trains")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def search_trains(source, destination, date):
    conn = get_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM trains WHERE source=%s AND destination=%s AND date=%s", (source, destination, date))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def generate_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def create_pending_booking(user_id, train_no, passenger_name, age, gender):
    conn = get_connection()
    if not conn: return None, "Connection failed."
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT available_seats, fare FROM trains WHERE train_no=%s", (train_no,))
        res = cursor.fetchone()
        if not res or res[0] <= 0: return None, "No seats available."
        fare = res[1]
        pnr = generate_pnr()
        cursor.execute("""
            INSERT INTO reservations (pnr, user_id, train_no, passenger_name, age, gender, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'Pending Payment')
        """, (pnr, user_id, train_no, passenger_name, age, gender))
        conn.commit()
        return {"pnr": pnr, "fare": fare}, "Booking initiated."
    except Exception as e:
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def confirm_payment(pnr, amount, method, trans_id, status="Success"):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT passenger_name, train_no FROM reservations WHERE pnr=%s", (pnr,))
        res = cursor.fetchone()
        if not res: return False
        name, train_no = res
        cursor.execute("""
            INSERT INTO payment (pnr_number, passenger_name, train_number, amount, payment_status, payment_method, transaction_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (pnr, name, train_no, amount, status, method, trans_id))
        if status == "Success":
            cursor.execute("UPDATE reservations SET status='Confirmed' WHERE pnr=%s", (pnr,))
            cursor.execute("UPDATE trains SET available_seats = available_seats - 1 WHERE train_no=%s", (train_no,))
        else:
            cursor.execute("UPDATE reservations SET status='Failed' WHERE pnr=%s", (pnr,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Payment Confirm Error: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def get_booking_history(user_id):
    conn = get_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT r.*, t.train_name, t.source, t.destination, t.date, p.amount, p.payment_status, p.transaction_id
            FROM reservations r
            JOIN trains t ON r.train_no = t.train_no
            LEFT JOIN payment p ON r.pnr = p.pnr_number
            WHERE r.user_id=%s
            ORDER BY r.booking_time DESC
        """, (user_id,))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def get_all_reservations():
    conn = get_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT r.pnr, u.username, r.train_no, t.train_name, t.date, 
                   r.passenger_name, r.status, r.booking_time
            FROM reservations r
            JOIN trains t ON r.train_no = t.train_no
            JOIN users u ON r.user_id = u.id
            ORDER BY r.booking_time DESC
        """)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def delete_reservation(pnr):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        # First check status to see if we should restore seats
        cursor.execute("SELECT status, train_no FROM reservations WHERE pnr=%s", (pnr,))
        res = cursor.fetchone()
        if res:
            status, t_no = res
            if status == 'Confirmed':
                cursor.execute("UPDATE trains SET available_seats = available_seats + 1 WHERE train_no=%s", (t_no,))
        
        # Delete from payment first (manual cascade)
        cursor.execute("DELETE FROM payment WHERE pnr_number=%s", (pnr,))
        # Delete from reservations
        cursor.execute("DELETE FROM reservations WHERE pnr=%s", (pnr,))
        conn.commit()
        return True
    except:
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def cancel_reservation(pnr):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        # Check if already cancelled
        cursor.execute("SELECT status, train_no FROM reservations WHERE pnr=%s", (pnr,))
        res = cursor.fetchone()
        if not res: return False
        
        status, t_no = res
        if status == 'Cancelled':
            return False, "Already cancelled."
            
        # Update status to Cancelled
        cursor.execute("UPDATE reservations SET status='Cancelled' WHERE pnr=%s", (pnr,))
        
        # Restore seat if it was confirmed
        if status == 'Confirmed':
            cursor.execute("UPDATE trains SET available_seats = available_seats + 1 WHERE train_no=%s", (t_no,))
            
        conn.commit()
        return True, "Ticket cancelled successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()

def get_locations():
    conn = get_connection()
    if not conn: return [], []
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT DISTINCT source FROM trains")
        sources = [row[0] for row in cursor.fetchall()]
        cursor.execute("SELECT DISTINCT destination FROM trains")
        dests = [row[0] for row in cursor.fetchall()]
        return sources, dests
    finally:
        cursor.close()
        conn.close()
