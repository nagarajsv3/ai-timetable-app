from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from app.db import Base, engine, SessionLocal
from app.models import Department, Teacher, Subject, Timetable
from typing import List
import random

app = FastAPI(title="AI Timetable Generator")

# Create all tables
Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------------
# HOD Module: Data Entry
# ----------------------------

@app.post("/department")
def add_department(dept_name: str, semester: str, db: Session = Depends(get_db)):
    dept = Department(dept_name=dept_name, semester=semester)
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return dept

@app.post("/teacher")
def add_teacher(teacher_name: str, dept_id: int, db: Session = Depends(get_db)):
    teacher = Teacher(teacher_name=teacher_name, dept_id=dept_id)
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher

@app.post("/subject")
def add_subject(subject_name: str, semester: str, dept_id: int, teacher_id: int, db: Session = Depends(get_db)):
    subject = Subject(subject_name=subject_name, semester=semester, dept_id=dept_id, teacher_id=teacher_id)
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject

# ----------------------------
# Timetable Generation
# ----------------------------

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
SLOTS = ["9AM-10AM", "10AM-11AM", "11AM-12PM", "1PM-2PM", "2PM-3PM"]

@app.post("/generate_timetable/{dept_id}")
def generate_timetable(dept_id: int, db: Session = Depends(get_db)):
    # Get all subjects for this department
    dept_subjects = db.query(Subject).filter(Subject.dept_id == dept_id).all()
    if not dept_subjects:
        raise HTTPException(status_code=404, detail="No subjects for this department")

    timetable = []
    used_teacher_slots = {}  # teacher -> list of (day, slot)
    used_subject_slots = {}  # subject -> list of days

    for day in DAYS:
        for slot in SLOTS:
            # pick a subject that is not repeated today and teacher not busy
            random.shuffle(dept_subjects)
            for sub in dept_subjects:
                teacher_id = sub.teacher_id
                teacher = db.query(Teacher).filter(Teacher.teacher_id==teacher_id).first()
                # check constraints
                if used_teacher_slots.get(teacher.teacher_name) and (day, slot) in used_teacher_slots[teacher.teacher_name]:
                    continue
                if used_subject_slots.get(sub.subject_name) and day in used_subject_slots[sub.subject_name]:
                    continue
                # Assign
                timetable.append(Timetable(day=day, slot=slot, subject=sub.subject_name,
                                           teacher=teacher.teacher_name, dept_id=dept_id))
                used_teacher_slots.setdefault(teacher.teacher_name, []).append((day, slot))
                used_subject_slots.setdefault(sub.subject_name, []).append(day)
                break  # move to next slot

    # Save timetable to DB
    db.query(Timetable).filter(Timetable.dept_id==dept_id).delete()
    db.commit()
    for entry in timetable:
        db.add(entry)
    db.commit()

    return {"message": "Timetable generated successfully"}

# ----------------------------
# View Timetable
# ----------------------------
from fastapi.templating import Jinja2Templates
from fastapi import Request
from collections import defaultdict

templates = Jinja2Templates(directory="templates")

@app.get("/timetable/view/{dept_id}")
def view_timetable_ui(dept_id: int, request: Request, db: Session = Depends(get_db)):
    # Get timetable entries
    entries = db.query(Timetable).filter(Timetable.dept_id==dept_id).all()
    if not entries:
        return {"message": "Timetable not found"}

    # Get department name
    dept = db.query(Department).filter(Department.dept_id==dept_id).first()

    # Prepare data: { day -> [lessons in slot order] }
    timetable = defaultdict(list)
    slots_order = ["9AM-10AM", "10AM-11AM", "11AM-12PM", "1PM-2PM", "2PM-3PM"]

    for day in ["Mon","Tue","Wed","Thu","Fri"]:
        lessons = []
        for slot in slots_order:
            lesson = next((e for e in entries if e.day==day and e.slot==slot), None)
            if lesson:
                lessons.append(lesson)
            else:
                # Empty slot
                class EmptyLesson:
                    subject="--"
                    teacher=""
                lessons.append(EmptyLesson())
        timetable[day] = lessons

    return templates.TemplateResponse("timetable.html",
                                      {"request": request,
                                       "timetable": timetable,
                                       "slots": slots_order,
                                       "dept_name": dept.dept_name})
