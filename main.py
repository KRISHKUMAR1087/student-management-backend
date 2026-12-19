from  fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,       # Allow cookies and Authorization headers
    allow_methods=["*"],          # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],          # Allow all request headers
)

load_dotenv()

# connection = psycopg2.connect(
#     host = 'localhost',
#     port = '5432',
#     database = 'postgres',
#     user= 'postgres',
#     password = 'ceit'
# )

connection = psycopg2.connect(os.getenv('DATABASE_URL'))

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None


@app.get('/students')
def getAllStudents():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall()
    print(rows)
    result = []
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course':row[2]

        })
    cursor.close()
    return result

@app.get('/students/{id}')
def get_single_student(id: int):
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id =%s', (id, ))
        row = cursor.fetchone()
        cursor.close()
        return {
            'id' : row[0],
            'name': row[1],
            'course' : row[2]
        }
    except:
        raise HTTPException(status_code=404, detail='ID Not Found')
    
#Create Student Record  
@app.post('/students')
def create_student_record(student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s,%s,%s)', (student.id, student.name, student.course))
        connection.commit()
        cursor.close()
        return  HTTPException(status_code=200, detail='student record successfully created')
    except psycopg2.IntegrityError:
        connection.rollback()
        return HTTPException(status_code=400, detail='Student ID already Exist')
    
#Update Student Record
@app.put('/students/{id}')
def update_student_record(id: int,student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id = %s', (student.id, student.name, student.course, id))
        
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail ='Invalid ID')
        
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Record Updated Successfully')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail='New ID already Exist')
  
  # Partial Update 
@app.patch('/students/{id}')
def partial_update(id: int, student: Student):
    cursor = connection.cursor()
    if(student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s' , (student.name,id))
        
    if(student.id != None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s' , (student.id,id))
        
    if(student.course != None):
        cursor.execute('UPDATE students SET course=%s WHERE id=%s' , (student.course,id))
    
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404, detail ='Invalid ID')
    
    connection.commit()
    cursor.close()
    raise HTTPException(status_code = 200 , detail='Record Partially Updated')
    
@app.delete('/students/{id}')
def delte_student_record(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM students WHERE id=%s',(id,))
    connection.commit()
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404,detail='Invalid ID')
    cursor.close()
    raise HTTPException(status_code=200, detail='Record Successfully Deleted')
