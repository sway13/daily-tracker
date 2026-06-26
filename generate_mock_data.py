import sqlite3
import random
import json
from datetime import datetime, timedelta

# Import database module from current folder
import database as db

# Initialize database to make sure tables exist and are migrated
db.init_db()

def generate_mock_data():
    print("Starting 30-day mock data generation for Sprint 2...")
    
    # Connect directly to drop existing logs for a clean seed
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM weekly_metrics")
    cursor.execute("DELETE FROM sleep_logs")
    cursor.execute("DELETE FROM yoga_logs")
    cursor.execute("DELETE FROM calisthenics_logs")
    cursor.execute("DELETE FROM cardio_logs")
    cursor.execute("DELETE FROM weight_training_logs")
    conn.commit()
    conn.close()
    
    today = datetime.today()
    
    # 1. Seed Weekly Metrics (5 entries, weekly)
    for i in range(5):
        log_date = today - timedelta(days=(4-i)*7)
        date_str = log_date.strftime("%Y-%m-%d")
        mass = 78.0 - (i * 0.8) + random.uniform(-0.3, 0.3)
        height = 178.0
        waist = 85.0 - (i * 0.9) + random.uniform(-0.2, 0.2)
        db.save_weekly_metrics(date_str, round(mass, 1), height, round(waist, 1))
    print("- Seeded weekly metrics.")

    # 2. Seed Sleep Logs (30 entries, daily)
    sleep_times = ["22:00", "22:15", "22:30", "22:45", "23:00", "23:15", "23:30"]
    wake_times = ["06:00", "06:15", "06:30", "06:45", "07:00", "07:15", "07:30"]
    for i in range(30):
        log_date = today - timedelta(days=i)
        date_str = log_date.strftime("%Y-%m-%d")
        sleep_t = random.choice(sleep_times)
        wake_t = random.choice(wake_times)
        db.save_sleep_log(date_str, sleep_t, wake_t)
    print("- Seeded 30 days of sleep logs.")

    # 3. Seed Yoga Logs (30 days, multiple sessions per day, redesigned yoga taxonomy)
    # Mapping: Upa Yoga -> Yoga Namaskar; Hatha Yoga -> Surya Namaskar; Kriya Yoga -> Shambhavi Mahamudra.
    yoga_mapping = [
        ("Upa Yoga", "Yoga Namaskar", 10),
        ("Hatha Yoga", "Surya Namaskar", 15),
        ("Kriya Yoga", "Shambhavi Mahamudra", 21)
    ]
    feelings_pool = ["Energetic", "Revitalized", "Sluggish", "Calm", "Centered", "Restless", "Strong", "Loose", "Sore", "Heavy", "Accomplished", "Motivated"]
    comments_pool = [
        "Felt solid throughout.",
        "A bit stiff in the beginning, got better.",
        "Mind was drifting, but kept focus.",
        "Incredible focus and breath control today.",
        "Done early in the morning.",
        "Evening relaxation session."
    ]
    
    for i in range(30):
        log_date = today - timedelta(days=i)
        date_str = log_date.strftime("%Y-%m-%d")
        
        # Morning session: Kriya & Upa Yoga
        if random.random() > 0.15: # 85% probability
            feelings = random.sample(feelings_pool, k=random.randint(1, 3))
            comment = random.choice(comments_pool)
            db.save_yoga_log(date_str, "Morning", "Kriya Yoga", "Shambhavi Mahamudra", 21.0, feelings, comment)
            
        if random.random() > 0.4: # 60% probability
            feelings = random.sample(feelings_pool, k=random.randint(1, 2))
            comment = "Morning daily stretch."
            db.save_yoga_log(date_str, "Morning", "Upa Yoga", "Yoga Namaskar", 10.0, feelings, comment)
            
        # Evening session: Hatha Yoga
        if random.random() > 0.5: # 50% probability
            feelings = random.sample(feelings_pool, k=random.randint(1, 3))
            comment = "Post-work wind down."
            db.save_yoga_log(date_str, "Evening", "Hatha Yoga", "Surya Namaskar", 15.0, feelings, comment)
            
    print("- Seeded 30 days of yoga logs (multiple sessions, new taxonomy).")

    # 4. Seed Calisthenics Logs (Alternate days, morning or evening session)
    exercises = db.get_calisthenics_exercises()
    for i in range(30):
        if i % 2 == 0: # every 2 days
            log_date = today - timedelta(days=i)
            date_str = log_date.strftime("%Y-%m-%d")
            session = random.choice(["Morning", "Evening"])
            
            # Choose 2 or 3 exercises from reference
            selected_exs = random.sample(exercises, k=random.randint(2, 3))
            for ex in selected_exs:
                ex_id = ex[0]
                sets = random.choice([3, 4])
                reps = random.choice([8, 10, 12, 15])
                feelings = random.sample(feelings_pool, k=random.randint(1, 3))
                comment = "Focused on pristine posture and form."
                db.save_calisthenics_log(date_str, session, ex_id, sets, reps, feelings, comment)
    print("- Seeded calisthenics logs.")

    # 5. Seed Cardio Logs (Alternate days, evening or misc session)
    cardio_types = ["Running", "Cycling", "Swimming"]
    for i in range(30):
        if i % 3 == 0: # every 3 days
            log_date = today - timedelta(days=i)
            date_str = log_date.strftime("%Y-%m-%d")
            activity = random.choice(cardio_types)
            session = random.choice(["Evening", "Misc"])
            
            if activity == "Running":
                dist = round(random.uniform(4.0, 8.0), 2)
                dur = round(dist * random.uniform(5.5, 6.5), 1)
            elif activity == "Cycling":
                dist = round(random.uniform(10.0, 25.0), 2)
                dur = round(dist * random.uniform(2.5, 3.5), 1)
            else: # Swimming
                dist = round(random.uniform(0.8, 1.8), 2)
                dur = round(dist * random.uniform(22.0, 26.0), 1)
                
            feelings = random.sample(feelings_pool, k=random.randint(1, 3))
            comment = f"Nice {activity} session."
            db.save_cardio_log(date_str, session, activity, dist, dur, feelings, comment)
    print("- Seeded cardio logs.")

    # 6. Seed Weight Training Logs (2 times a week, evening session)
    wt_exercises = ["Deadlift", "Squat", "Bench Press", "Overhead Press", "Barbell Row"]
    for i in range(30):
        if i % 4 == 0: # roughly twice a week
            log_date = today - timedelta(days=i)
            date_str = log_date.strftime("%Y-%m-%d")
            session = "Evening"
            
            # Log 2 exercises
            selected_wt_exs = random.sample(wt_exercises, k=2)
            for ex_name in selected_wt_exs:
                wt = random.choice([40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0])
                reps = random.choice([5, 8, 10])
                sets = 3
                feelings = random.sample(feelings_pool, k=random.randint(1, 3))
                comment = "Slight progressive overload weight increase."
                db.save_weight_training_log(date_str, session, ex_name, wt, reps, sets, feelings, comment)
    print("- Seeded weight training logs.")
    print("Mock data generation successfully completed!")

if __name__ == "__main__":
    generate_mock_data()
