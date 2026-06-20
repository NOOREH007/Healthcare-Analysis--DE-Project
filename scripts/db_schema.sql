-- Drop existing tables in reverse order
DROP TABLE IF EXISTS medications;
DROP TABLE IF EXISTS diagnoses;
DROP TABLE IF EXISTS admissions;
DROP TABLE IF EXISTS encounters;
DROP TABLE IF EXISTS patients;

-- Table 1: patients (added age_encoded)
CREATE TABLE patients (
    patient_nbr INT PRIMARY KEY,
    race VARCHAR(50),
    gender VARCHAR(20),
    age VARCHAR(10),
    age_encoded INT,
    max_glu_serum VARCHAR(20),
    a1cresult VARCHAR(20)
);

-- Table 2: encounters (added readmitted_binary, medication_change_flag)
CREATE TABLE encounters (
    encounter_id INT PRIMARY KEY,
    patient_nbr INT NOT NULL,
    time_in_hospital INT,
    diabetesmed VARCHAR(3),
    change VARCHAR(3),
    readmitted VARCHAR(5),
    readmitted_binary INT,
    medication_change_flag INT,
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

-- Table 4: diagnoses (added diagnosis_complexity)
CREATE TABLE diagnoses (
    diagnosis_id SERIAL PRIMARY KEY,
    encounter_id INT NOT NULL,
    diag_1 VARCHAR(10),
    diag_2 VARCHAR(10),
    diag_3 VARCHAR(10),
    number_diagnoses INT,
    diagnosis_complexity VARCHAR(10),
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