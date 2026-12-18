"""
Anemia Prediction System - Flask Backend
AI Hospital Dashboard
"""

from flask import Flask, render_template, request, jsonify, send_file
import pickle
import numpy as np
import os
import json
import csv
import io
from datetime import datetime
from chatbot import get_chatbot_response

app = Flask(__name__)

# ─────────────────────────────────────────────
# Load Model & Scaler
# ─────────────────────────────────────────────
MODEL_PATH  = os.path.join(os.path.dirname(__file__), 'model', 'anemia_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'model', 'scaler.pkl')

try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
    with open(SCALER_PATH, 'rb') as f:
        scaler = pickle.load(f)
    print("✅ Model and scaler loaded successfully.")
except FileNotFoundError:
    print("⚠️  Model not found. Run model/train_model.py first.")
    model  = None
    scaler = None

# ─────────────────────────────────────────────
# In-memory patient store
# ─────────────────────────────────────────────
patients = []

def get_stats():
    total  = len(patients)
    anemic = sum(1 for p in patients if p['result'] == 'Anemic')
    normal = total - anemic
    return {'total': total, 'anemic': anemic, 'normal': normal}

def classify_symptoms(symptoms_text):
    """Simple NLP-based symptom analysis"""
    if not symptoms_text:
        return None
    text = symptoms_text.lower()
    severe_keywords  = ['severe', 'extreme', 'critical', 'unconscious', 'collapse', 'chest pain']
    moderate_keywords = ['dizzy', 'dizziness', 'breathless', 'shortness', 'palpitation', 'fatigue', 'tired']
    mild_keywords    = ['weak', 'weakness', 'pale', 'headache', 'cold', 'slight']
    if any(k in text for k in severe_keywords):
        return 'Severe symptoms'
    elif any(k in text for k in moderate_keywords):
        return 'Moderate symptoms'
    elif any(k in text for k in mild_keywords):
        return 'Mild symptoms'
    return 'Symptoms noted'

# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html', stats=get_stats(), patients=patients)

@app.route('/add')
def add_page():
    return render_template('index.html', stats=get_stats(), patients=patients)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()

        name     = data.get('name', 'Unknown').strip()
        hb       = float(data.get('hb', 0))
        rbc      = float(data.get('rbc', 0))
        mcv      = float(data.get('mcv', 0))
        gender   = 1 if data.get('gender', 'Male').lower() == 'male' else 0
        age      = int(data.get('age', 0))
        symptoms = data.get('symptoms', '')

        # MCH derived approximation if not provided
        mch = (hb / rbc) * 10 if rbc > 0 else 0

        # Symptom NLP classification
        symptom_level = classify_symptoms(symptoms)

        if model and scaler:
            features = np.array([[hb, rbc, mcv, mch, gender, age]])
            features_scaled = scaler.transform(features)
            prediction = model.predict(features_scaled)[0]
            probability = model.predict_proba(features_scaled)[0]
            result = 'Anemic' if prediction == 1 else 'Not Anemic'
            confidence = round(float(max(probability)) * 100, 1)
        else:
            # Fallback rule-based logic if model not loaded
            result = 'Anemic' if hb < 12 else 'Not Anemic'
            confidence = 85.0

        # Store patient
        patient = {
            'id':           len(patients) + 1,
            'name':         name,
            'hb':           hb,
            'rbc':          rbc,
            'mcv':          mcv,
            'gender':       'Male' if gender == 1 else 'Female',
            'age':          age,
            'symptoms':     symptoms,
            'symptom_level': symptom_level,
            'result':       result,
            'confidence':   confidence,
            'timestamp':    datetime.now().strftime('%Y-%m-%d %H:%M')
        }
        patients.append(patient)

        stats = get_stats()
        return jsonify({
            'success':       True,
            'result':        result,
            'confidence':    confidence,
            'symptom_level': symptom_level,
            'stats':         stats,
            'patient':       patient
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/patients', methods=['GET'])
def get_patients():
    return jsonify({'patients': patients, 'stats': get_stats()})

@app.route('/export', methods=['GET'])
def export_csv():
    if not patients:
        return jsonify({'error': 'No data to export'}), 400

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=['id','name','hb','rbc','mcv','gender','age','symptoms','result','confidence','timestamp'])
    writer.writeheader()
    for p in patients:
        writer.writerow({k: p.get(k, '') for k in ['id','name','hb','rbc','mcv','gender','age','symptoms','result','confidence','timestamp']})

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'anemia_report_{datetime.now().strftime("%Y%m%d_%H%M")}.csv'
    )

@app.route('/clear', methods=['POST'])
def clear_patients():
    patients.clear()
    return jsonify({'success': True, 'stats': get_stats()})
@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        response = get_chatbot_response(user_message)
        return jsonify({'success': True, 'response': response})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
