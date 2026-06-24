# ============================================
# Healthcare Data Engineering Project
# ETL Pipeline Script
# ============================================

import pandas as pd
import numpy as np
import os

# ============================================
# STEP 1 - File Paths
# ============================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_PATH = os.path.join(BASE_DIR, 'data', 'raw', 'diabetic_data.csv')
MAPPING_PATH = os.path.join(BASE_DIR, 'data', 'raw', 'IDS_mapping.csv')
OUTPUT_PATH = os.path.join(BASE_DIR, 'Processed Data')

# ============================================
# STEP 2 - Extract (Load Raw Data)
# ============================================

print("Loading raw data...")
df = pd.read_csv(RAW_DATA_PATH)
mapping_df = pd.read_csv(MAPPING_PATH)

print(f"Diabetic data loaded: {df.shape}")
print(f"Mapping data loaded: {mapping_df.shape}")

# ============================================
# STEP 3 - Transform (Clean & Decode)
# ============================================

print("\nCleaning data...")

# Replace '?' with NaN
df = df.replace('?', np.nan)

# Drop weight column (96.86% missing)
df = df.drop(columns=['weight'])
print(f"Shape after dropping weight: {df.shape}")

# Build translation dictionaries from mapping file
admission_type_map = {}
discharge_disposition_map = {}
admission_source_map = {}
current_key = 'admission_type_id'

for _, row in mapping_df.iterrows():
    col_name = str(row.iloc[0]).strip()
    description = str(row.iloc[1]).strip()

    if col_name in ['discharge_disposition_id', 'admission_source_id']:
        current_key = col_name
    elif col_name == 'nan' or description == 'nan':
        continue
    elif col_name.isdigit():
        if current_key == 'admission_type_id':
            admission_type_map[int(col_name)] = description
        elif current_key == 'discharge_disposition_id':
            discharge_disposition_map[int(col_name)] = description
        elif current_key == 'admission_source_id':
            admission_source_map[int(col_name)] = description

print(f"Admission type translations: {len(admission_type_map)}")
print(f"Discharge disposition translations: {len(discharge_disposition_map)}")
print(f"Admission source translations: {len(admission_source_map)}")

# Convert ID columns to numeric
df['admission_type_id'] = pd.to_numeric(df['admission_type_id'], errors='coerce')
df['discharge_disposition_id'] = pd.to_numeric(df['discharge_disposition_id'], errors='coerce')
df['admission_source_id'] = pd.to_numeric(df['admission_source_id'], errors='coerce')

# Apply mappings
df['admission_type_id'] = df['admission_type_id'].map(admission_type_map).fillna('Unknown')
df['discharge_disposition_id'] = df['discharge_disposition_id'].map(discharge_disposition_map).fillna('Unknown')
df['admission_source_id'] = df['admission_source_id'].map(admission_source_map).fillna('Unknown')

# Fill remaining missing values with Unknown
df = df.fillna('Unknown')

print(f"Null values remaining: {df.isnull().sum().sum()}")
print(f"Final shape: {df.shape}")

# ============================================
# STEP 3B - Feature Engineering
# ============================================

print("\nFeature engineering...")

# Feature 1 - age_encoded: convert age brackets to numerical midpoint
age_map = {
    '[0-10)': 5, '[10-20)': 15, '[20-30)': 25,
    '[30-40)': 35, '[40-50)': 45, '[50-60)': 55,
    '[60-70)': 65, '[70-80)': 75, '[80-90)': 85, '[90-100)': 95
}
df['age_encoded'] = df['age'].map(age_map).fillna(0).astype(int)

# Feature 2 - readmitted_binary: 1 if readmitted within 30 days, 0 otherwise
df['readmitted_binary'] = (df['readmitted'] == '<30').astype(int)

# Feature 3 - diagnosis_complexity: categorize by number of diagnoses
def get_complexity(n):
    if n <= 3:
        return 'Low'
    elif n <= 7:
        return 'Medium'
    else:
        return 'High'

df['diagnosis_complexity'] = df['number_diagnoses'].apply(get_complexity)

# Feature 4 - medication_change_flag: 1 if medication changed, 0 otherwise
df['medication_change_flag'] = (df['change'] == 'Ch').astype(int)

print("Feature engineering complete!")
print(f"Shape after feature engineering: {df.shape}")

# ============================================
# STEP 4 - Split Into 5 Tables
# ============================================

print("\nSplitting into 5 tables...")

# Table 1 - patients (one row per unique patient)
patients_df = df[['patient_nbr', 'race', 'gender', 'age', 'age_encoded',
                   'max_glu_serum', 'A1Cresult']].drop_duplicates(subset=['patient_nbr'])

# Table 2 - encounters (one row per hospital visit)
encounters_df = df[['encounter_id', 'patient_nbr', 'time_in_hospital',
                     'diabetesMed', 'change', 'readmitted',
                     'readmitted_binary', 'medication_change_flag']]

# Table 3 - admissions (administrative details)
admissions_df = df[['encounter_id', 'admission_type_id',
                     'discharge_disposition_id', 'admission_source_id',
                     'payer_code', 'medical_specialty']].copy()
admissions_df.insert(0, 'admission_id', range(1, len(admissions_df) + 1))

# Table 4 - diagnoses (diagnosis codes)
diagnoses_df = df[['encounter_id', 'diag_1', 'diag_2',
                    'diag_3', 'number_diagnoses', 'diagnosis_complexity']].copy()
diagnoses_df.insert(0, 'diagnosis_id', range(1, len(diagnoses_df) + 1))

# Table 5 - medications (prescribed medications)
medications_df = df[['encounter_id', 'metformin', 'insulin',
                      'glipizide', 'glyburide',
                      'pioglitazone', 'rosiglitazone']].copy()
medications_df.insert(0, 'medication_id', range(1, len(medications_df) + 1))

print(f"patients: {patients_df.shape}")
print(f"encounters: {encounters_df.shape}")
print(f"admissions: {admissions_df.shape}")
print(f"diagnoses: {diagnoses_df.shape}")
print(f"medications: {medications_df.shape}")

# ============================================
# STEP 5 - Load (Save to Processed Data Folder)
# ============================================

print("\nSaving processed tables...")

# Create output folder if it doesn't exist
os.makedirs(OUTPUT_PATH, exist_ok=True)

# Save all 5 tables as CSV
patients_df.to_csv(os.path.join(OUTPUT_PATH, 'patients.csv'), index=False)
print("patients.csv saved!")

encounters_df.to_csv(os.path.join(OUTPUT_PATH, 'encounters.csv'), index=False)
print("encounters.csv saved!")

admissions_df.to_csv(os.path.join(OUTPUT_PATH, 'admissions.csv'), index=False)
print("admissions.csv saved!")

diagnoses_df.to_csv(os.path.join(OUTPUT_PATH, 'diagnoses.csv'), index=False)
print("diagnoses.csv saved!")

medications_df.to_csv(os.path.join(OUTPUT_PATH, 'medications.csv'), index=False)
print("medications.csv saved!")

print("\nETL pipeline completed successfully!")


# ============================================
# STEP 6 - Connect and Reset Schema
# ============================================

import psycopg2

print("\nConnecting to PostgreSQL...")

# NOTE: Update host/dbname/user below to match your own local PostgreSQL setup before running
conn = psycopg2.connect(
    host="localhost",
    port="5432",
    dbname="healthcare_db",
    user="nivedr"
)
cur = conn.cursor()

print("Connected successfully!")

print("\nResetting schema (drop and recreate tables)...")
SCHEMA_PATH = os.path.join(BASE_DIR, 'scripts', 'db_schema.sql')
with open(SCHEMA_PATH, 'r') as f:
    schema_sql = f.read()
cur.execute(schema_sql)
conn.commit()
print("Schema reset complete!")


# ============================================
# STEP 7 - Insert Patients
# ============================================

print("\nInserting patients...")

try:
    for _, row in patients_df.iterrows():
        cur.execute("""
            INSERT INTO patients
            (patient_nbr, race, gender, age, age_encoded, max_glu_serum, a1cresult)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (patient_nbr) DO NOTHING
        """, (
            row['patient_nbr'], row['race'], row['gender'],
            row['age'], row['age_encoded'],
            row['max_glu_serum'], row['A1Cresult']
        ))

    conn.commit()
    print("patients table loaded successfully!")
    print("Total rows inserted:", len(patients_df))

except Exception as e:
    conn.rollback()
    print("Error occurred:", str(e))


# ============================================
# STEP 8 - Insert Encounters
# ============================================

print("\nInserting encounters...")

try:
    for _, row in encounters_df.iterrows():
        cur.execute("""
            INSERT INTO encounters
            (encounter_id, patient_nbr, time_in_hospital, diabetesmed, change, readmitted,
            readmitted_binary, medication_change_flag)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (encounter_id) DO NOTHING
        """, (
            row['encounter_id'], row['patient_nbr'], row['time_in_hospital'],
            row['diabetesMed'], row['change'], row['readmitted'],
            row['readmitted_binary'], row['medication_change_flag']
        ))

    conn.commit()
    print("encounters table loaded successfully!")
    print("Total rows inserted:", len(encounters_df))

except Exception as e:
    conn.rollback()
    print("Error occurred:", str(e))


# ============================================
# STEP 9 - Insert Admissions
# ============================================

print("\nInserting admissions...")

try:
    for _, row in admissions_df.iterrows():
        cur.execute("""
            INSERT INTO admissions
            (admission_id, encounter_id, admission_type_id,
            discharge_disposition_id, admission_source_id,
            payer_code, medical_specialty)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (admission_id) DO NOTHING
        """, (
            row['admission_id'], row['encounter_id'],
            row['admission_type_id'], row['discharge_disposition_id'],
            row['admission_source_id'], row['payer_code'],
            row['medical_specialty']
        ))

    conn.commit()
    print("admissions table loaded successfully!")
    print("Total rows inserted:", len(admissions_df))

except Exception as e:
    conn.rollback()
    print("Error occurred:", str(e))


# ============================================
# STEP 10 - Insert Diagnoses
# ============================================

print("\nInserting diagnoses...")

try:
    for _, row in diagnoses_df.iterrows():
        cur.execute("""
            INSERT INTO diagnoses
            (diagnosis_id, encounter_id, diag_1, diag_2,
            diag_3, number_diagnoses, diagnosis_complexity)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (diagnosis_id) DO NOTHING
        """, (
            row['diagnosis_id'], row['encounter_id'],
            row['diag_1'], row['diag_2'],
            row['diag_3'], row['number_diagnoses'],
            row['diagnosis_complexity']
        ))

    conn.commit()
    print("diagnoses table loaded successfully!")
    print("Total rows inserted:", len(diagnoses_df))

except Exception as e:
    conn.rollback()
    print("Error occurred:", str(e))


# ============================================
# STEP 11 - Insert Medications
# ============================================

print("\nInserting medications...")

try:
    for _, row in medications_df.iterrows():
        cur.execute("""
            INSERT INTO medications
            (medication_id, encounter_id, metformin, insulin,
            glipizide, glyburide, pioglitazone, rosiglitazone)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (medication_id) DO NOTHING
        """, (
            row['medication_id'], row['encounter_id'],
            row['metformin'], row['insulin'], row['glipizide'],
            row['glyburide'], row['pioglitazone'], row['rosiglitazone']
        ))

    conn.commit()
    print("medications table loaded successfully!")
    print("Total rows inserted:", len(medications_df))

except Exception as e:
    conn.rollback()
    print("Error occurred:", str(e))


# ============================================
# STEP 12 - Verify Row Counts and Close Connection
# ============================================

print("\n=== POSTGRESQL ROW COUNT VERIFICATION ===\n")

tables = ['patients', 'encounters', 'admissions', 'diagnoses', 'medications']

for table in tables:
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    count = cur.fetchone()[0]
    print(f"{table}: {count} rows in PostgreSQL")

cur.close()
conn.close()
print("\nConnection closed. ETL pipeline with PostgreSQL load complete!")