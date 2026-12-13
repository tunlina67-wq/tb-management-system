-- TB Management System schema (SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE doctors (
    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    specialization TEXT,
    license_no TEXT UNIQUE,
    contact_info TEXT
);

CREATE TABLE patients (
        patient_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        phone_number TEXT,
        address TEXT,
        case_type TEXT,
        resistance_category TEXT,
        treatment_start_date TEXT,
        is_deleted INTEGER DEFAULT 0,
        UNIQUE(name, phone_number)
    );

CREATE TABLE drugs (
        drug_id INTEGER PRIMARY KEY,
        drug_name TEXT UNIQUE NOT NULL,
        category TEXT CHECK(category IN ('First-line','Second-line','New Drug')),
        dosage_form TEXT,
        side_effects TEXT,
        who_regimen_code TEXT
    );

CREATE TABLE regimens (
        regimen_id INTEGER PRIMARY KEY,
        regimen_name TEXT UNIQUE NOT NULL,
        duration_months INTEGER,
        resistance_target TEXT,
        description TEXT
    );

CREATE TABLE treatment_history (
            history_id INTEGER PRIMARY KEY,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER,
            regimen_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT,
            outcome TEXT,
            is_deleted INTEGER DEFAULT 0,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE RESTRICT,
            FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE SET NULL,
            FOREIGN KEY (regimen_id) REFERENCES regimens(regimen_id) ON DELETE RESTRICT,
            UNIQUE (patient_id, regimen_id, start_date)
        );

CREATE TABLE lab_results (
            lab_result_id INTEGER PRIMARY KEY,
            patient_id INTEGER NOT NULL,
            test_type TEXT NOT NULL,
            test_date TEXT NOT NULL,
            sputum_status TEXT,
            results TEXT,
            lab_technician TEXT,
            is_deleted INTEGER DEFAULT 0,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                ON DELETE RESTRICT ON UPDATE CASCADE,
            UNIQUE (patient_id, test_type, test_date)
        );

CREATE TABLE prescriptions (
        prescription_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_id INTEGER NOT NULL,
        drug_id INTEGER NOT NULL,
        dosage TEXT,
        duration_days INTEGER,
        date TEXT,
        is_deleted INTEGER DEFAULT 0,

        FOREIGN KEY(patient_id) REFERENCES patients(patient_id),
        FOREIGN KEY(doctor_id) REFERENCES doctors(doctor_id),
        FOREIGN KEY(drug_id) REFERENCES drugs(drug_id),

        UNIQUE(patient_id, drug_id, date)
    );

CREATE VIEW summary_drugs AS
    SELECT drug_id, drug_name, category
    FROM drugs;

CREATE VIEW summary_treatments AS
SELECT 
    th.history_id,
    p.name AS patient,
    d.name AS doctor,
    r.regimen_name,
    th.start_date,
    th.end_date,
    th.outcome
FROM treatment_history th
LEFT JOIN patients p ON p.patient_id = th.patient_id
LEFT JOIN doctors d ON d.doctor_id = th.doctor_id
LEFT JOIN regimens r ON r.regimen_id = th.regimen_id
WHERE th.is_deleted = 0;

CREATE VIEW summary_labresults AS
        SELECT 
            COUNT(*) AS total_tests,
            SUM(CASE WHEN sputum_status='Positive' THEN 1 ELSE 0 END) AS positive_tests,
            SUM(CASE WHEN sputum_status='Negative' THEN 1 ELSE 0 END) AS negative_tests,
            SUM(CASE WHEN sputum_status='Not Done' THEN 1 ELSE 0 END) AS notdone_tests
        FROM lab_results
        WHERE is_deleted = 0;

CREATE VIEW summary_lab_results AS
        SELECT lr.lab_result_id,
               p.name AS patient,
               lr.test_type,
               lr.test_date,
               lr.sputum_status,
               lr.results,
               lr.lab_technician
        FROM lab_results lr
        JOIN patients p ON p.patient_id = lr.patient_id
        WHERE lr.is_deleted = 0;
