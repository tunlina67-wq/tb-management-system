# ===============================================================
# TB Management System - Full Version (Part 1)
# ===============================================================

import customtkinter as ctk
from tkinter import messagebox, ttk, END
import sqlite3
from PIL import Image, ImageTk
import os


# ===============================================================
# DATABASE CONNECTION HELPER
# ===============================================================
def get_connection():
    try:
        conn = sqlite3.connect("tb_database.db")
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn
    except Exception as e:
        messagebox.showerror("Database Error", f"Failed to connect:\n{e}")
        return None


# ===============================================================
# MAIN APPLICATION CLASS
# ===============================================================
class TBApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("TB Case & Drug-Resistant TB Management System")
        self.geometry("1150x700")
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_frame()

    # ===========================================================
    # SIDEBAR NAVIGATION
    # ===========================================================
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nswe")
        sidebar.grid_rowconfigure(9, weight=1)

        ctk.CTkLabel(sidebar, text="TB Management", font=("Arial Bold", 18)).grid(row=0, column=0, pady=20)

        buttons = [
            ("Patients", self.show_patients),
            ("Doctors", self.show_doctors),
            ("Drugs", self.show_drugs),
            ("Regimens", self.show_regimens),
            ("Treatment", self.show_treatment),
            ("Lab Results", self.show_lab_results),
            ("Prescriptions", self.show_prescriptions),
            ("Reports", self.show_reports),
            ("📈 ER Diagram", self.show_er_diagram)
        ]
        for i, (txt, cmd) in enumerate(buttons, 1):
            ctk.CTkButton(sidebar, text=txt, command=cmd, width=180).grid(row=i, column=0, pady=8, padx=10)

        ctk.CTkLabel(sidebar, text="Mode:").grid(row=10, column=0, pady=(30, 0))
        ctk.CTkOptionMenu(sidebar, values=["Light", "Dark", "System"],
                          command=ctk.set_appearance_mode).grid(row=11, column=0, pady=5)

    # ===========================================================
    # MAIN CONTENT FRAME
    # ===========================================================
    def create_main_frame(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        ctk.CTkLabel(self.main_frame, text="Welcome to TB Management System\nSelect a section from the sidebar.",
                     font=("Arial", 18), justify="center").pack(expand=True)

    def clear_main_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        # ===========================================================
    # PATIENT MANAGEMENT PAGE (with Search)
    # ===========================================================
    def show_patients(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="🧍 Patient Management", font=("Arial", 20)).pack(pady=10)

        # ===== SEARCH BAR =====
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        search_frame.pack(pady=(5, 5), padx=20, fill="x")

        self.patient_search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.patient_search_var, width=250,
                    placeholder_text="🔍 Search by Name, ID, or Phone").pack(side="left", padx=5)

        ctk.CTkButton(search_frame, text="Search", command=self.search_patients).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Show All", fg_color="gray",
                    command=lambda: self.load_patients()).pack(side="left", padx=5)

        # ===== SHOW DELETED TOGGLE =====
        toggle_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        toggle_frame.pack(anchor="w", padx=22, pady=(0, 5))

        self.show_deleted_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(toggle_frame, text="Show Deleted Patients",
                        variable=self.show_deleted_var,
                        command=lambda: self.load_patients()).pack(anchor="w")

        # ===== FORM SECTION =====
        form = ctk.CTkFrame(self.main_frame, corner_radius=10)
        form.pack(pady=10, fill="x", padx=20)

        labels = ["Name", "Age", "Gender", "Phone Number", "Address",
                "Case Type", "Resistance Category", "Treatment Start Date"]

        self.patient_entries = {}

        for i, label in enumerate(labels):
            ctk.CTkLabel(form, text=label).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            entry = ctk.CTkEntry(form, width=300)
            entry.grid(row=i, column=1, padx=10, pady=5, sticky="w")
            self.patient_entries[label.lower().replace(" ", "_")] = entry

        # ===== BUTTONS =====
        btns = ctk.CTkFrame(form)
        btns.grid(row=len(labels), column=0, columnspan=2, pady=10)

        ctk.CTkButton(btns, text="Add", command=self.add_patient).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update", fg_color="orange",
                    command=self.update_patient).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete", fg_color="red",
                    command=self.delete_patient).grid(row=0, column=2, padx=10)

        # ===== TABLE SECTION =====
        table_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)

        columns = ("ID", "Name", "Age", "Gender", "Phone", "Address", "Case Type", "Resistance", "Start Date")
        self.patient_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)

        for c in columns:
            self.patient_table.heading(c, text=c)
            self.patient_table.column(c, width=120 if c != "ID" else 60)

        self.patient_table.pack(fill="both", expand=True)
        self.patient_table.bind("<<TreeviewSelect>>", self.on_patient_select)

        # Load patients
        self.load_patients()



    def load_patients(self):
        show_deleted = self.show_deleted_var.get()

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT patient_id, name, age, gender, phone_number, address,
                case_type, resistance_category, treatment_start_date
            FROM patients
            WHERE is_deleted = ?
            ORDER BY patient_id ASC
        """, (1 if show_deleted else 0,))
        rows = cur.fetchall()
        conn.close()

        self.patient_table.delete(*self.patient_table.get_children())

        for row in rows:
            tag = "deleted" if show_deleted else "normal"
            self.patient_table.insert("", "end", values=row, tags=(tag,))

        self.patient_table.tag_configure("deleted", foreground="red")




    def add_patient(self):
        data = {k: e.get().strip() for k, e in self.patient_entries.items()}
    
        if not data["name"] or not data["phone_number"]:
            messagebox.showwarning("Missing Data", "Name and Phone Number are required.")
            return
    
        conn = get_connection()
        cur = conn.cursor()
    
        # check duplicate before insert
        cur.execute("""
            SELECT 1 FROM patients
            WHERE name = ? AND phone_number = ? AND is_deleted = 0
        """, (data["name"], data["phone_number"]))
    
        if cur.fetchone():
            messagebox.showerror(
                "Duplicate Patient",
                f"Patient '{data['name']}' with phone '{data['phone_number']}' already exists."
            )
            conn.close()
            return
    
        # insert
        cur.execute("""
            INSERT INTO patients (name, age, gender, phone_number, address, case_type, resistance_category, treatment_start_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, tuple(data.values()))
    
        conn.commit()
        conn.close()
        self.load_patients()
        messagebox.showinfo("Success", "Patient added successfully.")
    
        for e in self.patient_entries.values():
            e.delete(0, END)


    def update_patient(self):
        if not hasattr(self, "selected_patient_id"):
            messagebox.showwarning("Select", "Select a patient to update.")
            return

        data = {k: e.get().strip() for k, e in self.patient_entries.items()}

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE patients
            SET name=?, age=?, gender=?, phone_number=?, address=?,
                case_type=?, resistance_category=?, treatment_start_date=?
            WHERE patient_id=?
        """, (*data.values(), self.selected_patient_id))
        conn.commit()
        conn.close()

        self.load_patients()
        messagebox.showinfo("Updated", "Patient updated successfully.")


    def delete_patient(self):
        sel = self.patient_table.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a patient to delete.")
            return

        pid, name = self.patient_table.item(sel[0])["values"][0:2]

        if not messagebox.askyesno("Confirm", f"Soft delete patient '{name}' (ID {pid})?"):
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE patients SET is_deleted = 1 WHERE patient_id = ?", (pid,))
        conn.commit()
        conn.close()

        self.load_patients()
        messagebox.showinfo("Deleted", f"Patient '{name}' marked as deleted.")





    def on_patient_select(self, _event=None):
        sel = self.patient_table.selection()
        if not sel:
            return

        vals = self.patient_table.item(sel[0])["values"]

        # vals order: ID, Name, Age, Gender, Phone, Address, Case Type, Resistance, Start Date
        self.selected_patient_id = vals[0]

        self.patient_entries["name"].delete(0, END)
        self.patient_entries["name"].insert(0, vals[1])

        self.patient_entries["age"].delete(0, END)
        self.patient_entries["age"].insert(0, vals[2])

        self.patient_entries["gender"].delete(0, END)
        self.patient_entries["gender"].insert(0, vals[3])

        self.patient_entries["phone_number"].delete(0, END)
        self.patient_entries["phone_number"].insert(0, vals[4])   # FIXED

        self.patient_entries["address"].delete(0, END)
        self.patient_entries["address"].insert(0, vals[5])        # FIXED

        self.patient_entries["case_type"].delete(0, END)
        self.patient_entries["case_type"].insert(0, vals[6])

        self.patient_entries["resistance_category"].delete(0, END)
        self.patient_entries["resistance_category"].insert(0, vals[7])

        self.patient_entries["treatment_start_date"].delete(0, END)
        self.patient_entries["treatment_start_date"].insert(0, vals[8])


    def search_patients(self):
        keyword = self.patient_search_var.get().strip()
        if not keyword:
            self.load_patients()
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM patients
            WHERE is_deleted=0 AND (name LIKE ? OR phone_number LIKE ? OR CAST(patient_id AS TEXT) LIKE ?)
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
        rows = cur.fetchall()
        conn.close()
        self.patient_table.delete(*self.patient_table.get_children())
        for row in rows:
            self.patient_table.insert("", "end", values=row)
        if not rows:
            messagebox.showinfo("Search", "No patients found.")


    # ===========================================================
    # DOCTOR MANAGEMENT PAGE
    # ===========================================================
    def show_doctors(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="👨‍⚕️ Doctor Management", font=("Arial", 20)).pack(pady=10)

        # ===== SEARCH BAR =====
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        search_frame.pack(pady=(5, 5), padx=20, fill="x")

        self.doctor_search_var = ctk.StringVar()
        ctk.CTkEntry(
            search_frame,
            textvariable=self.doctor_search_var,
            width=250,
            placeholder_text="🔍 Search by Name or License No."
        ).pack(side="left", padx=5)

        ctk.CTkButton(search_frame, text="Search", command=self.search_doctors).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Show All", fg_color="gray", command=self.load_doctors).pack(side="left", padx=5)


        form = ctk.CTkFrame(self.main_frame)
        form.pack(pady=10, fill="x", padx=20)
        labels = ["Name", "Specialization", "License No.", "Contact Info"]
        self.doc_entries = {}
        for i, label in enumerate(labels):
            ctk.CTkLabel(form, text=label).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            entry = ctk.CTkEntry(form, width=300)
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.doc_entries[label.lower().replace(" ", "_").replace(".", "")] = entry

        btns = ctk.CTkFrame(form)
        btns.grid(row=len(labels), column=0, columnspan=2, pady=10)
        ctk.CTkButton(btns, text="Add", command=self.add_doctor).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update", fg_color="orange", command=self.update_doctor).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete", fg_color="red", command=self.delete_doctor).grid(row=0, column=2, padx=10)

        table_frame = ctk.CTkFrame(self.main_frame)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)
        cols = ("ID", "Name", "Specialization", "License No.", "Contact Info")
        self.doctor_table = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.doctor_table.heading(c, text=c)
            self.doctor_table.column(c, width=140 if c != "ID" else 70)
        self.doctor_table.pack(fill="both", expand=True)
        self.doctor_table.bind("<<TreeviewSelect>>", self.on_doctor_select)
        self.load_doctors()

    def add_doctor(self):
        d = {k: e.get().strip() for k, e in self.doc_entries.items()}

        # Basic required fields check
        if not d["name"] or not d["license_no"]:
            messagebox.showwarning("Input Error", "Name and License No. are required.")
            return

        try:
            with get_connection() as conn:
                cur = conn.cursor()
                # Insert attempt — license_no must be unique
                cur.execute("""
                    INSERT INTO doctors (name, specialization, license_no, contact_info)
                    VALUES (?, ?, ?, ?)
                """, (d["name"], d["specialization"], d["license_no"], d["contact_info"]))
                conn.commit()

            messagebox.showinfo("Success", "Doctor added successfully.")
            self.load_doctors()

            # Clear input fields
            for e in self.doc_entries.values():
                e.delete(0, END)

        except sqlite3.IntegrityError as e:
            if "UNIQUE" in str(e).upper():
                messagebox.showerror(
                    "Duplicate License Number",
                    f"License No. '{d['license_no']}' is already registered.\n"
                    "A doctor cannot have the same license number."
                )
            else:
                messagebox.showerror("Database Error", str(e))

        except Exception as ex:
            messagebox.showerror("Unexpected Error", str(ex))


    def load_doctors(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM doctors ORDER BY doctor_id ASC")
        rows = cur.fetchall()
        conn.close()
        self.doctor_table.delete(*self.doctor_table.get_children())
        for r in rows:
            self.doctor_table.insert("", "end", values=r)

    def on_doctor_select(self, _):
        sel = self.doctor_table.selection()
        if not sel:
            return
        vals = self.doctor_table.item(sel[0])["values"]
        self.selected_doctor_id = vals[0]
        mapping = list(self.doc_entries.keys())
        for k, v in zip(mapping, vals[1:]):
            self.doc_entries[k].delete(0, END)
            self.doc_entries[k].insert(0, v)

    def update_doctor(self):
        if not hasattr(self, "selected_doctor_id"):
            messagebox.showwarning("Select Doctor", "Please select a doctor to update.")
            return

        # Get updated values
        d = {k: e.get().strip() for k, e in self.doc_entries.items()}

        # Basic validation
        if not d["name"]:
            messagebox.showwarning("Missing Data", "Doctor name cannot be empty.")
            return

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE doctors
                SET name=?, specialization=?, license_no=?, contact_info=?
                WHERE doctor_id=?
            """, (d["name"], d["specialization"], d["license_no"], d["contact_info"], self.selected_doctor_id))

            conn.commit()
            messagebox.showinfo("Success", f"Doctor '{d['name']}' updated successfully.")

        except Exception as e:
            messagebox.showerror("Update Failed", f"An error occurred:\n{e}")

        finally:
            conn.close()
            self.load_doctors()


    def delete_doctor(self):
        sel = self.doctor_table.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a doctor row to delete.")
            return

        vals = self.doctor_table.item(sel[0])["values"]
        doc_id, doc_name = vals[0], vals[1]

        conn = get_connection()
        cur = conn.cursor()

        # Check if doctor has linked prescriptions or treatments
        cur.execute("""
            SELECT 
                (SELECT COUNT(*) FROM prescriptions WHERE doctor_id = ?) AS pres_count,
                (SELECT COUNT(*) FROM treatment_history WHERE doctor_id = ?) AS treat_count;
        """, (doc_id, doc_id))
        pres_count, treat_count = cur.fetchone()

        if pres_count > 0 or treat_count > 0:
            messagebox.showwarning(
                "Cannot Delete Doctor",
                f"Dr. {doc_name} cannot be deleted because they are linked to existing records:\n\n"
                f"• Prescriptions: {pres_count}\n"
                f"• Treatment Records: {treat_count}\n\n"
                "You must reassign or remove those records first."
            )
            conn.close()
            return

        # Confirm delete
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete Dr. {doc_name} (ID {doc_id})?"
        )
        if not confirm:
            conn.close()
            return

        # Safe to delete
        try:
            cur.execute("DELETE FROM doctors WHERE doctor_id = ?", (doc_id,))
            conn.commit()
            messagebox.showinfo("Deleted", f"Dr. {doc_name} deleted successfully.")
            self.load_doctors()
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Error", f"Could not delete doctor:\n{e}")
        finally:
            conn.close()

    def search_doctors(self):
        keyword = self.doctor_search_var.get().strip()
        if not keyword:
            self.load_doctors()
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT doctor_id, name, specialization, license_no, contact_info
            FROM doctors
            WHERE name LIKE ? OR license_no LIKE ?
            ORDER BY doctor_id ASC
        """, (f"%{keyword}%", f"%{keyword}%"))

        rows = cur.fetchall()
        conn.close()

        # Clear existing rows and insert filtered results
        self.doctor_table.delete(*self.doctor_table.get_children())
        for row in rows:
            self.doctor_table.insert("", "end", values=row)

        if not rows:
            messagebox.showinfo("Search Result", "No matching doctor found.")




    # ===========================================================
    # DRUG MANAGEMENT PAGE
    # ===========================================================
    def show_drugs(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="💊 Drug Management", font=("Arial", 20)).pack(pady=10)
##
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        search_frame.pack(pady=(5, 5), padx=20, fill="x")

        self.drug_search_var = ctk.StringVar()
        ctk.CTkEntry(
            search_frame,
            textvariable=self.drug_search_var,
            width=250,
            placeholder_text="🔍 Search by Drug Name or WHO Code"
        ).pack(side="left", padx=5)

        ctk.CTkButton(search_frame, text="Search", command=self.search_drugs).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Show All", fg_color="gray", command=self.load_drugs).pack(side="left", padx=5)
##
        form = ctk.CTkFrame(self.main_frame)
        form.pack(pady=10, fill="x", padx=20)
        labels = ["Drug Name", "Category", "Dosage Form", "Side Effects", "WHO Regimen Code"]
        self.drug_entries = {}
        for i, label in enumerate(labels):
            ctk.CTkLabel(form, text=label).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            entry = ctk.CTkEntry(form, width=300)
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.drug_entries[label.lower().replace(" ", "_")] = entry

        btns = ctk.CTkFrame(form)
        btns.grid(row=len(labels), column=0, columnspan=2, pady=10)
        ctk.CTkButton(btns, text="Add", command=self.add_drug).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update", fg_color="orange", command=self.update_drug).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete", fg_color="red", command=self.delete_drug).grid(row=0, column=2, padx=10)

        table_frame = ctk.CTkFrame(self.main_frame)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)
        cols = ("ID", "Drug Name", "Category", "Dosage Form", "Side Effects", "WHO Code")
        self.drug_table = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.drug_table.heading(c, text=c)
            self.drug_table.column(c, width=140 if c != "ID" else 70)
        self.drug_table.pack(fill="both", expand=True)
        self.drug_table.bind("<<TreeviewSelect>>", self.on_drug_select)
        self.load_drugs()

    def add_drug(self):
        d = {k: e.get().strip() for k, e in self.drug_entries.items()}
    
        if not d["drug_name"]:
            messagebox.showwarning("Missing Data", "Drug Name is required.")
            return
    
        valid_categories = ["First-line", "Second-line", "New Drug"]
        if d["category"] not in valid_categories:
            messagebox.showwarning("Invalid Category", f"Category must be: {', '.join(valid_categories)}")
            return
    
        conn = get_connection()
        cur = conn.cursor()
    
        # duplicate check
        cur.execute("SELECT 1 FROM drugs WHERE drug_name = ?", (d["drug_name"],))
        if cur.fetchone():
            messagebox.showerror("Duplicate Drug", f"Drug '{d['drug_name']}' already exists.")
            conn.close()
            return
    
        cur.execute("""
            INSERT INTO drugs (drug_name, category, dosage_form, side_effects, who_regimen_code)
            VALUES (?, ?, ?, ?, ?)
        """, (d["drug_name"], d["category"], d["dosage_form"], d["side_effects"], d["who_regimen_code"]))
    
        conn.commit()
        conn.close()
        self.load_drugs()
        messagebox.showinfo("Success", "Drug added successfully.")
    
        for e in self.drug_entries.values():
            e.delete(0, END)


    def load_drugs(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM drugs ORDER BY drug_id ASC")
        rows = cur.fetchall()
        conn.close()
        self.drug_table.delete(*self.drug_table.get_children())
        for r in rows:
            self.drug_table.insert("", "end", values=r)

    def on_drug_select(self, _):
        sel = self.drug_table.selection()
        if not sel:
            return
        vals = self.drug_table.item(sel[0])["values"]
        self.selected_drug_id = vals[0]
        for k, v in zip(self.drug_entries.keys(), vals[1:]):
            self.drug_entries[k].delete(0, END)
            self.drug_entries[k].insert(0, v)

    def update_drug(self):
        if not hasattr(self, "selected_drug_id"):
            messagebox.showwarning("Select", "Select a drug to update.")
            return

        # Read form values
        d = {k: e.get().strip() for k, e in self.drug_entries.items()}

        # Basic validation
        if not d["drug_name"] or not d["category"]:
            messagebox.showwarning("Missing Data", "Drug Name and Category are required.")
            return

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE drugs 
                SET drug_name=?, category=?, dosage_form=?, side_effects=?, who_regimen_code=?
                WHERE drug_id=?
            """, (*d.values(), self.selected_drug_id))

            conn.commit()

            if cur.rowcount > 0:
                messagebox.showinfo("Success", f"Drug ID {self.selected_drug_id} updated successfully.")
            else:
                messagebox.showwarning("No Change", "No records were updated.")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update drug:\n{e}")

        finally:
            conn.close()
            self.load_drugs()


    def delete_drug(self):
        sel = self.drug_table.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a drug to delete.")
            return

        vals = self.drug_table.item(sel[0])["values"]
        did, drug_name = vals[0], vals[1]

        conn = get_connection()
        cur = conn.cursor()

        # 🔍 Check if drug is used in prescriptions
        cur.execute("SELECT COUNT(*) FROM prescriptions WHERE drug_id=?", (did,))
        pres_count = cur.fetchone()[0]

        if pres_count > 0:
            messagebox.showwarning(
                "Cannot Delete Drug",
                f"'{drug_name}' cannot be deleted because it is used in:\n"
                f"• {pres_count} prescription(s)\n\n"
                "To maintain clinical safety and referential integrity, "
                "drugs used in patient records cannot be removed."
            )
            conn.close()
            return

        # If no linked records, confirm delete
        confirm = messagebox.askyesno("Confirm Delete", f"Delete drug '{drug_name}' (ID {did})?")
        if not confirm:
            conn.close()
            return

        # Safe delete
        try:
            cur.execute("DELETE FROM drugs WHERE drug_id=?", (did,))
            conn.commit()
            messagebox.showinfo("Deleted", f"Drug '{drug_name}' deleted successfully.")
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Error", f"Cannot delete drug:\n{e}")
        finally:
            conn.close()

        self.load_drugs()

    def search_drugs(self):
        keyword = self.drug_search_var.get().strip()
        if not keyword:
            self.load_drugs()
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT drug_id, drug_name, category, dosage_form, side_effects, who_regimen_code
            FROM drugs
            WHERE drug_name LIKE ? OR who_regimen_code LIKE ?
            ORDER BY drug_id ASC
        """, (f"%{keyword}%", f"%{keyword}%"))

        rows = cur.fetchall()
        conn.close()

        # Refresh table
        self.drug_table.delete(*self.drug_table.get_children())
        for row in rows:
            self.drug_table.insert("", "end", values=row)

        if not rows:
            messagebox.showinfo("Search", "No matching drug found.")


        # ===========================================================
    # REGIMEN MANAGEMENT PAGE
    # ===========================================================
    def show_regimens(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="💊 Regimen Management", font=("Arial", 20)).pack(pady=10)

        # ===== SEARCH BAR =====
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        search_frame.pack(pady=(5, 5), padx=20, fill="x")

        self.regimen_search_var = ctk.StringVar()

        ctk.CTkEntry(
            search_frame,
            textvariable=self.regimen_search_var,
            width=250,
            placeholder_text="🔍 Search by Regimen Name or Resistance"
        ).pack(side="left", padx=5)

        ctk.CTkButton(search_frame, text="Search", command=self.search_regimen).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Show All", fg_color="gray", command=self.load_regimens).pack(side="left", padx=5)


        

        form = ctk.CTkFrame(self.main_frame)
        form.pack(pady=10, fill="x", padx=20)
        labels = ["Regimen Name", "Duration (Months)", "Resistance Target", "Description"]
        self.reg_entries = {}
        for i, lbl in enumerate(labels):
            ctk.CTkLabel(form, text=lbl).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            e = ctk.CTkEntry(form, width=350)
            e.grid(row=i, column=1, padx=10, pady=5)
            self.reg_entries[lbl.lower().replace(" ", "_").replace("(", "").replace(")", "")] = e

        btns = ctk.CTkFrame(form)
        btns.grid(row=len(labels), column=0, columnspan=2, pady=10)
        ctk.CTkButton(btns, text="Add", command=self.add_regimen).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update", fg_color="orange", command=self.update_regimen).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete", fg_color="red", command=self.delete_regimen).grid(row=0, column=2, padx=10)

        table_frame = ctk.CTkFrame(self.main_frame)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)
        cols = ("ID", "Regimen Name", "Duration", "Resistance", "Description")
        self.regimen_table = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.regimen_table.heading(c, text=c)
            self.regimen_table.column(c, width=160 if c != "ID" else 70)
        self.regimen_table.pack(fill="both", expand=True)
        self.regimen_table.bind("<<TreeviewSelect>>", self.on_regimen_select)
        self.load_regimens()

    def add_regimen(self):
        d = {k: e.get().strip() for k, e in self.reg_entries.items()}
    
        if not d["regimen_name"]:
            messagebox.showwarning("Missing Data", "Regimen Name is required.")
            return
    
        conn = get_connection()
        cur = conn.cursor()
    
        # duplicate check
        cur.execute("SELECT 1 FROM regimens WHERE regimen_name = ?", (d["regimen_name"],))
        if cur.fetchone():
            messagebox.showerror("Duplicate Regimen", f"Regimen '{d['regimen_name']}' already exists.")
            conn.close()
            return
    
        cur.execute("""
            INSERT INTO regimens (regimen_name, duration_months, resistance_target, description)
            VALUES (?, ?, ?, ?)
        """, (d["regimen_name"], d["duration_months"], d["resistance_target"], d["description"]))
    
        conn.commit()
        conn.close()
        self.load_regimens()
        messagebox.showinfo("Success", "Regimen added successfully.")
    
        for e in self.reg_entries.values():
            e.delete(0, END)


    def load_regimens(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM regimens ORDER BY regimen_id ASC")
        rows = cur.fetchall()
        conn.close()
        self.regimen_table.delete(*self.regimen_table.get_children())
        for r in rows:
            self.regimen_table.insert("", "end", values=r)

    def on_regimen_select(self, _):
        sel = self.regimen_table.selection()
        if not sel:
            return
        vals = self.regimen_table.item(sel[0])["values"]
        self.selected_regimen_id = vals[0]
        for k, v in zip(self.reg_entries.keys(), vals[1:]):
            self.reg_entries[k].delete(0, END)
            self.reg_entries[k].insert(0, v)

    def update_regimen(self):
        if not hasattr(self, "selected_regimen_id"):
            messagebox.showwarning("Select", "Select a regimen to update.")
            return

        # Gather form data
        d = {k: e.get().strip() for k, e in self.reg_entries.items()}

        # Basic validation
        if not d["regimen_name"] or not d["duration_months"]:
            messagebox.showwarning("Missing Data", "Regimen name and duration are required.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE regimens
                SET regimen_name = ?, duration_months = ?, resistance_target = ?, description = ?
                WHERE regimen_id = ?
            """, (d["regimen_name"], d["duration_months"], d["resistance_target"], d["description"], self.selected_regimen_id))

            conn.commit()

            # Reload data
            self.load_regimens()

            # Success notification
            messagebox.showinfo("Success", f"Regimen ID {self.selected_regimen_id} updated successfully!")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update regimen:\n{e}")

        finally:
            conn.close()


    def delete_regimen(self):
        sel = self.regimen_table.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a regimen to delete.")
            return

        rid, regimen_name = self.regimen_table.item(sel[0])["values"][0:2]

        conn = get_connection()
        cur = conn.cursor()

        # Check if regimen is used in treatment history
        cur.execute("SELECT COUNT(*) FROM treatment_history WHERE regimen_id = ?", (rid,))
        linked_count = cur.fetchone()[0]

        if linked_count > 0:
            messagebox.showwarning(
                "Cannot Delete",
                f"Regimen '{regimen_name}' cannot be deleted because it is used in:\n"
                f"• {linked_count} treatment record(s)\n\n"
                "You must update or delete those treatment records first."
            )
            conn.close()
            return

        # Confirm deletion
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete regimen '{regimen_name}'?"
        ):
            conn.close()
            return

        # Perform delete
        try:
            cur.execute("DELETE FROM regimens WHERE regimen_id = ?", (rid,))
            conn.commit()
            messagebox.showinfo("Deleted", f"Regimen '{regimen_name}' deleted successfully.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

        self.load_regimens()

    def search_regimen(self):
        keyword = self.regimen_search_var.get().strip()

        if not keyword:
            self.load_regimens()
            return

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT regimen_id, regimen_name, duration_months, resistance_target, description
            FROM regimens
            WHERE regimen_name LIKE ? OR resistance_target LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%"))

        rows = cur.fetchall()
        conn.close()

        # Clear existing rows
        self.regimen_table.delete(*self.regimen_table.get_children())

        # Load results
        for row in rows:
            self.regimen_table.insert("", "end", values=row)

        if not rows:
            messagebox.showinfo("Search", "No matching regimen found.")




    # ===========================================================
    # TREATMENT HISTORY MANAGEMENT PAGE (with Search)
    # ===========================================================
    def show_treatment(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="🧾 Treatment Management", font=("Arial", 20)).pack(pady=10)

        # ===== Search Bar =====
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        search_frame.pack(pady=5, padx=20, fill="x")
        self.treat_search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.treat_search_var, width=250,
                    placeholder_text="🔍 Search by Patient, Doctor, or Outcome").pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Search", command=self.search_treatments).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Show All", fg_color="gray",
                    command=lambda: self.load_treatments(show_deleted=self.show_deleted_treat.get())).pack(side="left", padx=5)

        # ===== Dropdown Data =====
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT patient_id, name FROM patients WHERE is_deleted = 0")
        self.patient_list = [f"{pid} - {n}" for pid, n in cur.fetchall()]

        cur.execute("SELECT doctor_id, name FROM doctors")
        self.doctor_list = [f"{did} - {n}" for did, n in cur.fetchall()]

        cur.execute("SELECT regimen_id, regimen_name FROM regimens ORDER BY CAST(regimen_id AS INTEGER) ASC")
        self.regimen_list = [f"{rid} - {n}" for rid, n in cur.fetchall()]
        conn.close()

        # ===== Form =====
        form = ctk.CTkFrame(self.main_frame)
        form.pack(pady=10, fill="x", padx=20)

        ctk.CTkLabel(form, text="Patient").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.patient_menu = ctk.CTkOptionMenu(form, values=self.patient_list or ["None"])
        self.patient_menu.grid(row=0, column=1, padx=10, pady=5)

        ctk.CTkLabel(form, text="Doctor").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.doctor_menu = ctk.CTkOptionMenu(form, values=self.doctor_list or ["None"])
        self.doctor_menu.grid(row=1, column=1, padx=10, pady=5)

        ctk.CTkLabel(form, text="Regimen").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.regimen_menu = ctk.CTkOptionMenu(form, values=self.regimen_list or ["None"])
        self.regimen_menu.grid(row=2, column=1, padx=10, pady=5)

        labels = ["Start Date (YYYY-MM-DD)", "End Date (YYYY-MM-DD)", "Outcome"]
        self.treat_entries = {}
        for i, lbl in enumerate(labels, start=3):
            ctk.CTkLabel(form, text=lbl).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            e = ctk.CTkEntry(form, width=250)
            e.grid(row=i, column=1, padx=10, pady=5)
            self.treat_entries[lbl.lower().replace(" ", "_").replace("(", "").replace(")", "")] = e

        # ===== Buttons =====
        btns = ctk.CTkFrame(form)
        btns.grid(row=6, column=0, columnspan=2, pady=10)
        ctk.CTkButton(btns, text="Add", command=self.add_treatment).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update", fg_color="orange", command=self.update_treatment).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete", fg_color="red", command=self.delete_treatment).grid(row=0, column=2, padx=10)

        # ===== Soft Delete Toggle =====
        self.show_deleted_treat = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self.main_frame, text="Show Deleted Records",
            variable=self.show_deleted_treat,
            command=lambda: self.load_treatments(show_deleted=self.show_deleted_treat.get())
        ).pack(pady=(5, 0))

        # ===== Table =====
        table_frame = ctk.CTkFrame(self.main_frame)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)
        cols = ("ID", "Patient", "Doctor", "Regimen", "Start Date", "End Date", "Outcome")
        self.treat_table = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)

        for c in cols:
            self.treat_table.heading(c, text=c)
            self.treat_table.column(c, width=140 if c != "ID" else 60)

        self.treat_table.pack(fill="both", expand=True)
        self.treat_table.bind("<<TreeviewSelect>>", self.on_treatment_select)

        self.load_treatments(show_deleted=False)


    def add_treatment(self):
        conn = get_connection()
        if conn is None:
            return
        cur = conn.cursor()

        try:
            # Extract selected IDs
            patient_id = int(self.patient_menu.get().split(" - ")[0])
            doctor_id = int(self.doctor_menu.get().split(" - ")[0])
            regimen_id = int(self.regimen_menu.get().split(" - ")[0])

            # Correct dictionary keys
            start_date = self.treat_entries["start_date_yyyy-mm-dd"].get().strip()
            end_date = self.treat_entries["end_date_yyyy-mm-dd"].get().strip()
            outcome = self.treat_entries["outcome"].get().strip()

            # Validate required field
            if not start_date:
                messagebox.showwarning("Missing Data", "Start date is required.")
                return

            # Duplicate prevention rule
            cur.execute("""
                SELECT COUNT(*)
                FROM treatment_history
                WHERE patient_id = ? AND regimen_id = ? AND start_date = ? AND is_deleted = 0
            """, (patient_id, regimen_id, start_date))

            if cur.fetchone()[0] > 0:
                messagebox.showwarning(
                    "Duplicate Treatment",
                    "This patient already has treatment with the same regimen and start date."
                )
                return

            # Insert if valid
            cur.execute("""
                INSERT INTO treatment_history (patient_id, doctor_id, regimen_id, start_date, end_date, outcome)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (patient_id, doctor_id, regimen_id, start_date, end_date, outcome))

            conn.commit()
            messagebox.showinfo("Success", "Treatment added successfully.")
            self.load_treatments()

            for entry in self.treat_entries.values():
                entry.delete(0, END)

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

        finally:
            conn.close()



    def load_treatments(self, show_deleted=False):
        conn = get_connection()
        cur = conn.cursor()
        query = """
            SELECT th.history_id,
                p.patient_id || ' - ' || p.name AS patient,
                d.doctor_id || ' - ' || d.name AS doctor,
                r.regimen_id || ' - ' || r.regimen_name AS regimen,
                th.start_date,
                th.end_date,
                th.outcome
            FROM treatment_history th
            JOIN patients p ON th.patient_id = p.patient_id
            LEFT JOIN doctors d ON th.doctor_id = d.doctor_id
            JOIN regimens r ON th.regimen_id = r.regimen_id
            WHERE th.is_deleted = ?
            ORDER BY th.history_id ASC
        """
        cur.execute(query, (1 if show_deleted else 0,))
        rows = cur.fetchall()
        conn.close()

        self.treat_table.delete(*self.treat_table.get_children())
        for row in rows:
            tag = "deleted" if show_deleted else ""
            self.treat_table.insert("", "end", values=row, tags=(tag,))
        self.treat_table.tag_configure("deleted", foreground="red")



    def search_treatments(self):
        kw = self.treat_search_var.get().strip()
        if not kw:
            self.load_treatments()
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT th.history_id, p.name, d.name, r.regimen_name, th.start_date, th.end_date, th.outcome
            FROM treatment_history th
            LEFT JOIN patients p ON th.patient_id = p.patient_id
            LEFT JOIN doctors d ON th.doctor_id = d.doctor_id
            LEFT JOIN regimens r ON th.regimen_id = r.regimen_id
            WHERE th.is_deleted=0 AND (
                p.name LIKE ? OR d.name LIKE ? OR r.regimen_name LIKE ? OR th.outcome LIKE ?
            )
        """, (f"%{kw}%", f"%{kw}%", f"%{kw}%", f"%{kw}%"))
        rows = cur.fetchall()
        conn.close()
        self.treat_table.delete(*self.treat_table.get_children())
        for r in rows:
            self.treat_table.insert("", "end", values=r)
        if not rows:
            messagebox.showinfo("Search", f"No matching treatments found for '{kw}'.")

    def on_treatment_select(self, event):
        selected = self.treat_table.focus()
        if not selected:
            return

        values = self.treat_table.item(selected, "values")
        if not values:
            return

        # Save selected ID
        self.selected_treat_id = values[0]

        # Extract correct values
        start_date = values[4]
        end_date = values[5]
        outcome = values[6]

        # Fill form fields
        self.treat_entries["start_date_yyyy-mm-dd"].delete(0, "end")
        self.treat_entries["start_date_yyyy-mm-dd"].insert(0, start_date)

        self.treat_entries["end_date_yyyy-mm-dd"].delete(0, "end")
        self.treat_entries["end_date_yyyy-mm-dd"].insert(0, end_date)

        self.treat_entries["outcome"].delete(0, "end")
        self.treat_entries["outcome"].insert(0, outcome)


    def update_treatment(self):
        if not hasattr(self, "selected_treat_id"):
            messagebox.showwarning("Select Required", "Please select a treatment record first.")
            return

        # Extract values
        try:
            pid = int(self.patient_menu.get().split(" - ")[0])
            did = int(self.doctor_menu.get().split(" - ")[0])
            rid = int(self.regimen_menu.get().split(" - ")[0])
        except:
            messagebox.showerror("Input Error", "Invalid patient/doctor/regimen selection.")
            return

        d = {k: e.get().strip() for k, e in self.treat_entries.items()}
        start_date = d["start_date_yyyy-mm-dd"]
        end_date = d["end_date_yyyy-mm-dd"]
        outcome = d["outcome"]

        # Basic validation
        if not start_date:
            messagebox.showwarning("Input Error", "Start date must not be empty.")
            return

        if end_date and end_date < start_date:
            messagebox.showwarning("Invalid Date", "End date cannot be earlier than start date.")
            return

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                UPDATE treatment_history
                SET patient_id = ?, doctor_id = ?, regimen_id = ?, start_date = ?, end_date = ?, outcome = ?
                WHERE history_id = ?
            """, (pid, did, rid, start_date, end_date, outcome, self.selected_treat_id))
            
            conn.commit()
            messagebox.showinfo("Success", "Treatment record updated successfully.")

        except sqlite3.IntegrityError:
            messagebox.showerror("Update Failed",
                                "A treatment with the same patient, regimen, and start date already exists.\n"
                                "Please choose different values.")

        finally:
            conn.close()
            self.load_treatments()




    def delete_treatment(self):
        sel = self.treat_table.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a treatment to delete.")
            return

        tid = self.treat_table.item(sel[0])["values"][0]

        confirm = messagebox.askyesno("Confirm Delete", f"Mark treatment ID {tid} as deleted?")
        if not confirm:
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE treatment_history SET is_deleted = 1 WHERE history_id = ?", (tid,))
        conn.commit()
        conn.close()

        self.load_treatments(show_deleted=self.show_deleted_treat.get())
        messagebox.showinfo("Deleted", f"Treatment record ID {tid} has been archived (soft deleted).")


        # ===========================================================
    # LAB RESULTS MANAGEMENT PAGE (with Search + Soft Delete)
    # ===========================================================
    def show_lab_results(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="🧪 Lab Results Management", font=("Arial", 20)).pack(pady=10)

        # ===== SEARCH BAR =====
        search_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        search_frame.pack(pady=5, padx=20, fill="x")
        self.lab_search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.lab_search_var, width=250,
                    placeholder_text="🔍 Search by Patient ID, Test Type, or Technician").pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Search", command=self.search_lab_results).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Show All", fg_color="gray",
                    command=self.load_lab_results).pack(side="left", padx=5)

        # ===== FORM SECTION =====
        form = ctk.CTkFrame(self.main_frame)
        form.pack(pady=10, fill="x", padx=20)

        # Dropdown: Patients (ID - Name)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT patient_id, name FROM patients WHERE is_deleted = 0 ORDER BY name ASC")
        patient_options = [f"{pid} - {name}" for pid, name in cur.fetchall()]
        conn.close()

        ctk.CTkLabel(form, text="Patient").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.lab_patient_menu = ctk.CTkOptionMenu(form, values=patient_options or ["None"])
        self.lab_patient_menu.grid(row=0, column=1, padx=10, pady=5)

        # Other form fields
        fields = ["Test Type", "Test Date (YYYY-MM-DD)", "Sputum Status", "Results", "Technician"]
        self.lab_entries = {}
        for i, lbl in enumerate(fields, start=1):
            ctk.CTkLabel(form, text=lbl).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            if lbl == "Sputum Status":
                e = ctk.CTkOptionMenu(form, values=["Positive", "Negative", "Not Done"])
            else:
                e = ctk.CTkEntry(form, width=300)
            e.grid(row=i, column=1, padx=10, pady=5)
            self.lab_entries[lbl.lower().replace(" ", "_").replace("(", "").replace(")", "")] = e

        # ===== ACTION BUTTONS =====
        btns = ctk.CTkFrame(form)
        btns.grid(row=len(fields)+1, column=0, columnspan=2, pady=10)
        ctk.CTkButton(btns, text="Add", command=self.add_lab_result).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update", fg_color="orange", command=self.update_lab_result).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete", fg_color="red", command=self.delete_lab_result).grid(row=0, column=2, padx=10)

        # ===== SHOW DELETED TOGGLE =====
        self.show_deleted_labs = ctk.BooleanVar(value=False)
        toggle_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        toggle_frame.pack(pady=(5, 0))
        ctk.CTkCheckBox(toggle_frame, text="Show Deleted Results",
                        variable=self.show_deleted_labs,
                        command=lambda: self.load_lab_results(show_deleted=self.show_deleted_labs.get())).pack()

        # ===== RESULTS TABLE =====
        table_frame = ctk.CTkFrame(self.main_frame)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)

        cols = ("ID", "Patient", "Test Type", "Test Date", "Sputum Status", "Results", "Technician")
        self.lab_table = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.lab_table.heading(c, text=c)
            self.lab_table.column(c, width=140 if c != "ID" else 60)

        self.lab_table.pack(fill="both", expand=True)
        self.lab_table.bind("<<TreeviewSelect>>", self.on_lab_select)

        self.load_lab_results()


    # ===========================================================
    # LAB CRUD OPERATIONS
    # ===========================================================
    def add_lab_result(self):
        # Extract patient_id from dropdown (format: "1 - John Miller")
        try:
            pid = int(self.lab_patient_menu.get().split(" - ")[0])
        except:
            messagebox.showerror("Error", "Invalid patient selection!")
            return

        # Get field data safely
        d = {}
        for key, widget in self.lab_entries.items():
            try:
                d[key] = widget.get().strip()
            except:
                d[key] = ""

        # Field presence validation
        if not d.get("test_type"):
            messagebox.showwarning("Input Error", "Test type is required.")
            return

        if not d.get("test_date_yyyy-mm-dd"):
            messagebox.showwarning("Input Error", "Test date is required.")
            return

        # Allow optional fields
        sputum = d.get("sputum_status", "")
        result_val = d.get("results", "")
        tech = d.get("lab_technician", d.get("technician", ""))  # <— FIXED flexible key


        conn = get_connection()
        cur = conn.cursor()

        # --------------------------
        # Prevent Duplicate Insert
        # --------------------------
        cur.execute("""
            SELECT 1 FROM lab_results
            WHERE patient_id=? AND test_type=? AND test_date=? AND is_deleted=0
        """, (pid, d["test_type"], d["test_date_yyyy-mm-dd"]))

        if cur.fetchone():
            messagebox.showwarning(
                "Duplicate Entry Prevented",
                f"A lab result already exists for:\n\n"
                f"Patient ID: {pid}\n"
                f"Test Type: {d['test_type']}\n"
                f"Test Date: {d['test_date_yyyy-mm-dd']}\n\n"
                f"You may update the existing record instead."
            )
            conn.close()
            return

        # --------------------------
        # Insert New Lab Record
        # --------------------------
        try:
            cur.execute("""
                INSERT INTO lab_results 
                (patient_id, test_type, test_date, sputum_status, results, lab_technician)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (pid, d["test_type"], d["test_date_yyyy-mm-dd"], sputum, result_val, tech))

            conn.commit()
            messagebox.showinfo("Success", "Lab result added successfully!")
            self.load_lab_results()

            # Clear entries
            for widget in self.lab_entries.values():
                try:
                    widget.delete(0, END)
                except:
                    pass

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Constraint",
                "This record is already stored as per unique constraint."
            )

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

        finally:
            conn.close()



    def load_lab_results(self, show_deleted=False):
        conn = get_connection()
        cur = conn.cursor()
        query = """
            SELECT 
                lr.lab_result_id,
                lr.patient_id || ' - ' || p.name AS patient_display,
                lr.test_type,
                lr.test_date,
                lr.sputum_status,
                lr.results,
                lr.lab_technician
            FROM lab_results lr
            JOIN patients p ON p.patient_id = lr.patient_id
            WHERE lr.is_deleted = ?
            ORDER BY lr.lab_result_id ASC;
        """
        cur.execute(query, (1 if show_deleted else 0,))
        rows = cur.fetchall()
        conn.close()

        self.lab_table.delete(*self.lab_table.get_children())
        for row in rows:
            tag = "deleted" if show_deleted else ""
            self.lab_table.insert("", "end", values=row, tags=(tag,))

        self.lab_table.tag_configure("deleted", foreground="red")



    def search_lab_results(self):
        kw = self.lab_search_var.get().strip()
        if not kw:
            self.load_lab_results()
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT l.lab_result_id, p.name, l.test_type, l.test_date, l.sputum_status, l.results, l.lab_technician
            FROM lab_results l
            LEFT JOIN patients p ON l.patient_id = p.patient_id
            WHERE l.is_deleted = 0 AND (
                p.name LIKE ? OR l.test_type LIKE ? OR l.lab_technician LIKE ? OR l.results LIKE ?
            )
        """, (f"%{kw}%", f"%{kw}%", f"%{kw}%", f"%{kw}%"))
        rows = cur.fetchall()
        conn.close()
        self.lab_table.delete(*self.lab_table.get_children())
        for r in rows:
            self.lab_table.insert("", "end", values=r)
        if not rows:
            messagebox.showinfo("Search", f"No matching lab results found for '{kw}'.")

    def on_lab_select(self, _):
        sel = self.lab_table.selection()
        if not sel:
            return
        vals = self.lab_table.item(sel[0])["values"]
        self.selected_lab_id = vals[0]
        self.lab_entries["test_type"].delete(0, END)
        self.lab_entries["test_type"].insert(0, vals[2])
        self.lab_entries["test_date_yyyy-mm-dd"].delete(0, END)
        self.lab_entries["test_date_yyyy-mm-dd"].insert(0, vals[3])
        self.lab_entries["sputum_status"].set(vals[4])
        self.lab_entries["results"].delete(0, END)
        self.lab_entries["results"].insert(0, vals[5])
        self.lab_entries["technician"].delete(0, END)
        self.lab_entries["technician"].insert(0, vals[6])

    def update_lab_result(self):
        if not hasattr(self, "selected_lab_id"):
            messagebox.showwarning("Select", "Select a lab result to update.")
            return
        pid = int(self.lab_patient_menu.get().split(" - ")[0])
        d = {k: (e.get() if isinstance(e, ctk.CTkEntry) else e.get()) for k, e in self.lab_entries.items()}
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE lab_results
            SET patient_id=?, test_type=?, test_date=?, sputum_status=?, results=?, lab_technician=?
            WHERE lab_result_id=?
        """, (pid, d["test_type"], d["test_date_yyyy-mm-dd"], d["sputum_status"],
              d["results"], d["technician"], self.selected_lab_id))
        conn.commit()
        conn.close()
        self.load_lab_results()
        messagebox.showinfo("Updated", f"Lab result ID {self.selected_lab_id} updated successfully.")

    def delete_lab_result(self):
        sel = self.lab_table.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a lab result to delete.")
            return

        vals = self.lab_table.item(sel[0])["values"]
        rid, patient_name = vals[0], vals[1]

        conn = get_connection()
        cur = conn.cursor()

        # Check if the linked patient exists or is deleted
        cur.execute("""
            SELECT is_deleted FROM patients
            WHERE patient_id = (SELECT patient_id FROM lab_results WHERE lab_result_id = ?);
        """, (rid,))
        patient_status = cur.fetchone()

        if not patient_status:
            messagebox.showwarning(
                "Invalid Record",
                f"Lab result ID {rid} has no linked patient record.\n"
                "It cannot be deleted safely."
            )
            conn.close()
            return
        elif patient_status[0] == 1:
            messagebox.showwarning(
                "Cannot Delete",
                f"This lab result belongs to a deleted or inactive patient.\n"
                "Please restore the patient first or leave this record archived."
            )
            conn.close()
            return

        # Confirm soft delete
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete the lab result for '{patient_name}' (ID {rid})?"
        )
        if not confirm:
            conn.close()
            return

        # Perform soft delete (archive)
        cur.execute("UPDATE lab_results SET is_deleted = 1 WHERE lab_result_id = ?", (rid,))
        conn.commit()
        conn.close()

        self.load_lab_results()
        messagebox.showinfo("Deleted", f"Lab result ID {rid} marked as deleted.")


    # ---------------------------------------
    # REPORTS & ANALYTICS PAGE
    # ---------------------------------------
    def show_reports(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="📊 TB Summary Reports", font=("Arial Rounded MT Bold", 22)).pack(pady=15)

        # Scrollable body
        scroll_frame = ctk.CTkScrollableFrame(self.main_frame, width=820, height=500)
        scroll_frame.pack(pady=10)

        conn = get_connection()
        cur = conn.cursor()

        # ====================================================
        # 🧍 PATIENT SUMMARY
        # ====================================================
        ctk.CTkLabel(scroll_frame, text="🧍 Patient Summary", font=("Arial", 18, "bold")).pack(pady=5)

        try:
            cur.execute("""
                SELECT 
                    COUNT(*) AS total,
                    SUM(CASE WHEN resistance_category = 'DS' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN resistance_category = 'MDR' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN resistance_category = 'XDR' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN resistance_category = 'RR' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN case_type = 'New' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN case_type = 'Relapse' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN case_type = 'Treatment After Failure' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN case_type = 'Other' THEN 1 ELSE 0 END)
                FROM patients
                WHERE is_deleted = 0;
            """)
            p = cur.fetchone()

            ctk.CTkLabel(scroll_frame, text=f"Total Active Patients: {p[0]}").pack(anchor="w", padx=20)
            ctk.CTkLabel(scroll_frame, text=f"Resistance — DS: {p[1]} | MDR: {p[2]} | XDR: {p[3]} | RR: {p[4]}").pack(anchor="w", padx=20)
            ctk.CTkLabel(scroll_frame, text=f"Case Types — New: {p[5]} | Relapse: {p[6]} | Failure: {p[7]} | Other: {p[8]}").pack(anchor="w", padx=20)

        except Exception as e:
            ctk.CTkLabel(scroll_frame, text=f"⚠️ Error: {e}", text_color="red").pack(anchor="w", padx=20)

        ctk.CTkLabel(scroll_frame, text="").pack()

        # ====================================================
        # 💊 TREATMENT SUMMARY
        # ====================================================
        ctk.CTkLabel(scroll_frame, text="💊 Treatment Summary", font=("Arial", 18, "bold")).pack(pady=5)

        try:
            cur.execute("""
                SELECT 
                    COUNT(*),
                    SUM(CASE WHEN outcome = 'Ongoing' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN outcome = 'Cured' THEN 1 ELSE 0 END)
                FROM treatment_history
                WHERE is_deleted = 0;
            """)
            t = cur.fetchone()

            ctk.CTkLabel(scroll_frame, text=f"Total Active Treatments: {t[0]}").pack(anchor="w", padx=20)
            ctk.CTkLabel(scroll_frame, text=f"Ongoing: {t[1]} | Cured: {t[2]}").pack(anchor="w", padx=20)

        except Exception as e:
            ctk.CTkLabel(scroll_frame, text=f"⚠️ Error: {e}", text_color="red").pack(anchor="w", padx=20)

        ctk.CTkLabel(scroll_frame, text="").pack()

        # ====================================================
        # 💊 DRUGS PRESCRIBED SUMMARY
        # ====================================================
        ctk.CTkLabel(scroll_frame, text="💊 Drugs Prescribed Summary", font=("Arial", 18, "bold")).pack(pady=5)

        try:
            cur.execute("""
                SELECT 
                    dr.drug_name,
                    COUNT(p.prescription_id)
                FROM drugs dr
                LEFT JOIN prescriptions p ON p.drug_id = dr.drug_id AND p.is_deleted = 0
                GROUP BY dr.drug_name
                ORDER BY 2 DESC;
            """)
            rows = cur.fetchall()

            if rows:
                for drug_name, count in rows:
                    ctk.CTkLabel(scroll_frame, text=f"• {drug_name}: {count} times prescribed").pack(anchor="w", padx=30)
            else:
                ctk.CTkLabel(scroll_frame, text="No active prescription data.").pack(anchor="w", padx=30)

        except Exception as e:
            ctk.CTkLabel(scroll_frame, text=f"⚠️ Error: {e}", text_color="red").pack(anchor="w", padx=20)

        ctk.CTkLabel(scroll_frame, text="").pack()

        # ====================================================
        # 🧪 LAB RESULTS SUMMARY
        # ====================================================
        ctk.CTkLabel(scroll_frame, text="🧪 Lab Results Summary", font=("Arial", 18, "bold")).pack(pady=5)

        try:
            cur.execute("""
                SELECT 
                    COUNT(*),
                    SUM(CASE WHEN sputum_status = 'Positive' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN sputum_status = 'Negative' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN sputum_status = 'Not Done' THEN 1 ELSE 0 END)
                FROM lab_results
                WHERE is_deleted = 0;
            """)
            l = cur.fetchone()

            ctk.CTkLabel(scroll_frame, text=f"Total Tests: {l[0]}").pack(anchor="w", padx=20)
            ctk.CTkLabel(scroll_frame, text=f"Positive: {l[1]} | Negative: {l[2]} | Not Done: {l[3]}").pack(anchor="w", padx=20)

        except Exception as e:
            ctk.CTkLabel(scroll_frame, text=f"⚠️ Error: {e}", text_color="red").pack(anchor="w", padx=20)

        ctk.CTkLabel(scroll_frame, text="").pack()

        # ====================================================
        # 👨‍⚕️ DOCTOR WORKLOAD
        # ====================================================
        ctk.CTkLabel(scroll_frame, text="👨‍⚕️ Doctor Workload", font=("Arial", 18, "bold")).pack(pady=5)

        try:
            cur.execute("""
                SELECT d.name, COUNT(t.history_id)
                FROM doctors d
                LEFT JOIN treatment_history t ON d.doctor_id = t.doctor_id AND t.is_deleted = 0
                GROUP BY d.doctor_id
                ORDER BY 2 DESC;
            """)
            rows = cur.fetchall()

            for name, count in rows:
                ctk.CTkLabel(scroll_frame, text=f"• {name}: {count} patients supervised").pack(anchor="w", padx=30)

        except Exception as e:
            ctk.CTkLabel(scroll_frame, text=f"⚠️ Error: {e}", text_color="red").pack(anchor="w", padx=20)

        ctk.CTkLabel(scroll_frame, text="").pack()

        # ====================================================
        # 📅 REGIMEN USAGE
        # ====================================================
        ctk.CTkLabel(scroll_frame, text="📅 Regimen Usage", font=("Arial", 18, "bold")).pack(pady=5)

        try:
            cur.execute("""
                SELECT r.regimen_name, COUNT(t.regimen_id)
                FROM regimens r
                LEFT JOIN treatment_history t ON r.regimen_id = t.regimen_id AND t.is_deleted = 0
                GROUP BY r.regimen_id
                ORDER BY 2 DESC;
            """)
            rows = cur.fetchall()

            for name, count in rows:
                ctk.CTkLabel(scroll_frame, text=f"• {name}: {count} times used").pack(anchor="w", padx=30)

        except Exception as e:
            ctk.CTkLabel(scroll_frame, text=f"⚠️ Error: {e}", text_color="red").pack(anchor="w", padx=20)

        conn.close()



    # ===========================================================
    # ER DIAGRAM VIEWER (Displays ER_diagram_TB.png)
    # ===========================================================
    def show_er_diagram(self):
        """Displays the existing ER diagram image file in the app using CTkImage."""
        import os
        from PIL import Image
        import customtkinter as ctk

        self.clear_main_frame()

        ctk.CTkLabel(self.main_frame, text="📈 Database ER Diagram", font=("Arial", 22)).pack(pady=10)

        file_path = "ER_diagram_TB.png"

        if not os.path.exists(file_path):
            ctk.CTkLabel(
                self.main_frame,
                text="⚠️ ER_diagram_TB.png not found in the project folder!",
                font=("Arial", 16),
                text_color="red"
            ).pack(pady=20)
            return

        # --- Load the image using CTkImage ---
        img = ctk.CTkImage(
            light_image=Image.open(file_path),
            dark_image=Image.open(file_path),
            size=(950, 600)  # adjust size as needed
        )

        # Display inside a label
        img_label = ctk.CTkLabel(self.main_frame, image=img, text="")
        img_label.image = img  # prevent garbage collection
        img_label.pack(pady=10)

        # Caption
        ctk.CTkLabel(
            self.main_frame,
            text="(ER_diagram_TB.png)",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=5)


    # ---------------------------------------
    # PRESCRIPTIONS MANAGEMENT PAGE
    # ---------------------------------------
    def show_prescriptions(self):
        self.clear_main_frame()
        ctk.CTkLabel(self.main_frame, text="💊 Prescriptions Management", font=("Arial", 20)).pack(pady=10)

        
        
        

        # ===== Form Section =====
        form = ctk.CTkFrame(self.main_frame, corner_radius=10)
        form.pack(pady=10, fill="x", padx=20)

        # --- Dropdowns for Patient, Doctor, and Drug ---
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT patient_id, name FROM patients WHERE is_deleted = 0 ORDER BY patient_id ASC")
        patient_list = [f"{pid} - {name}" for pid, name in cur.fetchall()]
        cur.execute("SELECT doctor_id, name FROM doctors ORDER BY doctor_id ASC")
        doctor_list = [f"{did} - {name}" for did, name in cur.fetchall()]
        cur.execute("SELECT drug_id, drug_name FROM drugs ORDER BY drug_id ASC")
        drug_list = [f"{did} - {dname}" for did, dname in cur.fetchall()]
        conn.close()

        # Patient dropdown
        ctk.CTkLabel(form, text="Patient").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.pres_patient_menu = ctk.CTkOptionMenu(form, values=patient_list or ["None"])
        self.pres_patient_menu.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        # Doctor dropdown
        ctk.CTkLabel(form, text="Doctor").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.pres_doctor_menu = ctk.CTkOptionMenu(form, values=doctor_list or ["None"])
        self.pres_doctor_menu.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        # Drug dropdown
        ctk.CTkLabel(form, text="Drug").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.pres_drug_menu = ctk.CTkOptionMenu(form, values=drug_list or ["None"])
        self.pres_drug_menu.grid(row=2, column=1, padx=10, pady=5, sticky="w")

        # Dosage, Duration, Date
        fields = ["Dosage", "Duration (Days)", "Date (YYYY-MM-DD)"]
        self.pres_entries = {}
        for i, label_text in enumerate(fields, start=3):
            ctk.CTkLabel(form, text=label_text).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            e = ctk.CTkEntry(form, width=250)
            e.grid(row=i, column=1, padx=10, pady=5, sticky="w")
            self.pres_entries[label_text.lower().replace(" ", "_").replace("(", "").replace(")", "")] = e
            # keys: dosage, duration_days, date_yyyy-mm-dd

        # ===== Buttons =====
        btns = ctk.CTkFrame(form)
        btns.grid(row=6, column=0, columnspan=2, pady=10)

        ctk.CTkButton(btns, text="Add Prescription", command=self.add_prescription).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btns, text="Update Selected", fg_color="orange", hover_color="#cc8400",
                      command=self.update_prescription).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btns, text="Delete Selected", fg_color="red", hover_color="#b30000",
                      command=self.delete_prescription).grid(row=0, column=2, padx=10)

        # ===== Toggle Deleted =====
        self.show_deleted_var = ctk.BooleanVar(value=False)
        toggle_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        toggle_frame.pack(pady=(5, 0))
        ctk.CTkCheckBox(toggle_frame, text="Show Deleted Records",
                        variable=self.show_deleted_var,
                        command=lambda: self.load_prescriptions(show_deleted=self.show_deleted_var.get())).pack()

        # ===== Table =====
        table_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)

        columns = ("ID", "Patient", "Doctor", "Drug", "Dosage", "Duration(Day)", "Date")
        self.pres_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        for c in columns:
            self.pres_table.heading(c, text=c)
            self.pres_table.column(c, width=130 if c != "ID" else 70)
        self.pres_table.pack(fill="both", expand=True)

        self.pres_table.bind("<<TreeviewSelect>>", self.on_prescription_select)
        self.load_prescriptions()

    # ---------------------------------------
    # LOAD PRESCRIPTIONS
    # ---------------------------------------
    def load_prescriptions(self, show_deleted=False):
        conn = get_connection()
        if conn is None:
            return
        cur = conn.cursor()

        query = """
            SELECT p.prescription_id,
                pa.patient_id,
                pa.name,
                d.doctor_id,
                d.name,
                dr.drug_id,
                dr.drug_name,
                p.dosage,
                p.duration_days,
                p.date
            FROM prescriptions p
            JOIN patients pa ON pa.patient_id = p.patient_id
            JOIN doctors d ON d.doctor_id = p.doctor_id
            JOIN drugs dr ON dr.drug_id = p.drug_id
            WHERE p.is_deleted = ?
            ORDER BY p.prescription_id ASC;
        """
        
        cur.execute(query, (1 if show_deleted else 0,))
        rows = cur.fetchall()
        conn.close()

        # Clear table first
        self.pres_table.delete(*self.pres_table.get_children())

        for row in rows:
            pres_id, pid, pname, did, dname, drugid, drugname, dosage, days, date = row

            # Format display output
            patient_display = f"{pid} - {pname}"
            doctor_display  = f"{did} - {dname}"
            drug_display    = f"{drugid} - {drugname}"

            tag = "deleted" if show_deleted else ""
            self.pres_table.insert(
                "", "end",
                values=(pres_id, patient_display, doctor_display, drug_display, dosage, days, date),
                tags=(tag,)
            )

        # Style deleted rows red
        self.pres_table.tag_configure("deleted", foreground="red")



    # ---------------------------------------
    # ADD PRESCRIPTION
    # ---------------------------------------
    def add_prescription(self):
        # Extract selected values
        try:
            patient_id = int(self.pres_patient_menu.get().split(" - ")[0])
            doctor_id = int(self.pres_doctor_menu.get().split(" - ")[0])
            drug_id = int(self.pres_drug_menu.get().split(" - ")[0])
        except:
            messagebox.showerror("Invalid Selection", "Please select valid Patient, Doctor, and Drug.")
            return

        dosage = self.pres_entries["dosage"].get().strip()
        duration = self.pres_entries["duration_days"].get().strip()
        date = self.pres_entries["date_yyyy-mm-dd"].get().strip()

        if not dosage or not duration or not date:
            messagebox.showwarning("Missing Data", "Dosage, Duration, and Date are required.")
            return

        conn = get_connection()
        cur = conn.cursor()

        # Check for duplicate BEFORE insert
        cur.execute("""
            SELECT 1 FROM prescriptions
            WHERE patient_id=? AND drug_id=? AND date=? AND is_deleted=0
        """, (patient_id, drug_id, date))

        if cur.fetchone():
            messagebox.showerror(
                "Duplicate Prescription",
                "This patient already has the same drug prescribed on the same date.\n"
                "Please update instead of adding a duplicate record."
            )
            conn.close()
            return

        try:
            cur.execute("""
                INSERT INTO prescriptions (patient_id, doctor_id, drug_id, dosage, duration_days, date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (patient_id, doctor_id, drug_id, dosage, duration, date))
            conn.commit()

            messagebox.showinfo("Success", "Prescription added successfully.")
            self.load_prescriptions()

            # Clear fields
            for field in self.pres_entries.values():
                field.delete(0, END)

        except sqlite3.IntegrityError as e:
            messagebox.showerror("Database Error", f"Could not insert prescription:\n{e}")

        finally:
            conn.close()


    # ---------------------------------------
    # SELECT PRESCRIPTION
    # ---------------------------------------
    def on_prescription_select(self, _event=None):
        sel = self.pres_table.selection()
        if not sel:
            return
        vals = self.pres_table.item(sel[0])["values"]
        self.selected_pres_id = vals[0]

        # Pre-fill form
        self.pres_entries["dosage"].delete(0, END)
        self.pres_entries["dosage"].insert(0, vals[4])
        self.pres_entries["duration_days"].delete(0, END)
        self.pres_entries["duration_days"].insert(0, vals[5])
        self.pres_entries["date_yyyy-mm-dd"].delete(0, END)
        self.pres_entries["date_yyyy-mm-dd"].insert(0, vals[6])

    # ---------------------------------------
    # UPDATE PRESCRIPTION
    # ---------------------------------------
    def update_prescription(self):
        if not hasattr(self, "selected_pres_id"):
            messagebox.showwarning("No Selection", "Please select a prescription record to update.")
            return

        try:
            # Extract new values
            pid = int(self.pres_patient_menu.get().split(" - ")[0])
            did = int(self.pres_doctor_menu.get().split(" - ")[0])
            drug_id = int(self.pres_drug_menu.get().split(" - ")[0])

            dosage = self.pres_entries["dosage"].get().strip()
            duration = self.pres_entries["duration_days"].get().strip()
            date = self.pres_entries["date_yyyy-mm-dd"].get().strip()

            if not dosage or not duration or not date:
                messagebox.showwarning("Input Error", "All fields must be filled before updating.")
                return

            # Update DB
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("""
                UPDATE prescriptions
                SET patient_id=?, doctor_id=?, drug_id=?, dosage=?, duration_days=?, date=?
                WHERE prescription_id=?
            """, (pid, did, drug_id, dosage, duration, date, self.selected_pres_id))

            conn.commit()
            conn.close()

            self.load_prescriptions()
            messagebox.showinfo("Success", "Prescription updated successfully!")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update prescription:\n{e}")


    # ---------------------------------------
    # DELETE PRESCRIPTION
    # ---------------------------------------
    def delete_prescription(self):
        sel = self.pres_table.selection()
        if not sel:
            messagebox.showwarning("Select Record", "Please select a prescription to delete.")
            return

        pres_id = self.pres_table.item(sel[0])["values"][0]

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this prescription?"):
            try:
                conn = get_connection()
                cur = conn.cursor()
                cur.execute("UPDATE prescriptions SET is_deleted=1 WHERE prescription_id=?", (pres_id,))
                conn.commit()
                conn.close()

                self.load_prescriptions(show_deleted=self.show_deleted_var.get())
                messagebox.showinfo("Deleted", "Prescription has been soft deleted.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete prescription:\n{e}")



# ===============================================================
# RUN THE APPLICATION
# ===============================================================
if __name__ == "__main__":
    app = TBApp()
    app.mainloop()
