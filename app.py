import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, time
import json
import database as db
from streamlit_calendar import calendar

# Initialize database schemas and migrations
db.init_db()

# Page Configurations
st.set_page_config(
    page_title="Personalized Health Tracker",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling & Typography
st.markdown("""
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        /* Global CSS Overrides */
        html, body, [class*="css"] {
            font-family: 'Outfit', sans-serif;
        }
        
        /* Glassmorphism Cards */
        .glass-card {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            backdrop-filter: blur(10px);
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        
        .glass-card:hover {
            transform: translateY(-2px);
            border-color: rgba(138, 43, 226, 0.4);
        }
        
        /* Metric Badges */
        .metric-badge {
            display: inline-block;
            padding: 0.35rem 0.75rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        
        .badge-healthy {
            background-color: rgba(46, 204, 113, 0.15);
            color: #2ecc71;
            border: 1px solid rgba(46, 204, 113, 0.3);
        }
        
        .badge-warning {
            background-color: rgba(241, 196, 15, 0.15);
            color: #f1c40f;
            border: 1px solid rgba(241, 196, 15, 0.3);
        }
        
        .badge-danger {
            background-color: rgba(231, 76, 60, 0.15);
            color: #e74c3c;
            border: 1px solid rgba(231, 76, 60, 0.3);
        }
        
        /* Custom Header styling */
        .app-header {
            background: linear-gradient(135deg, #8E2DE2 0%, #4A00E0 100%);
            padding: 2.2rem;
            border-radius: 16px;
            margin-bottom: 2rem;
            border: 1px solid rgba(255, 255, 255, 0.12);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        }
        
        /* Feeling tag styling */
        .feel-tag {
            background: rgba(138, 43, 226, 0.15);
            color: #af7aff;
            border: 1px solid rgba(138, 43, 226, 0.3);
            border-radius: 12px;
            padding: 2px 8px;
            margin-right: 4px;
            font-size: 0.8rem;
            display: inline-block;
        }
    </style>
""", unsafe_allow_html=True)

# App Title banner
st.markdown("""
    <div class="app-header">
        <h1 style="color: white; font-family: 'Outfit', sans-serif; margin: 0; font-size: 2.6rem; font-weight: 700; letter-spacing: -0.02em;">🧬 Antigravity Health Tracker</h1>
        <p style="color: rgba(255, 255, 255, 0.85); font-family: 'Outfit', sans-serif; margin: 0.5rem 0 0 0; font-size: 1.15rem; font-weight: 300;">
            Personalized Analytics Engine & exercise logging console.
        </p>
    </div>
""", unsafe_allow_html=True)

# Navigation (Sprint 2 Navigation order with Calendar Planner as Default landing page)
st.sidebar.markdown("<h2 style='text-align: center; font-family: Outfit;'>Navigation</h2>", unsafe_allow_html=True)
page = st.sidebar.radio(
    "Go To",
    ["📅 Calendar Planner", "☀️ Daily Logs", "📊 Weekly Metrics", "📈 Historical Trends", "🏋️ Weight Training"],
    label_visibility="collapsed"
)

# Global database status in Sidebar Footer
st.sidebar.markdown("---")
st.sidebar.markdown(f"**Database Status:** `Connected (health_tracker.db)`")
st.sidebar.markdown(f"**Engine Mode:** `Development`")

# Shared Psychometric feelings options list
FEELINGS_LIST = [
    "Energetic", "Revitalized", "Sluggish", "Calm", "Centered", 
    "Restless", "Strong", "Loose", "Sore", "Heavy", "Accomplished", "Motivated"
]

# Helper to render feel tags in lists
def format_feelings_html(feeling_json_str):
    try:
        tags = json.loads(feeling_json_str) if feeling_json_str else []
    except:
        tags = []
    if not tags:
        return "<span style='color: #666;'>None</span>"
    return " ".join([f"<span class='feel-tag'>{t}</span>" for t in tags])

# ----------------- PAGE: CALENDAR PLANNER (DEFAULT LANDING) -----------------
if page == "📅 Calendar Planner":
    st.markdown("## 📅 Routine Planner Calendar")
    st.markdown("Plan your weekly fitness and mindfulness sessions. Use the calendar below to drag, drop, and organize your routines. **Note:** This planner is static and does not alter your actual SQLite logging records.")
    
    # Initialize static calendar events in session state
    if "calendar_events" not in st.session_state:
        today = datetime.today()
        # align to monday
        monday = today - timedelta(days=today.weekday())
        st.session_state.calendar_events = [
            {
                "id": "1",
                "title": "Morning Shambhavi Kriya",
                "start": (monday + timedelta(days=0)).strftime("%Y-%m-%dT06:30:00"),
                "end": (monday + timedelta(days=0)).strftime("%Y-%m-%dT07:00:00"),
                "color": "#8E2DE2"
            },
            {
                "id": "2",
                "title": "Evening Surya Namaskar",
                "start": (monday + timedelta(days=0)).strftime("%Y-%m-%dT18:30:00"),
                "end": (monday + timedelta(days=0)).strftime("%Y-%m-%dT19:00:00"),
                "color": "#8E2DE2"
            },
            {
                "id": "3",
                "title": "Calisthenics - Chest & Triceps",
                "start": (monday + timedelta(days=0)).strftime("%Y-%m-%dT17:00:00"),
                "end": (monday + timedelta(days=0)).strftime("%Y-%m-%dT18:00:00"),
                "color": "#FF007F"
            },
            {
                "id": "4",
                "title": "Morning Shambhavi Kriya",
                "start": (monday + timedelta(days=1)).strftime("%Y-%m-%dT06:30:00"),
                "end": (monday + timedelta(days=1)).strftime("%Y-%m-%dT07:00:00"),
                "color": "#8E2DE2"
            },
            {
                "id": "5",
                "title": "Cardio - Running Session",
                "start": (monday + timedelta(days=1)).strftime("%Y-%m-%dT17:30:00"),
                "end": (monday + timedelta(days=1)).strftime("%Y-%m-%dT18:30:00"),
                "color": "#00FFFF"
            },
            {
                "id": "6",
                "title": "Morning Shambhavi Kriya",
                "start": (monday + timedelta(days=2)).strftime("%Y-%m-%dT06:30:00"),
                "end": (monday + timedelta(days=2)).strftime("%Y-%m-%dT07:00:00"),
                "color": "#8E2DE2"
            },
            {
                "id": "7",
                "title": "Calisthenics - Legs & Abs",
                "start": (monday + timedelta(days=2)).strftime("%Y-%m-%dT17:00:00"),
                "end": (monday + timedelta(days=2)).strftime("%Y-%m-%dT18:00:00"),
                "color": "#FF007F"
            },
            {
                "id": "8",
                "title": "Morning Shambhavi Kriya",
                "start": (monday + timedelta(days=3)).strftime("%Y-%m-%dT06:30:00"),
                "end": (monday + timedelta(days=3)).strftime("%Y-%m-%dT07:00:00"),
                "color": "#8E2DE2"
            },
            {
                "id": "9",
                "title": "Weight Training - Squats / Back",
                "start": (monday + timedelta(days=3)).strftime("%Y-%m-%dT18:00:00"),
                "end": (monday + timedelta(days=3)).strftime("%Y-%m-%dT19:00:00"),
                "color": "#F1C40F"
            },
            {
                "id": "10",
                "title": "Morning Shambhavi Kriya",
                "start": (monday + timedelta(days=4)).strftime("%Y-%m-%dT06:30:00"),
                "end": (monday + timedelta(days=4)).strftime("%Y-%m-%dT07:00:00"),
                "color": "#8E2DE2"
            },
            {
                "id": "11",
                "title": "Evening Surya Namaskar",
                "start": (monday + timedelta(days=4)).strftime("%Y-%m-%dT18:30:00"),
                "end": (monday + timedelta(days=4)).strftime("%Y-%m-%dT19:00:00"),
                "color": "#8E2DE2"
            }
        ]
        
    col_cal, col_form = st.columns([3.2, 1.1])
    
    with col_cal:
        calendar_options = {
            "editable": True,
            "selectable": True,
            "headerToolbar": {
                "left": "today prev,next",
                "center": "title",
                "right": "timeGridWeek,dayGridMonth,timeGridDay",
            },
            "initialView": "timeGridWeek",
            "slotMinTime": "05:00:00",
            "slotMaxTime": "22:00:00",
            "allDaySlot": False
        }
        
        # Display Interactive Calendar
        state = calendar(
            events=st.session_state.calendar_events,
            options=calendar_options,
            key="routine_planner"
        )
        
        # Handle calendar drag-and-drop callbacks
        if state and "callback" in state:
            cb = state["callback"]
            if cb == "eventChange":
                event_data = state["eventChange"]["event"]
                for e in st.session_state.calendar_events:
                    if str(e.get("id")) == str(event_data.get("id")):
                        e["start"] = event_data.get("start")
                        e["end"] = event_data.get("end")
                        break
                st.rerun()
                
    with col_form:
        st.markdown("### Add Planner Event")
        p_title = st.text_input("Event Title", placeholder="e.g. Yoga Namaskar Stretch")
        p_date = st.date_input("Event Date", datetime.today())
        p_time = st.time_input("Start Time", time(17, 0))
        p_dur = st.number_input("Duration (minutes)", min_value=5, max_value=240, value=45, step=5)
        
        color_preset = st.selectbox("Category Color", [
            "Yoga (Purple)", 
            "Calisthenics (Rose)", 
            "Cardio (Cyan)", 
            "Weight Training (Yellow)",
            "Custom (Gray)"
        ])
        
        color_map = {
            "Yoga (Purple)": "#8E2DE2",
            "Calisthenics (Rose)": "#FF007F",
            "Cardio (Cyan)": "#00FFFF",
            "Weight Training (Yellow)": "#F1C40F",
            "Custom (Gray)": "#7f8c8d"
        }
        
        if st.button("Add Event to Planner", type="primary"):
            if p_title:
                start_dt = datetime.combine(p_date, p_time)
                end_dt = start_dt + timedelta(minutes=p_dur)
                
                new_id = str(max([int(e["id"]) for e in st.session_state.calendar_events]) + 1) if st.session_state.calendar_events else "1"
                st.session_state.calendar_events.append({
                    "id": new_id,
                    "title": p_title,
                    "start": start_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                    "end": end_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                    "color": color_map[color_preset]
                })
                st.success(f"Added event: {p_title}")
                st.rerun()
            else:
                st.warning("Please provide a title for the event.")
                
        st.markdown("---")
        if st.button("Clear All Planner Events", type="secondary"):
            st.session_state.calendar_events = []
            st.rerun()

# ----------------- PAGE: DAILY LOGS -----------------
elif page == "☀️ Daily Logs":
    st.markdown("## ☀️ Daily Activities Log")
    st.markdown("Use the sub-tabs below to log sleep, yoga practice, calisthenics sets, and cardio sessions.")
    
    log_tab1, log_tab2, log_tab3, log_tab4 = st.tabs([
        "🛏️ Sleep Log", 
        "🧘 Yoga Module", 
        "💪 Calisthenics Module", 
        "🏃 Cardio Module"
    ])
    
    # 1.1 Sleep Log
    with log_tab1:
        st.markdown("### Log Nightly Sleep Duration")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            sleep_date = st.date_input("Date of Wakeup", datetime.today(), key="sleep_date")
        with col2:
            sleep_time = st.time_input("Sleep Time", time(22, 30), key="sleep_time")
        with col3:
            wake_time = st.time_input("Wake Time", time(6, 30), key="wake_time")
            
        sleep_dt = datetime.combine(datetime.today(), sleep_time)
        wake_dt = datetime.combine(datetime.today(), wake_time)
        if wake_dt <= sleep_dt:
            wake_dt += timedelta(days=1)
        duration = round((wake_dt - sleep_dt).total_seconds() / 3600.0, 2)
        
        st.markdown(f"""
            <div class="glass-card" style="text-align: center; margin-top: 1rem;">
                <span style="font-size: 1.1rem; color: #A0A0A0; display: block; margin-bottom: 0.5rem;">Calculated Rest Duration</span>
                <span style="font-size: 2.8rem; font-weight: 700; color: #00FFFF;">{duration} <span style="font-size: 1.5rem;">hrs</span></span>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("Save Sleep Log", type="primary"):
            date_str = sleep_date.strftime("%Y-%m-%d")
            success = db.save_sleep_log(date_str, sleep_time.strftime("%H:%M"), wake_time.strftime("%H:%M"))
            if success:
                st.success(f"Sleep log for {date_str} saved successfully!")
            else:
                st.error("Error saving sleep log. Please try again.")
                
        st.markdown("---")
        st.markdown("#### Recent Sleep Logs")
        sleep_rows = db.get_sleep_logs()
        if sleep_rows:
            df_sleep = pd.DataFrame(sleep_rows, columns=["Date", "Sleep Time", "Wake Time", "Duration (hrs)"])
            st.dataframe(df_sleep.sort_values(by="Date", ascending=False).head(7), width='stretch', hide_index=True)
        else:
            st.info("No sleep logs recorded yet.")

    # 1.2 Yoga Module (Hierarchical restructures, multiple sessions, and psychometrics)
    with log_tab2:
        st.markdown("### Log Yoga Sessions")
        st.markdown("Record duration in minutes for each of your practices.")
        
        col1, col2 = st.columns([1.2, 2])
        with col1:
            yoga_date = st.date_input("Date", datetime.today(), key="yoga_date")
            yoga_session = st.selectbox("Session Time", ["Morning", "Evening", "Misc."], key="yoga_session")
            
            # Hierarchical selection mapping
            yoga_groups = {
                "Upa Yoga": ["Yoga Namaskar"],
                "Hatha Yoga": ["Surya Namaskar"],
                "Kriya Yoga": ["Shambhavi Mahamudra"]
            }
            selected_group = st.selectbox("Yoga Group", list(yoga_groups.keys()), key="yoga_group_sel")
            selected_exercise = st.selectbox("Exercise Name", yoga_groups[selected_group], key="yoga_exercise_sel")
            
            yoga_duration = st.number_input("Duration (mins)", min_value=1, max_value=180, value=21, step=1)
            
            # Universal feelings & comment qualitative feedback section
            st.markdown("##### Psychometric Feedback")
            y_feelings = st.multiselect("What was the overall feeling during this session?", FEELINGS_LIST, key="yoga_feelings")
            y_comment = st.text_area("Session Comments / Notes", key="yoga_comment")
            
            if st.button("Save Yoga Session", type="primary"):
                date_str = yoga_date.strftime("%Y-%m-%d")
                success = db.save_yoga_log(date_str, yoga_session, selected_group, selected_exercise, yoga_duration, y_feelings, y_comment)
                if success:
                    st.success(f"Yoga session ({selected_exercise}) saved successfully!")
                    st.rerun()
                else:
                    st.error("Error saving yoga session.")
        with col2:
            st.markdown("#### Recent Yoga Sessions")
            yoga_rows = db.get_yoga_logs()
            if yoga_rows:
                df_yoga = pd.DataFrame(yoga_rows, columns=["ID", "Date", "Session", "Group", "Exercise Name", "Duration (mins)", "Feelings", "Comments"])
                
                # Render entries beautifully with custom feelings badges
                for idx, row in df_yoga.head(10).iterrows():
                    cols = st.columns([6, 1])
                    feel_badges = format_feelings_html(row['Feelings'])
                    cols[0].markdown(f"""
                        <div style="background-color: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 8px; padding: 10px; margin-bottom: 8px;">
                            <strong>{row['Date']} ({row['Session']})</strong> — {row['Group']} | <strong>{row['Exercise Name']}</strong>: {row['Duration (mins)']} mins<br>
                            <span style="font-size: 0.85rem; color: #aaa;">Feelings: {feel_badges}</span><br>
                            <span style="font-size: 0.85rem; color: #888; font-style: italic;">Notes: "{row['Comments'] or ''}"</span>
                        </div>
                    """, unsafe_allow_html=True)
                    if cols[1].button("🗑️", key=f"del_yoga_{row['ID']}"):
                        db.delete_yoga_log(row['ID'])
                        st.rerun()
            else:
                st.info("No yoga sessions recorded yet.")

    # 1.3 Calisthenics Module
    with log_tab3:
        st.markdown("### Log Calisthenics Routine")
        
        col1, col2 = st.columns([1.2, 2])
        with col1:
            cal_date = st.date_input("Date", datetime.today(), key="cal_date")
            cal_session = st.selectbox("Session Time", ["Morning", "Evening", "Misc."], key="cal_session")
            
            all_exercises = db.get_calisthenics_exercises()
            muscle_groups = sorted(list(set([row[1] for row in all_exercises])))
            selected_mg = st.selectbox("Select Muscle Group", muscle_groups)
            
            filtered_exercises = [row for row in all_exercises if row[1] == selected_mg]
            exercise_names = [row[2] for row in filtered_exercises]
            selected_exercise_name = st.selectbox("Select Exercise", exercise_names)
            
            selected_ex = [row for row in filtered_exercises if row[2] == selected_exercise_name][0]
            exercise_id = selected_ex[0]
            image_path = selected_ex[3]
            
            st.markdown(f"""
                <div style="background-color: rgba(255, 255, 255, 0.02); border: 1px dashed rgba(255,255,255,0.15); border-radius: 8px; padding: 12px; margin-top: 8px; margin-bottom: 8px;">
                    <span style="font-size: 0.85rem; color: #b0b0b0; font-family: monospace; display: block;">📷 Image Asset Link:</span>
                    <span style="font-size: 0.9rem; color: #FF007F; font-weight: bold;">{image_path}</span>
                </div>
            """, unsafe_allow_html=True)
            
            sets = st.number_input("Sets Completed", min_value=1, max_value=20, value=3, key="cal_sets")
            reps = st.number_input("Reps (per set)", min_value=1, max_value=100, value=10, key="cal_reps")
            
            # Universal feelings & comment qualitative feedback section
            st.markdown("##### Psychometric Feedback")
            c_feelings = st.multiselect("What was the overall feeling during this session?", FEELINGS_LIST, key="cal_feelings")
            c_comment = st.text_area("Session Comments / Notes", key="cal_comment")
            
            if st.button("Log Calisthenics Entry", type="primary"):
                date_str = cal_date.strftime("%Y-%m-%d")
                success = db.save_calisthenics_log(date_str, cal_session, exercise_id, sets, reps, c_feelings, c_comment)
                if success:
                    st.success(f"Logged {selected_exercise_name} ({cal_session}) successfully!")
                    st.rerun()
                else:
                    st.error("Error logging calisthenics workout.")
                    
        with col2:
            st.markdown("#### Logged Calisthenics Routines")
            cal_rows = db.get_calisthenics_logs()
            if cal_rows:
                df_cal = pd.DataFrame(cal_rows, columns=["ID", "Date", "Session", "Muscle Group", "Exercise Name", "Sets", "Reps", "Asset Path", "Feelings", "Comments"])
                
                for idx, row in df_cal.head(10).iterrows():
                    cols = st.columns([6, 1])
                    feel_badges = format_feelings_html(row['Feelings'])
                    cols[0].markdown(f"""
                        <div style="background-color: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 8px; padding: 10px; margin-bottom: 8px;">
                            <strong>{row['Date']} ({row['Session']})</strong> — {row['Muscle Group']} | <strong>{row['Exercise Name']}</strong>: {row['Sets']} sets x {row['Reps']} reps<br>
                            <span style="font-size: 0.85rem; color: #aaa;">Feelings: {feel_badges}</span><br>
                            <span style="font-size: 0.85rem; color: #888; font-style: italic;">Notes: "{row['Comments'] or ''}"</span>
                        </div>
                    """, unsafe_allow_html=True)
                    if cols[1].button("🗑️", key=f"del_cal_{row['ID']}"):
                        db.delete_calisthenics_log(row['ID'])
                        st.rerun()
            else:
                st.info("No calisthenics entries logged yet.")

    # 1.4 Cardio Module
    with log_tab4:
        st.markdown("### Log Cardiovascular Workouts")
        
        col1, col2 = st.columns([1.2, 2])
        with col1:
            cardio_date = st.date_input("Date", datetime.today(), key="cardio_date")
            cardio_session = st.selectbox("Session Time", ["Morning", "Evening", "Misc."], key="cardio_session")
            cardio_type = st.selectbox("Activity", ["Running", "Cycling", "Swimming"])
            distance = st.number_input("Distance (km)", min_value=0.01, max_value=200.0, value=5.0, step=0.1, format="%.2f")
            duration_mins = st.number_input("Duration (minutes)", min_value=0.1, max_value=600.0, value=30.0, step=1.0, format="%.1f")
            
            pace = round(duration_mins / distance, 2) if distance > 0 else 0.0
            st.markdown(f"**Calculated Pace:** `{pace} min/km`")
            
            # Universal feelings & comment qualitative feedback section
            st.markdown("##### Psychometric Feedback")
            card_feelings = st.multiselect("What was the overall feeling during this session?", FEELINGS_LIST, key="cardio_feelings")
            card_comment = st.text_area("Session Comments / Notes", key="cardio_comment")
            
            if st.button("Log Cardio Workout", type="primary"):
                date_str = cardio_date.strftime("%Y-%m-%d")
                success = db.save_cardio_log(date_str, cardio_session, cardio_type, distance, duration_mins, card_feelings, card_comment)
                if success:
                    st.success(f"Logged {cardio_type} workout successfully!")
                    st.rerun()
                else:
                    st.error("Error saving cardio workout.")
        with col2:
            st.markdown("#### Recent Cardio Workouts")
            cardio_rows = db.get_cardio_logs()
            if cardio_rows:
                df_cardio = pd.DataFrame(cardio_rows, columns=["ID", "Date", "Session", "Activity", "Distance (km)", "Duration (mins)", "Pace (min/km)", "Feelings", "Comments"])
                for idx, row in df_cardio.head(10).iterrows():
                    cols = st.columns([6, 1])
                    feel_badges = format_feelings_html(row['Feelings'])
                    cols[0].markdown(f"""
                        <div style="background-color: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 8px; padding: 10px; margin-bottom: 8px;">
                            <strong>{row['Date']} ({row['Session']})</strong> — <strong>{row['Activity']}</strong>: {row['Distance (km)']} km in {row['Duration (mins)']} mins ({row['Pace (min/km)']} min/km)<br>
                            <span style="font-size: 0.85rem; color: #aaa;">Feelings: {feel_badges}</span><br>
                            <span style="font-size: 0.85rem; color: #888; font-style: italic;">Notes: "{row['Comments'] or ''}"</span>
                        </div>
                    """, unsafe_allow_html=True)
                    if cols[1].button("🗑️", key=f"del_cardio_{row['ID']}"):
                        db.delete_cardio_log(row['ID'])
                        st.rerun()
            else:
                st.info("No cardio logs recorded yet.")

# ----------------- PAGE 2: WEEKLY METRICS -----------------
elif page == "📊 Weekly Metrics":
    st.markdown("## 📊 Weekly Metrics Engine")
    st.markdown("Enter mass, height, and waist circumference to compute New Oxford BMI and Waist-to-Height Ratio (WHtR).")
    
    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.markdown("### Log New Metrics")
        m_date = st.date_input("Log Date", datetime.today(), key="metrics_date")
        mass = st.number_input("Mass (kg)", min_value=10.0, max_value=250.0, value=75.0, step=0.1)
        height = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=178.0, step=0.5)
        waist = st.number_input("Waist Circumference (cm)", min_value=30.0, max_value=200.0, value=82.0, step=0.5)
        
        bmi_val = db.calculate_new_oxford_bmi(mass, height)
        whtr_val = db.calculate_whtr(waist, height)
        
        if st.button("Save Metrics Entry", type="primary"):
            date_str = m_date.strftime("%Y-%m-%d")
            success = db.save_weekly_metrics(date_str, mass, height, waist)
            if success:
                st.success("Weekly metrics saved!")
                st.rerun()
            else:
                st.error("Error saving weekly metrics.")
                
    with col2:
        st.markdown("### Computed Outputs Preview")
        
        bmi_status = "Healthy"
        bmi_badge = "badge-healthy"
        if bmi_val < 18.5:
            bmi_status = "Underweight"
            bmi_badge = "badge-warning"
        elif 25.0 <= bmi_val < 30.0:
            bmi_status = "Overweight"
            bmi_badge = "badge-warning"
        elif bmi_val >= 30.0:
            bmi_status = "Obese"
            bmi_badge = "badge-danger"
            
        whtr_status = "Healthy (<= 0.5)"
        whtr_badge = "badge-healthy"
        if whtr_val > 0.5:
            whtr_status = "Increased Risk (> 0.5)"
            whtr_badge = "badge-danger"
            
        mcol1, mcol2 = st.columns(2)
        with mcol1:
            st.markdown(f"""
                <div class="glass-card">
                    <span style="font-size: 0.9rem; color: #A0A0A0; display: block; text-transform: uppercase;">New Oxford BMI</span>
                    <span style="font-size: 2.2rem; font-weight: 700; color: #8E2DE2; display: block; margin: 0.2rem 0;">{bmi_val:.2f}</span>
                    <span class="metric-badge {bmi_badge}">{bmi_status}</span>
                </div>
            """, unsafe_allow_html=True)
            
        with mcol2:
            st.markdown(f"""
                <div class="glass-card">
                    <span style="font-size: 0.9rem; color: #A0A0A0; display: block; text-transform: uppercase;">Waist-to-Height Ratio</span>
                    <span style="font-size: 2.2rem; font-weight: 700; color: #8E2DE2; display: block; margin: 0.2rem 0;">{whtr_val:.3f}</span>
                    <span class="metric-badge {whtr_badge}">{whtr_status}</span>
                </div>
            """, unsafe_allow_html=True)
            
        st.markdown("#### Historical Logs")
        metrics_rows = db.get_weekly_metrics()
        if metrics_rows:
            df_metrics = pd.DataFrame(metrics_rows, columns=["Date", "Mass (kg)", "Height (cm)", "Waist (cm)", "New Oxford BMI", "WHtR"])
            st.dataframe(df_metrics.sort_values(by="Date", ascending=False), width='stretch', hide_index=True)
        else:
            st.info("No metrics logs found in database. Log your first weekly metrics entry on the left.")

# ----------------- PAGE 3: HISTORICAL TRENDS -----------------
elif page == "📈 Historical Trends":
    st.markdown("## 📈 Historical Health & Exercise Trends")
    st.markdown("Observe your health progression and workout consistency across all modules.")
    
    # Fetch Data
    metrics_rows = db.get_weekly_metrics()
    sleep_rows = db.get_sleep_logs()
    yoga_rows = db.get_yoga_logs()
    calisthenics_rows = db.get_calisthenics_logs()
    cardio_rows = db.get_cardio_logs()
    weight_rows = db.get_weight_training_logs()
    
    trends_tab1, trends_tab2, trends_tab3, trends_tab4 = st.tabs([
        "📊 Body Metrics Progression", 
        "🧘 Yoga & Sleep Trends", 
        "💪 Calisthenics & Cardio",
        "🏋️ Weight Training Volume"
    ])
    
    # 3.1 Body Metrics
    with trends_tab1:
        if metrics_rows:
            df_metrics = pd.DataFrame(metrics_rows, columns=["Date", "Mass (kg)", "Height (cm)", "Waist (cm)", "New Oxford BMI", "WHtR"])
            df_metrics["Date"] = pd.to_datetime(df_metrics["Date"])
            
            # Oxford BMI Trend Chart
            fig_bmi = px.line(df_metrics, x="Date", y="New Oxford BMI", title="New Oxford BMI Over Time", markers=True)
            fig_bmi.update_traces(line_color="#8A2BE2", line_width=3, marker=dict(size=8, color="#00FFFF"))
            fig_bmi.update_layout(template="plotly_dark", font_family="Outfit", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_bmi, use_container_width=True)
            
            # Waist-to-Height Ratio (WHtR) with a target threshold line of 0.5
            fig_whtr = go.Figure()
            fig_whtr.add_trace(go.Scatter(
                x=df_metrics["Date"], 
                y=df_metrics["WHtR"], 
                mode="lines+markers", 
                name="Waist-to-Height Ratio",
                line=dict(color="#FF007F", width=3),
                marker=dict(size=8, color="#FFFFFF")
            ))
            # Target threshold line of 0.5
            fig_whtr.add_shape(
                type="line",
                x0=df_metrics["Date"].min(),
                y0=0.5,
                x1=df_metrics["Date"].max(),
                y1=0.5,
                line=dict(color="rgba(46, 204, 113, 0.8)", width=2, dash="dash"),
                name="Healthy Threshold (0.5)"
            )
            # Add annotation for threshold line
            fig_whtr.add_annotation(
                x=df_metrics["Date"].max(),
                y=0.5,
                text="Healthy Target (0.5)",
                showarrow=True,
                arrowhead=1,
                ax=-100,
                ay=-20,
                bgcolor="rgba(46, 204, 113, 0.2)",
                font=dict(color="#2ecc71", size=11)
            )
            fig_whtr.update_layout(
                title="Waist-to-Height Ratio (WHtR) vs Healthy Target (0.5)",
                template="plotly_dark",
                font_family="Outfit",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis_title="Date",
                yaxis_title="WHtR Value"
            )
            st.plotly_chart(fig_whtr, use_container_width=True)
            
        else:
            st.info("Log weekly metrics entries to populate body metrics progression graphs.")
            
    # 3.2 Sleep & Yoga
    with trends_tab2:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Sleep Rest Duration Trend")
            if sleep_rows:
                df_sleep = pd.DataFrame(sleep_rows, columns=["Date", "Sleep Time", "Wake Time", "Duration (hrs)"])
                df_sleep["Date"] = pd.to_datetime(df_sleep["Date"])
                
                fig_sleep = px.area(df_sleep, x="Date", y="Duration (hrs)", title="Sleep Duration", markers=True)
                fig_sleep.update_traces(fillcolor="rgba(0, 255, 255, 0.15)", line_color="#00FFFF", line_width=2.5)
                fig_sleep.update_layout(template="plotly_dark", font_family="Outfit", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_sleep, use_container_width=True)
            else:
                st.info("No sleep logs recorded yet.")
        with col2:
            st.markdown("#### Yoga Duration by Practices")
            if yoga_rows:
                df_yoga = pd.DataFrame(yoga_rows, columns=["ID", "Date", "Session", "Group", "Exercise Name", "Duration (mins)", "Feelings", "Comments"])
                df_yoga["Date"] = pd.to_datetime(df_yoga["Date"])
                
                # Group by Date and Exercise Name to aggregate duration
                df_yoga_grouped = df_yoga.groupby(["Date", "Exercise Name"])["Duration (mins)"].sum().reset_index()
                
                fig_yoga = px.bar(
                    df_yoga_grouped, 
                    x="Date", 
                    y="Duration (mins)", 
                    color="Exercise Name", 
                    title="Yoga Session Durations (stacked)",
                    color_discrete_sequence=["#8E2DE2", "#FF007F", "#2ecc71"]
                )
                fig_yoga.update_layout(template="plotly_dark", font_family="Outfit", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", barmode="stack")
                st.plotly_chart(fig_yoga, use_container_width=True)
            else:
                st.info("No yoga sessions recorded yet.")

    # 3.3 Cardio & Calisthenics
    with trends_tab3:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Calisthenics Volume Logs")
            if calisthenics_rows:
                df_cal = pd.DataFrame(calisthenics_rows, columns=["ID", "Date", "Session", "Muscle Group", "Exercise Name", "Sets", "Reps", "Asset Path", "Feelings", "Comments"])
                df_cal["Date"] = pd.to_datetime(df_cal["Date"])
                df_cal["Total Reps"] = df_cal["Sets"] * df_cal["Reps"]
                
                fig_cal = px.bar(
                    df_cal,
                    x="Date",
                    y="Total Reps",
                    color="Muscle Group",
                    title="Calisthenics Reps Volume (by Muscle Group)",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_cal.update_layout(template="plotly_dark", font_family="Outfit", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_cal, use_container_width=True)
            else:
                st.info("No calisthenics sessions logged yet.")
        with col2:
            st.markdown("#### Cardio Distance & Pace Trends")
            if cardio_rows:
                df_cardio = pd.DataFrame(cardio_rows, columns=["ID", "Date", "Session", "Activity", "Distance (km)", "Duration (mins)", "Pace (min/km)", "Feelings", "Comments"])
                df_cardio["Date"] = pd.to_datetime(df_cardio["Date"])
                
                fig_cardio = px.scatter(
                    df_cardio,
                    x="Date",
                    y="Distance (km)",
                    size="Duration (mins)",
                    color="Activity",
                    title="Cardio Activities: Distance, Duration (Size) & Pace",
                    color_discrete_sequence=["#FF007F", "#00FFFF", "#F1C40F"]
                )
                fig_cardio.update_layout(template="plotly_dark", font_family="Outfit", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_cardio, use_container_width=True)
            else:
                st.info("No cardio logs recorded yet.")
                
    # 3.4 Weight Training Volume (Sprint 2 additions)
    with trends_tab4:
        st.markdown("#### Progressive Overload Weight Progression")
        if weight_rows:
            df_weight = pd.DataFrame(weight_rows, columns=["ID", "Date", "Session", "Exercise Name", "Weight (kg)", "Reps", "Sets", "Feelings", "Comments"])
            df_weight["Date"] = pd.to_datetime(df_weight["Date"])
            
            # Line plot of weight lifted over time for each exercise
            fig_wt = px.line(
                df_weight,
                x="Date",
                y="Weight (kg)",
                color="Exercise Name",
                title="Max Weight Lifted (kg) per Exercise",
                markers=True,
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_wt.update_traces(line_width=3, marker=dict(size=8))
            fig_wt.update_layout(template="plotly_dark", font_family="Outfit", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_wt, use_container_width=True)
        else:
            st.info("No weight training sessions logged yet. Seed data or log sessions in the Weight Training tab.")

# ----------------- PAGE: WEIGHT TRAINING (FUNCTIONAL FOR SPRINT 2) -----------------
elif page == "🏋️ Weight Training":
    st.markdown("## 🏋️ Weight Training Logs & Progressive Overload")
    st.markdown("Track your lifting metrics, session times, and psychometric feedback to log structural changes.")
    
    col1, col2 = st.columns([1.2, 2])
    
    with col1:
        st.markdown("### Log Lifting Session")
        wt_date = st.date_input("Date", datetime.today(), key="wt_date")
        wt_session = st.selectbox("Session Time", ["Morning", "Evening", "Misc."], key="wt_session")
        
        wt_exercises = ["Deadlift", "Squat", "Bench Press", "Overhead Press", "Barbell Row", "Bicep Curl", "Tricep Extension"]
        wt_exercise = st.selectbox("Exercise Name", wt_exercises, key="wt_exercise_name")
        
        wt_weight = st.number_input("Weight (kg)", min_value=1.0, max_value=500.0, value=60.0, step=2.5)
        wt_sets = st.number_input("Sets Completed", min_value=1, max_value=20, value=3, key="wt_sets")
        wt_reps = st.number_input("Reps (per set)", min_value=1, max_value=100, value=8, key="wt_reps")
        
        st.markdown("##### Psychometric Feedback")
        wt_feelings = st.multiselect("What was the overall feeling during this session?", FEELINGS_LIST, key="wt_feelings")
        wt_comment = st.text_area("Session Comments / Notes", key="wt_comment")
        
        if st.button("Save Lifting Session", type="primary"):
            date_str = wt_date.strftime("%Y-%m-%d")
            success = db.save_weight_training_log(date_str, wt_session, wt_exercise, wt_weight, wt_reps, wt_sets, wt_feelings, wt_comment)
            if success:
                st.success(f"Logged lifting session: {wt_exercise}!")
                st.rerun()
            else:
                st.error("Error saving lifting session.")
                
    with col2:
        st.markdown("#### Recent Lifting Logs")
        weight_rows = db.get_weight_training_logs()
        if weight_rows:
            df_weight = pd.DataFrame(weight_rows, columns=["ID", "Date", "Session", "Exercise Name", "Weight (kg)", "Reps", "Sets", "Feelings", "Comments"])
            
            for idx, row in df_weight.head(10).iterrows():
                cols = st.columns([6, 1])
                feel_badges = format_feelings_html(row['Feelings'])
                cols[0].markdown(f"""
                    <div style="background-color: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255,255,255,0.06); border-radius: 8px; padding: 10px; margin-bottom: 8px;">
                        <strong>{row['Date']} ({row['Session']})</strong> — <strong>{row['Exercise Name']}</strong>: {row['Weight (kg)']} kg | {row['Sets']} sets x {row['Reps']} reps<br>
                        <span style="font-size: 0.85rem; color: #aaa;">Feelings: {feel_badges}</span><br>
                        <span style="font-size: 0.85rem; color: #888; font-style: italic;">Notes: "{row['Comments'] or ''}"</span>
                    </div>
                """, unsafe_allow_html=True)
                if cols[1].button("🗑️", key=f"del_wt_{row['ID']}"):
                    db.delete_weight_training_log(row['ID'])
                    st.rerun()
        else:
            st.info("No lifting sessions logged yet.")
