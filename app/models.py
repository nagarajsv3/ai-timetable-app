from sqlalchemy import Column, Integer, String, ForeignKey
from app.db import Base

class Department(Base):
    __tablename__ = "departments"
    dept_id = Column(Integer, primary_key=True)
    dept_name = Column(String)
    semester = Column(String)

class Teacher(Base):
    __tablename__ = "teachers"
    teacher_id = Column(Integer, primary_key=True)
    teacher_name = Column(String)
    dept_id = Column(Integer, ForeignKey("departments.dept_id"))

class Subject(Base):
    __tablename__ = "subjects"
    subject_id = Column(Integer, primary_key=True)
    subject_name = Column(String)
    semester = Column(String)
    dept_id = Column(Integer, ForeignKey("departments.dept_id"))
    teacher_id = Column(Integer, ForeignKey("teachers.teacher_id"))

class Timetable(Base):
    __tablename__ = "timetable"
    timetable_id = Column(Integer, primary_key=True)
    day = Column(String)
    slot = Column(String)
    subject = Column(String)
    teacher = Column(String)
    dept_id = Column(Integer)
