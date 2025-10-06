from flask import Flask  
from flask_login import LoginManager  
from models import db, User  
from routes import init_routes  
import werkzeug.security as security  

app = Flask(__name__)  
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'  
app.config['SECRET_KEY'] = 'your_secret_key'  
db.init_app(app)  
login_manager = LoginManager(app)  

@login_manager.user_loader  
def load_user(user_id):  
    return User.query.get(int(user_id))  

with app.app_context():  
    db.create_all()  
    if not User.query.filter_by(username='admin').first():  
        admin = User(username='admin', password=security.generate_password_hash('password'), role='admin')  
        db.session.add(admin)  
        db.session.commit()  

init_routes(app)  

if __name__ == '__main__':  
      app.run(debug=True)