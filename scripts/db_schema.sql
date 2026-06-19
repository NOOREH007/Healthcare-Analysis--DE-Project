-- ============================================
-- Healthcare Data Engineering Project
-- Database Schema
-- ============================================

-- Table 1: patients
CREATE TABLE patients (
    patient_nbr INT PRIMARY KEY,
    race VARCHAR(50),
    gender VARCHAR(20),
    age VARCHAR(10),
    max_glu_serum VARCHAR(20),
    A1Cresult VARCHAR(20)
);

-- Table 2: encounters
CREATE TABLE encounters (
    encounter_id INT PRIMARY KEY,
    patient_nbr INT NOT NULL,
    time_in_hospital INT,
    diabetesMed VARCHAR(3),
    change VARCHAR(3),
    readmitted VARCHAR(5),
    FOREIGN KEY (patient_nbr) REFERENCES patients(patient_nbr)
);

-- Table 3: admissions
CREATE TABLE admissions (
    admission_id SERIAL PRIMARY KEY,
    encounter_id INT NOT NULL,
    admission_type_id VARCHAR(20),
    discharge_disposition_id VARCHAR(110),
    admission_source_id VARCHAR(60),
    payer_code VARCHAR(10),
    medical_specialty VARCHAR(50),
    FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id)
);

-- Table 4: diagnoses
CREATE TABLE diagnoses (
    diagnosis_id SERIAL PRIMARY KEY,
    encounter_id INT NOT NULL,
    diag_1 VARCHAR(10),
    diag_2 VARCHAR(10),
    diag_3 VARCHAR(10),
    number_diagnoses INT,
    FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id)
);

-- Table 5: medications
CREATE TABLE medications (
    medication_id SERIAL PRIMARY KEY,
    encounter_id INT NOT NULL,
    metformin VARCHAR(10),
    insulin VARCHAR(10),
    glipizide VARCHAR(10),
    glyburide VARCHAR(10),
    pioglitazone VARCHAR(10),
    rosiglitazone VARCHAR(10),
    FOREIGN KEY (encounter_id) REFERENCES encounters(encounter_id)
);