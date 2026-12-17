"""Adds made-up sample data, only to an empty database."""
from database import get_connection

conn = get_connection()
c = conn.cursor()
for table in ("Student", "Company", "Job_Role"):
    c.execute(f"SELECT COUNT(*) FROM {table}")
    if c.fetchone()[0]:
        raise SystemExit("Database already has data, so nothing was added.")

def add(sql, row):
    c.execute(sql, row)
    return c.lastrowid

students = [("S001", "Asha Demo", "CSE", "asha@example.com", "2005-03-10", 8.9, 92, 90, 0),
            ("S002", "Ravi Demo", "ECE", "ravi@example.com", "2004-11-02", 7.2, 75, 72, 0),
            ("S003", "Meena Demo", "IT", "meena@example.com", "2005-07-21", 6.4, 68, 65, 2)]
ids = []
for s in students:
    sid = add("INSERT INTO Student (roll_no, name, department, email, dob) VALUES (%s,%s,%s,%s,%s)", s[:5])
    add("INSERT INTO Academics (student_id, cgpa, tenth_percentage, twelfth_percentage, backlogs) VALUES (%s,%s,%s,%s,%s)", (sid, *s[5:]))
    ids.append(sid)

jobs = []
for name, city, industry, category, lpa, role, cgpa, mark in [
        ("Sample Tech", "Chennai", "Software", "Product Based", 14, "Software Engineer", 8.0, 75),
        ("Demo Analytics", "Bengaluru", "Analytics", "Core", 9, "Data Analyst", 7.0, 70),
        ("Example Services", "Hyderabad", "IT", "Service Based", 5, "Associate Engineer", 6.0, 60)]:
    cid = add("INSERT INTO Company (company_name, location, industry, category, package_lpa) VALUES (%s,%s,%s,%s,%s)", (name, city, industry, category, lpa))
    jobs.append(add("INSERT INTO Job_Role (company_id, role_name, job_type, min_cgpa, min_10th, min_12th, openings) VALUES (%s,%s,'Full-time',%s,%s,%s,5)", (cid, role, cgpa, mark, mark)))

for sid, jid in zip(ids, jobs):
    add("INSERT INTO Application (student_id, job_id, applied_date) VALUES (%s,%s,CURDATE())", (sid, jid))
conn.commit()
print("Sample data added.")
