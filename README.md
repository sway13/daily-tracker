# LifeOS Health Tracker

A local web application designed to systematically track and analyze anthropometric data, exercise routines, and psychometric wellbeing. 

## Technical Architecture
* **Frontend:** Python / Streamlit
* **Backend:** Local SQLite Database (`health_tracker.db`)
* **Data Visualization:** `streamlit-calendar` for routine planning
* **Environment:** macOS, isolated virtual environment

## Core Features
* **Anthropometric Engine:** Calculates New Oxford BMI and Waist-to-Height Ratio (WHtR) with targeted tracking thresholds.
* **Granular Fitness Taxonomy:** Custom relational mapping for Cardio, Calisthenics (muscle-group isolated), and Yoga (cascading schema from Upa Yoga to Kriya Yoga).
* **Psychometric Analysis:** Logs post-session autonomic states using a 12-point multi-select array based on the Exercise-Induced Feeling Inventory (EFI).
* **Data Integrity:** Segregated mock data generation (`generate_mock_data.py`) to protect the production schema from test-data injection.