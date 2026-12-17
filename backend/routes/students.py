from fastapi import APIRouter, HTTPException, Request
from security import own_rows
from database import get_connection
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

router = APIRouter(prefix="/students", tags=["Students"])

class Student(BaseModel):
    student_id: int
    roll_no: str
    name: str
    department: str
    email: str
    dob: Optional[date] = None

class StudentCreate(BaseModel):
    roll_no: str
    name: str
    department: str
    email: str
    dob: date
    cgpa: Optional[float] = Field(None, ge=0, le=10)
    tenth_percentage: Optional[float] = Field(None, ge=0, le=100)
    twelfth_percentage: Optional[float] = Field(None, ge=0, le=100)
    backlogs: int = Field(0, ge=0)

def save_marks(cursor, student_id, s):
    marks = (s.cgpa, s.tenth_percentage, s.twelfth_percentage)
    if all(m is None for m in marks):
        return
    if any(m is None for m in marks):
        raise HTTPException(status_code=400, detail="Enter CGPA, 10th % and 12th % together")
    cursor.execute("""
        INSERT INTO Academics (student_id, cgpa, tenth_percentage, twelfth_percentage, backlogs)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE cgpa=VALUES(cgpa), tenth_percentage=VALUES(tenth_percentage),
            twelfth_percentage=VALUES(twelfth_percentage), backlogs=VALUES(backlogs)
    """, (student_id, *marks, s.backlogs))

@router.get("/")
def get_all_students(request: Request):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.*, a.cgpa, a.tenth_percentage, a.twelfth_percentage, a.backlogs
        FROM Student s
        LEFT JOIN Academics a ON s.student_id = a.student_id
    """)
    data = cursor.fetchall()
    conn.close()
    return own_rows(request, data)

@router.get("/{student_id}")
def get_student(student_id: int):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.*, a.cgpa, a.tenth_percentage, a.twelfth_percentage, a.backlogs
        FROM Student s
        LEFT JOIN Academics a ON s.student_id = a.student_id
        WHERE s.student_id = %s
    """, (student_id,))
    data = cursor.fetchone()
    conn.close()
    if not data:
        raise HTTPException(status_code=404, detail="Student not found")
    return data

@router.post("/")
def create_student(student: StudentCreate):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO Student (roll_no, name, department, email, dob)
            VALUES (%s, %s, %s, %s, %s)
        """, (student.roll_no, student.name, student.department, student.email, student.dob))
        new_id = cursor.lastrowid
        save_marks(cursor, new_id, student)
        conn.commit()
        return {"message": "Student created", "id": new_id}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.put("/{student_id}")
def update_student(student_id: int, student: StudentCreate):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE Student SET roll_no=%s, name=%s, department=%s, email=%s, dob=%s
            WHERE student_id=%s
        """, (student.roll_no, student.name, student.department, student.email, student.dob, student_id))
        save_marks(cursor, student_id, student)
        conn.commit()
        return {"message": "Student updated"}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.delete("/{student_id}")
def delete_student(student_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM Student WHERE student_id=%s", (student_id,))
        conn.commit()
        return {"message": "Student deleted"}
    except HTTPException:
        conn.rollback()
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()
