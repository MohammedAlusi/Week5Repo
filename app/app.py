from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = "secret123"

db = SQLAlchemy(app)
migrate = Migrate(app, db)
bcrypt = Bcrypt(app)

ADMIN_EMAIL = "admin@site.com"

# ======================
# MODELS
# ======================

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(255))
    phone = db.Column(db.String(20))
    age = db.Column(db.Integer)
    major = db.Column(db.String(100))


class Skill(db.Model):
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True)
    description = db.Column(db.Text)


class UserSkill(db.Model):
    __tablename__ = 'user_skills'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.id'))
    proficiency_level = db.Column(db.String(50))


class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    instructor = db.Column(db.String(100))
    skill_requirements = db.Column(db.Text)


class CourseVector(db.Model):
    __tablename__ = 'course_vectors'

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))
    embedding_vector = db.Column(db.Text)


class Enrollment(db.Model):
    __tablename__ = 'enrollments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))


# ======================
# AUTH ROUTES
# ======================

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):
            session['user'] = user.email
            return redirect('/dashboard')

        return "Invalid credentials"

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if not username or not email or not password:
            return "Missing fields"

        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

        user = User(username=username, email=email, password=hashed_pw)

        db.session.add(user)
        db.session.commit()

        return redirect('/')

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


# ======================
# PROTECTED PAGES
# ======================

def login_required():
    return 'user' in session


@app.route('/dashboard')
def dashboard():
    if not login_required():
        return redirect('/')
    return render_template('dashboard.html')


@app.route('/courses')
def courses():
    if not login_required():
        return redirect('/')
    return render_template('courses.html')


@app.route('/profile')
def profile():
    if not login_required():
        return redirect('/')
    return render_template('profile.html')


@app.route('/recommendations')
def recommendations():
    if not login_required():
        return redirect('/')
    return render_template('recommendations.html')


@app.route('/course-details')
def course_details():
    return render_template('course-details.html')


@app.route('/reset')
def reset():
    return render_template('reset.html')


@app.route('/admin')
def admin():
    if session.get('user') != ADMIN_EMAIL:
        return "Access denied"
    return render_template('admin.html')


# ======================
# RUN APP
# ======================

if __name__ == '__main__':
    app.run(debug=True)