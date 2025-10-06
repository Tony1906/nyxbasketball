from flask import request, redirect, render_template, url_for, send_file  
from flask_login import login_required, current_user, login_user  
import face_recognition  
import cv2  
import numpy as np  
import base64  
import pandas as pd  
from models import db, Student, Attendance  
from datetime import datetime  
from google.oauth2 import service_account  
import gspread  
from io import BytesIO  

def init_routes(app):  
    @app.route('/login', methods=['GET', 'POST'])  
    def login():  
        if request.method == 'POST':  
            username = request.form['username']  
            password = request.form['password']  
            user = User.query.filter_by(username=username).first()  
            if user and security.check_password_hash(user.password, password):  
                login_user(user)  
                return redirect(url_for('home'))  
        return render_template('login.html')  

    @app.route('/themhocsinh', methods=['GET', 'POST'])  
    @login_required  
    def them_hoc_sinh():  
        if current_user.role != 'admin':  
            return redirect(url_for('home'))  
        if request.method == 'POST':  
            name = request.form['name']  
            birth_year = request.form['birth_year']  
            gender = request.form['gender']  
            phone = request.form['phone']  
            parent = request.form['parent']  
            image_data = request.form['image'].split(',')[1]  
            image = np.frombuffer(base64.b64decode(image_data), np.uint8)  
            image = cv2.imdecode(image, cv2.IMREAD_COLOR)  
            encodings = face_recognition.face_encodings(image)  
            if encodings:  
                encoding = encodings[0]  
                new_student = Student(name=name, birth_year=birth_year, gender=gender, phone=phone, parent=parent, face_encoding=encoding)  
                db.session.add(new_student)  
                db.session.commit()  
                return redirect(url_for('home'))  
            return 'Không tìm thấy khuôn mặt!'  
        return render_template('themhocsinh.html')  

    @app.route('/diemdanh', methods=['GET', 'POST'])  
    @login_required  
    def diem_danh():  
        if request.method == 'POST':  
            if 'image' in request.form:  
                image_data = request.form['image'].split(',')[1]  
                image = np.frombuffer(base64.b64decode(image_data), np.uint8)  
                image = cv2.imdecode(image, cv2.IMREAD_COLOR)  
                unknown_encoding = face_recognition.face_encodings(image)  
                if not unknown_encoding:  
                    return 'Không tìm thấy khuôn mặt!'  
                unknown_encoding = unknown_encoding[0]  
                students = Student.query.all()  
                for student in students:  
                    match = face_recognition.compare_faces([student.face_encoding], unknown_encoding)  
                    if match[0]:  
                        attendance = Attendance(person_id=student.id, person_type='student', date=datetime.now().date(), time=datetime.now().time(), session='Buoi hien tai')  
                        db.session.add(attendance)  
                        student.sessions_attended += 1  
                        db.session.commit()  
                        sync_to_sheets()  
                        return f'Điểm danh thành công cho {student.name}'  
                return 'Không nhận diện được!'  
            else:  
                person_id = request.form['id']  
                person_type = request.form['type']  
                session = request.form['session']  
                person = Student.query.get(person_id)  
                if person:  
                    attendance = Attendance(person_id=person_id, person_type=person_type, date=datetime.now().date(), time=datetime.now().time(), session=session)  
                    db.session.add(attendance)  
                    if person_type == 'student':  
                        person.sessions_attended += 1  
                    db.session.commit()  
                    sync_to_sheets()  
                    return f'Điểm danh thủ công thành công cho {person.name}'  
                return 'ID không tồn tại!'  
        return render_template('diemdanh.html')  

    @app.route('/xeminfo', methods=['GET', 'POST'])  
    @login_required  
    def xem_info():  
        if request.method == 'POST':  
            id = request.form['id']  
            student = Student.query.get(id)  
            if student:  
                attendances = Attendance.query.filter_by(person_id=id).all()  
                sessions = len(attendances)  
                total_sessions = 10  
                return render_template('xeminfo.html', student=student, sessions=sessions, absent=total_sessions-sessions, fee=student.fee_paid)  
            return 'ID không tồn tại!'  
        return render_template('xeminfo.html')  

    @app.route('/export_excel')  
    @login_required  
    def export_excel():  
        if current_user.role != 'admin':  
            return redirect(url_for('home'))  
        df = pd.read_sql(Attendance.query.statement, db.session.bind)  
        output = BytesIO()  
        with pd.ExcelWriter(output, engine='openpyxl') as writer:  
            df.to_excel(writer, index=False)  
        output.seek(0)  
        return send_file(output, download_name='attendance.xlsx', as_attachment=True)  

    def sync_to_sheets():  
        SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]  
        creds = service_account.Credentials.from_service_account_file('credentials.json', scopes=SCOPE)  
        client = gspread.authorize(creds)  
        sheet = client.open("Attendance").sheet1  
        attendances = Attendance.query.all()  
        data = [[a.id, a.person_id, a.person_type, str(a.date), str(a.time), a.session] for a in attendances]  
        sheet.clear()  
        sheet.insert_rows(data)