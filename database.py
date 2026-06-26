import sqlite3
import os
import json
from datetime import datetime, timedelta

DB_NAME = "health_tracker.db"

def get_connection(db_path=DB_NAME):
    return sqlite3.connect(db_path)

def init_db(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    
    # 1. Weekly Metrics Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weekly_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE UNIQUE NOT NULL,
        mass_kg REAL NOT NULL,
        height_cm REAL NOT NULL,
        waist_cm REAL NOT NULL,
        new_oxford_bmi REAL NOT NULL,
        whtr REAL NOT NULL
    )
    """)
    
    # 2. Sleep Logs Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sleep_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE UNIQUE NOT NULL,
        sleep_time TEXT NOT NULL,
        wake_time TEXT NOT NULL,
        duration_hours REAL NOT NULL
    )
    """)
    
    # --- Check and Migrate Exercise Logs Tables ---
    
    # 3. Yoga Logs Table (Migrate if columns don't match restructuring)
    cursor.execute("PRAGMA table_info(yoga_logs)")
    yoga_cols = [col[1] for col in cursor.fetchall()]
    if yoga_cols and "yoga_namaskar_mins" in yoga_cols:
        cursor.execute("DROP TABLE yoga_logs")
        
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS yoga_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE NOT NULL,
        session_time TEXT NOT NULL,
        yoga_group TEXT NOT NULL,
        exercise_name TEXT NOT NULL,
        duration_mins REAL NOT NULL,
        feeling TEXT,
        comments TEXT
    )
    """)
    
    # 4. Calisthenics Exercises (Reference Catalog)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calisthenics_exercises (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        muscle_group TEXT NOT NULL,
        exercise_name TEXT UNIQUE NOT NULL,
        image_path TEXT
    )
    """)
    
    # 5. Calisthenics Logs Table (Migrate if session_time is missing)
    cursor.execute("PRAGMA table_info(calisthenics_logs)")
    cal_cols = [col[1] for col in cursor.fetchall()]
    if cal_cols and "session_time" not in cal_cols:
        cursor.execute("DROP TABLE calisthenics_logs")
        
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calisthenics_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE NOT NULL,
        session_time TEXT NOT NULL,
        exercise_id INTEGER NOT NULL,
        sets INTEGER NOT NULL DEFAULT 0,
        reps INTEGER NOT NULL DEFAULT 0,
        feeling TEXT,
        comments TEXT,
        FOREIGN KEY (exercise_id) REFERENCES calisthenics_exercises(id)
    )
    """)
    
    # 6. Cardio Logs Table (Migrate if session_time is missing)
    cursor.execute("PRAGMA table_info(cardio_logs)")
    cardio_cols = [col[1] for col in cursor.fetchall()]
    if cardio_cols and "session_time" not in cardio_cols:
        cursor.execute("DROP TABLE cardio_logs")
        
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cardio_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE NOT NULL,
        session_time TEXT NOT NULL,
        activity_type TEXT NOT NULL,
        distance_km REAL NOT NULL,
        duration_mins REAL NOT NULL,
        pace_min_km REAL NOT NULL,
        feeling TEXT,
        comments TEXT
    )
    """)
    
    # 7. Weight Training Logs Table (Migrate if session_time is missing)
    cursor.execute("PRAGMA table_info(weight_training_logs)")
    weight_cols = [col[1] for col in cursor.fetchall()]
    if weight_cols and "session_time" not in weight_cols:
        cursor.execute("DROP TABLE weight_training_logs")
        
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weight_training_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date DATE NOT NULL,
        session_time TEXT NOT NULL,
        exercise_name TEXT NOT NULL,
        weight_kg REAL NOT NULL,
        reps INTEGER NOT NULL,
        sets INTEGER NOT NULL,
        feeling TEXT,
        comments TEXT
    )
    """)
    
    # Pre-populate Calisthenics Exercises if table is empty
    cursor.execute("SELECT COUNT(*) FROM calisthenics_exercises")
    if cursor.fetchone()[0] == 0:
        exercises = [
            # Chest
            ("Chest", "Push-ups", "assets/push_ups.png"),
            ("Chest", "Archer push-ups", "assets/archer_push_ups.png"),
            ("Chest", "Declined push-ups", "assets/declined_push_ups.png"),
            ("Chest", "Inclined push-ups", "assets/inclined_push_ups.png"),
            # Triceps
            ("Triceps", "Diamond push-ups", "assets/diamond_push_ups.png"),
            ("Triceps", "Skull crushers", "assets/skull_crushers.png"),
            ("Triceps", "Tricep extensions", "assets/tricep_extensions.png"),
            ("Triceps", "Tricep dips", "assets/tricep_dips.png"),
            # Shoulder
            ("Shoulder", "Pike push-ups", "assets/pike_push_ups.png"),
            ("Shoulder", "Hand stand push-ups", "assets/hand_stand_push_ups.png"),
            # Abs
            ("Abs", "Crunches", "assets/crunches.png"),
            ("Abs", "L-sits", "assets/l_sits.png"),
            ("Abs", "V-ups", "assets/v_ups.png"),
            # Back
            ("Back", "Towel bicep curls", "assets/towel_bicep_curls.png"),
            ("Back", "Reverse grip push-ups", "assets/reverse_grip_push_ups.png"),
            ("Back", "Chin ups", "assets/chin_ups.png"),
            # Legs
            ("Legs", "Explosive Squats", "assets/explosive_squats.png"),
            ("Legs", "Pistol Squats", "assets/pistol_squats.png"),
            # Forearm
            ("Forearm", "Fingertip Holds", "assets/fingertip_holds.png"),
        ]
        cursor.executemany("""
        INSERT INTO calisthenics_exercises (muscle_group, exercise_name, image_path)
        VALUES (?, ?, ?)
        """, exercises)
    
    conn.commit()
    conn.close()

# Calculations
def calculate_new_oxford_bmi(mass_kg, height_cm):
    height_m = height_cm / 100.0
    if height_m <= 0:
        return 0.0
    return (1.3 * mass_kg) / (height_m ** 2.5)

def calculate_whtr(waist_cm, height_cm):
    if height_cm <= 0:
        return 0.0
    return waist_cm / height_cm

def calculate_sleep_duration(sleep_time_str, wake_time_str):
    fmt = "%H:%M"
    try:
        sleep_dt = datetime.strptime(sleep_time_str, fmt)
        wake_dt = datetime.strptime(wake_time_str, fmt)
        if wake_dt <= sleep_dt:
            wake_dt += timedelta(days=1)
        diff = wake_dt - sleep_dt
        return round(diff.total_seconds() / 3600.0, 2)
    except Exception as e:
        print(f"Error calculating sleep duration: {e}")
        return 0.0

# Database Access Helpers

def save_weekly_metrics(date_str, mass_kg, height_cm, waist_cm, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    new_oxford_bmi = calculate_new_oxford_bmi(mass_kg, height_cm)
    whtr = calculate_whtr(waist_cm, height_cm)
    
    try:
        cursor.execute("""
        INSERT INTO weekly_metrics (date, mass_kg, height_cm, waist_cm, new_oxford_bmi, whtr)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(date) DO UPDATE SET
            mass_kg=excluded.mass_kg,
            height_cm=excluded.height_cm,
            waist_cm=excluded.waist_cm,
            new_oxford_bmi=excluded.new_oxford_bmi,
            whtr=excluded.whtr
        """, (date_str, mass_kg, height_cm, waist_cm, new_oxford_bmi, whtr))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in save_weekly_metrics: {e}")
        success = False
    finally:
        conn.close()
    return success

def save_sleep_log(date_str, sleep_time_str, wake_time_str, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    duration_hours = calculate_sleep_duration(sleep_time_str, wake_time_str)
    
    try:
        cursor.execute("""
        INSERT INTO sleep_logs (date, sleep_time, wake_time, duration_hours)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(date) DO UPDATE SET
            sleep_time=excluded.sleep_time,
            wake_time=excluded.wake_time,
            duration_hours=excluded.duration_hours
        """, (date_str, sleep_time_str, wake_time_str, duration_hours))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in save_sleep_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def save_yoga_log(date_str, session_time, yoga_group, exercise_name, duration_mins, feeling_tags, comments, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    feeling_str = json.dumps(feeling_tags)
    try:
        # Allow multiple sessions per day. Keep (date, session_time, exercise_name) unique or insert.
        cursor.execute("""
        SELECT id FROM yoga_logs 
        WHERE date = ? AND session_time = ? AND exercise_name = ?
        """, (date_str, session_time, exercise_name))
        row = cursor.fetchone()
        
        if row:
            cursor.execute("""
            UPDATE yoga_logs
            SET yoga_group = ?, duration_mins = ?, feeling = ?, comments = ?
            WHERE id = ?
            """, (yoga_group, duration_mins, feeling_str, comments, row[0]))
        else:
            cursor.execute("""
            INSERT INTO yoga_logs (date, session_time, yoga_group, exercise_name, duration_mins, feeling, comments)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (date_str, session_time, yoga_group, exercise_name, duration_mins, feeling_str, comments))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in save_yoga_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def delete_yoga_log(log_id, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM yoga_logs WHERE id = ?", (log_id,))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in delete_yoga_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def save_calisthenics_log(date_str, session_time, exercise_id, sets, reps, feeling_tags, comments, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    feeling_str = json.dumps(feeling_tags)
    try:
        cursor.execute("""
        SELECT id FROM calisthenics_logs 
        WHERE date = ? AND session_time = ? AND exercise_id = ?
        """, (date_str, session_time, exercise_id))
        row = cursor.fetchone()
        
        if row:
            cursor.execute("""
            UPDATE calisthenics_logs
            SET sets = ?, reps = ?, feeling = ?, comments = ?
            WHERE id = ?
            """, (sets, reps, feeling_str, comments, row[0]))
        else:
            cursor.execute("""
            INSERT INTO calisthenics_logs (date, session_time, exercise_id, sets, reps, feeling, comments)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (date_str, session_time, exercise_id, sets, reps, feeling_str, comments))
            
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in save_calisthenics_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def delete_calisthenics_log(log_id, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM calisthenics_logs WHERE id = ?", (log_id,))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in delete_calisthenics_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def save_cardio_log(date_str, session_time, activity_type, distance_km, duration_mins, feeling_tags, comments, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    feeling_str = json.dumps(feeling_tags)
    
    if distance_km > 0:
        pace = round(duration_mins / distance_km, 2)
    else:
        pace = 0.0
        
    try:
        cursor.execute("""
        INSERT INTO cardio_logs (date, session_time, activity_type, distance_km, duration_mins, pace_min_km, feeling, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (date_str, session_time, activity_type, distance_km, duration_mins, pace, feeling_str, comments))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in save_cardio_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def delete_cardio_log(log_id, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM cardio_logs WHERE id = ?", (log_id,))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in delete_cardio_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def save_weight_training_log(date_str, session_time, exercise_name, weight_kg, reps, sets, feeling_tags, comments, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    feeling_str = json.dumps(feeling_tags)
    try:
        cursor.execute("""
        INSERT INTO weight_training_logs (date, session_time, exercise_name, weight_kg, reps, sets, feeling, comments)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (date_str, session_time, exercise_name, weight_kg, reps, sets, feeling_str, comments))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in save_weight_training_log: {e}")
        success = False
    finally:
        conn.close()
    return success

def delete_weight_training_log(log_id, db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM weight_training_logs WHERE id = ?", (log_id,))
        conn.commit()
        success = True
    except sqlite3.Error as e:
        print(f"Database error in delete_weight_training_log: {e}")
        success = False
    finally:
        conn.close()
    return success

# Retrieval functions

def get_weekly_metrics(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT date, mass_kg, height_cm, waist_cm, new_oxford_bmi, whtr FROM weekly_metrics ORDER BY date ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_sleep_logs(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT date, sleep_time, wake_time, duration_hours FROM sleep_logs ORDER BY date ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_yoga_logs(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, date, session_time, yoga_group, exercise_name, duration_mins, feeling, comments FROM yoga_logs ORDER BY date DESC, session_time DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_calisthenics_exercises(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, muscle_group, exercise_name, image_path FROM calisthenics_exercises ORDER BY muscle_group, exercise_name")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_calisthenics_logs(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT cl.id, cl.date, cl.session_time, ce.muscle_group, ce.exercise_name, cl.sets, cl.reps, ce.image_path, cl.feeling, cl.comments
        FROM calisthenics_logs cl
        JOIN calisthenics_exercises ce ON cl.exercise_id = ce.id
        ORDER BY cl.date DESC, cl.session_time DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_cardio_logs(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, date, session_time, activity_type, distance_km, duration_mins, pace_min_km, feeling, comments FROM cardio_logs ORDER BY date DESC, session_time DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_weight_training_logs(db_path=DB_NAME):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, date, session_time, exercise_name, weight_kg, reps, sets, feeling, comments FROM weight_training_logs ORDER BY date DESC, session_time DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows
