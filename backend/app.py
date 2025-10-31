from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
import datetime
import os
import google.generativeai as genai

app = Flask(__name__)
app.config.from_object(Config)

# IMPORTANT: The user must set the GOOGLE_API_KEY environment variable
# For example: export GOOGLE_API_KEY="YOUR_API_KEY"
genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Define the User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

# Define the Test model
class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    time_taken = db.Column(db.Integer, nullable=False)
    date_taken = db.Column(db.DateTime, nullable=False, default=datetime.datetime.utcnow)
    questions = db.relationship('Question', backref='test', lazy=True)

# Define the Question model
class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('test.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    options = db.Column(db.JSON, nullable=False)
    correct_answer = db.Column(db.String(255), nullable=False)
    user_answer = db.Column(db.String(255), nullable=False)

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    hashed_password = generate_password_hash(data['password'])
    new_user = User(username=data['username'], email=data['email'], password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'New user created!'})

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({'message': 'Could not verify'}), 401
    return jsonify({'message': 'Login successful!'})

@app.route('/generate-questions', methods=['POST'])
def generate_questions():
    data = request.get_json()
    subject = data.get('subject')
    difficulty = data.get('difficulty')
    num_questions = data.get('num_questions', 10)

    if not all([subject, difficulty]):
        return jsonify({'error': 'Subject and difficulty are required'}), 400

    model = genai.GenerativeModel('gemini-pro')
    prompt = f"Generate {num_questions} multiple choice questions about {subject} at a {difficulty} difficulty level for a Delhi Police exam. Provide the questions in a JSON format with keys 'question_text', 'options' (an object with A, B, C, D), and 'correct_answer'."

    try:
        response = model.generate_content(prompt)
        # The response from the Gemini API is a string that needs to be parsed as JSON.
        import json
        questions = json.loads(response.text)
        return jsonify(questions)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/tests/<int:user_id>', methods=['GET'])
def get_test_history(user_id):
    tests = Test.query.filter_by(user_id=user_id).all()
    output = []
    for test in tests:
        test_data = {
            'id': test.id,
            'score': test.score,
            'time_taken': test.time_taken,
            'date_taken': test.date_taken
        }
        output.append(test_data)
    return jsonify({'tests': output})

@app.route('/')
def home():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(debug=True)
