from flask_sqlalchemy import SQLAlchemy  
from datetime import datetime  

db = SQLAlchemy()  

class User(db.Model):  
      id = db.Column(db.Integer, primary_key=True)  
      username = db.Column(db.String(50), unique=True)  
      password = db.Column(db.String(100))  
      role = db.Column(db.String(20))  

class Student(db.Model):  
      id = db.Column(db.Integer, primary_key=True)  
      name = db.Column(db.String(100))  
      birth_year = db.Column(db.Integer)  
      gender = db.Column(db.String(10))  
      phone = db.Column(db.String(20))  
      parent = db.Column(db.String(100))  
      face_encoding = db.Column(db.PickleType)  
      sessions_attended = db.Column(db.Integer, default=0)  
      sessions_absent = db.Column(db.Integer, default=0)  
      fee_paid = db.Column(db.Boolean, default=False)  

class Attendance(db.Model):  
      id = db.Column(db.Integer, primary_key=True)  
      person_id = db.Column(db.Integer)  
      person_type = db.Column(db.String(20))  
      date = db.Column(db.Date)  
      time = db.Column(db.Time)  
      session = db.Column(db.String(50))