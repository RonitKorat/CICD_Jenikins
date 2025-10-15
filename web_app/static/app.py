from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import pickle
import numpy as np
import os
from waitress import serve

app = Flask(__name__)

# Absolute path to the data directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# Database path
db_path = os.path.join(DATA_DIR, "iris.db")

# Convert to URI with forward slashes (important on Windows)
db_uri = f"sqlite:///{db_path.replace(os.sep, '/')}"

print("Using database at:", db_uri)  # Debug

app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Iris(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sl = db.Column(db.Float)
    sw = db.Column(db.Float)
    pl = db.Column(db.Float)
    pw = db.Column(db.Float)
    prediction = db.Column(db.String(50))

# Load ML model (expect model.pkl in app root)
MODEL_PATH = os.path.join(os.getcwd(), "model.pkl")
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Run train_model.py to create it.")
with open(MODEL_PATH, "rb") as f:
    model = pickle.load(f)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        sl = float(request.form['sl'])
        sw = float(request.form['sw'])
        pl = float(request.form['pl'])
        pw = float(request.form['pw'])
        features = np.array([sl, sw, pl, pw]).reshape(1, -1)
        prediction = int(model.predict(features)[0])
        # Convert numeric label to species name if needed (sklearn iris: 0,1,2)
        # Optional: mapping = {0: 'setosa', 1: 'versicolor', 2: 'virginica'}
        record = Iris(sl=sl, sw=sw, pl=pl, pw=pw, prediction=str(prediction))
        db.session.add(record)
        db.session.commit()
        return redirect(url_for('records'))
    return render_template('index.html')

@app.route('/records')
def records():
    data = Iris.query.all()
    return render_template('records.html', data=data)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    serve(app, host="0.0.0.0", port=8001)