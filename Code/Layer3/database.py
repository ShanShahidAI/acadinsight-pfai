"""SQLite CRUD: one connection per request, foreign keys prevent orphan records."""
import sqlite3, json
from contextlib import contextmanager
from config import DATA
from analytics import number, integer, subject_result, gpa
DB=DATA/'database/acadinsight.db'

@contextmanager
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; con.execute('PRAGMA foreign_keys=ON')
    try:
        with con: yield con
    finally: con.close()

def init():
    with connect() as con:
        con.executescript('''CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT NOT NULL, sap TEXT NOT NULL UNIQUE, semester INTEGER NOT NULL, previous_gpa REAL NOT NULL DEFAULT 0, previous_credits INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS subjects(id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE, name TEXT NOT NULL, credits INTEGER NOT NULL, UNIQUE(student_id,name));
        CREATE TABLE IF NOT EXISTS assessments(id INTEGER PRIMARY KEY, subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE, name TEXT NOT NULL, obtained REAL NOT NULL, maximum REAL NOT NULL, weight REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY, subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE, date TEXT NOT NULL, attended INTEGER NOT NULL, held INTEGER NOT NULL, UNIQUE(subject_id,date));
        CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES students(id) ON DELETE SET NULL, created TEXT DEFAULT CURRENT_TIMESTAMP, result TEXT NOT NULL);''')

def text(value,name):
    value=str(value or '').strip()
    if not value or len(value)>100: raise ValueError(f'{name} is required (max 100 characters)')
    return value

def rows(con,sql,args=()): return [dict(r) for r in con.execute(sql,args)]

def list_students():
    with connect() as c: return rows(c,'SELECT * FROM students ORDER BY name')

def details(student_id):
    with connect() as c:
        result=rows(c,'SELECT * FROM students WHERE id=?',(student_id,))
        if not result: raise ValueError('Student not found')
        student=result[0]; subjects=rows(c,'SELECT * FROM subjects WHERE student_id=? ORDER BY name',(student_id,))
        for s in subjects:
            s['assessments']=rows(c,'SELECT * FROM assessments WHERE subject_id=? ORDER BY id',(s['id'],))
            s['attendance']=rows(c,'SELECT * FROM attendance WHERE subject_id=? ORDER BY date DESC',(s['id'],))
        subjects=[subject_result(s) for s in subjects]
        return {'student':student,'subjects':subjects,'gpa':gpa(subjects,student['previous_gpa'],student['previous_credits'])}

def write(kind,d):
    with connect() as c:
        if kind=='students':
            args=(text(d.get('name'),'Name'),text(d.get('sap'),'SAP ID'),integer(d.get('semester'),'Semester',1,20),number(d.get('previous_gpa',0),'Previous GPA',0,4),integer(d.get('previous_credits',0),'Previous credits',0,300))
            if d.get('id'): c.execute('UPDATE students SET name=?,sap=?,semester=?,previous_gpa=?,previous_credits=? WHERE id=?',(*args,d['id'])); return d['id']
            return c.execute('INSERT INTO students(name,sap,semester,previous_gpa,previous_credits) VALUES (?,?,?,?,?)',args).lastrowid
        if kind=='subjects':
            args=(text(d.get('name'),'Subject'),integer(d.get('credits'),'Credits',1,10))
            if d.get('id'): c.execute('UPDATE subjects SET name=?,credits=? WHERE id=?',(*args,d['id'])); return d['id']
            return c.execute('INSERT INTO subjects(student_id,name,credits) VALUES (?,?,?)',(d['student_id'],*args)).lastrowid
        if kind=='assessments':
            maximum=number(d.get('maximum'),'Maximum marks',.01,1000); obtained=number(d.get('obtained'),'Obtained marks',0,maximum); weight=number(d.get('weight'),'Weight',.01,100)
            old=c.execute('SELECT subject_id FROM assessments WHERE id=?',(d.get('id'),)).fetchone() if d.get('id') else None
            sid=old['subject_id'] if old else d['subject_id']; total=c.execute('SELECT COALESCE(SUM(weight),0) FROM assessments WHERE subject_id=? AND id!=?',(sid,d.get('id') or -1)).fetchone()[0]
            if total+weight>100.000001: raise ValueError('Total assessment weight cannot exceed 100%')
            args=(text(d.get('name'),'Assessment'),obtained,maximum,weight)
            if d.get('id'): c.execute('UPDATE assessments SET name=?,obtained=?,maximum=?,weight=? WHERE id=?',(*args,d['id'])); return d['id']
            return c.execute('INSERT INTO assessments(subject_id,name,obtained,maximum,weight) VALUES (?,?,?,?,?)',(sid,*args)).lastrowid
        if kind=='attendance':
            from datetime import date
            day=date.fromisoformat(str(d.get('date'))).isoformat(); held=integer(d.get('held'),'Held classes',1,50); attended=integer(d.get('attended'),'Attended classes',0,held)
            if d.get('id'): c.execute('UPDATE attendance SET date=?,attended=?,held=? WHERE id=?',(day,attended,held,d['id'])); return d['id']
            return c.execute('INSERT INTO attendance(subject_id,date,attended,held) VALUES (?,?,?,?)',(d['subject_id'],day,attended,held)).lastrowid
        raise ValueError('Unknown record type')

def delete(kind,id):
    if kind not in ('students','subjects','assessments','attendance','predictions'): raise ValueError('Unknown record type')
    with connect() as c: c.execute(f'DELETE FROM {kind} WHERE id=?',(id,))

def save_prediction(student_id,result):
    with connect() as c: return c.execute('INSERT INTO predictions(student_id,result) VALUES (?,?)',(student_id,json.dumps(result))).lastrowid

def history():
    with connect() as c:
        result=rows(c,'SELECT p.*,s.name AS student_name FROM predictions p LEFT JOIN students s ON p.student_id=s.id ORDER BY p.id DESC')
        for r in result: r['result']=json.loads(r['result'])
        return result
