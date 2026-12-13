# TB Case & Drug-Resistant TB Management System

A desktop application for managing tuberculosis (TB) cases, including drug-resistant TB (MDR, XDR, RR). It tracks patients, doctors, drugs, treatment regimens, treatment history, lab results and prescriptions. Built with **Python**, **CustomTkinter** and a normalized **SQLite** relational database.

> All data in `tb_database.db` is fictional sample data.

## Features
- **Full CRUD** for 7 modules: Patients, Doctors, Drugs, Regimens, Treatment History, Lab Results and Prescriptions
- **Search** on every module (by name, ID, phone, licence number, WHO code, outcome, etc.)
- **Soft delete with restore view:** deleted patients, treatments, lab results and prescriptions are archived (`is_deleted`) instead of erased, and can be viewed with a "Show Deleted" toggle
- **Data integrity rules**
  - Foreign keys with `ON DELETE RESTRICT` / `SET NULL`
  - UNIQUE constraints that stop duplicate patients, licence numbers, drugs, treatments, lab tests and prescriptions
  - CHECK constraint on drug category (First-line / Second-line / New Drug)
  - Blocks deleting doctors, drugs or regimens that are still linked to records
- **Reports dashboard:** patients by resistance category and case type, treatment outcomes, most-prescribed drugs, lab results summary, doctor workload and regimen usage
- **SQL views** for summary reporting
- **Built-in ER diagram viewer** and Light / Dark mode

## Database Design
![ER Diagram](ER_diagram_TB.png)

| Table | Purpose |
|---|---|
| `patients` | Patient details, case type, resistance category |
| `doctors` | Doctor details with unique licence number |
| `drugs` | TB drugs with category and WHO regimen code |
| `regimens` | Treatment regimens and duration |
| `treatment_history` | Links patient, doctor and regimen with dates and outcome |
| `lab_results` | Sputum tests and results per patient |
| `prescriptions` | Drugs prescribed to patients by doctors |

The full schema is in [`schema.sql`](schema.sql).

## Tech Stack
Python · CustomTkinter (GUI) · SQLite · SQL (joins, aggregates, views, constraints) · Pillow

## How to Run
```bash
pip install -r requirements.txt
python tb_management_app.py
```
Keep `tb_database.db` and `ER_diagram_TB.png` in the same folder as the script.

## Screenshots

| | |
|---|---|
| ![Screenshot 1](report.png) | ![Screenshot 2](report%20(2).png) |
| ![Screenshot 3](report3.png) | ![Screenshot 4](report4.png) |

## Author
**Tun Lin Aung** – [GitHub](https://github.com/tunlina67-wq)
_Add screenshots of the Patients page and the Reports page here._

## Author
**Tun Lin Aung** – [GitHub](https://github.com/tunlina67-wq)
