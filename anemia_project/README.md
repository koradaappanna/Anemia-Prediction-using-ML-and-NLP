# Anemia Prediction System – AI Hospital
**Final Year Project | MCA | Andhra University**
**Guide: K. Tulasi Krishna Kumar, Associate Professor**

---

## 📁 Project Structure

```
anemia_project/
├── app.py                   ← Flask backend (main server)
├── requirements.txt         ← Python dependencies
├── model/
│   ├── train_model.py       ← ML training script
│   ├── anemia_model.pkl     ← Saved Random Forest model (generated)
│   └── scaler.pkl           ← Saved MinMaxScaler (generated)
├── templates/
│   └── index.html           ← Main HTML page
└── static/
    ├── css/style.css        ← Dark theme stylesheet
    └── js/app.js            ← Frontend JavaScript
```

---

## ⚙️ Setup & Run

### Step 1 – Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2 – Train the Model
```bash
cd model
python train_model.py
```
This creates `anemia_model.pkl` and `scaler.pkl` in the model folder.

### Step 3 – Run the Flask App
```bash
python app.py
```

### Step 4 – Open in Browser
```
http://127.0.0.1:5000
```

---

## 🧠 ML Models Used

| Algorithm            | Role                        |
|---------------------|-----------------------------|
| Random Forest        | **Primary model (best)**    |
| Logistic Regression  | Comparison                  |
| Decision Tree        | Comparison                  |
| SVM                  | Comparison                  |

---

## 🩺 Features

- **Anemia prediction** based on HB, RBC, MCV, MCH, Gender, Age
- **NLP symptom analysis** (mild/moderate/severe classification)
- **Live donut chart** showing Anemic vs Normal ratio
- **Patient records table** with all predictions
- **CSV Export** of patient data
- **Reports page** with model performance comparison
- **Doctors page** with guide information

---

## 📊 Input Parameters

| Parameter | Description              | Normal Range     |
|-----------|--------------------------|-----------------|
| HB        | Hemoglobin level (g/dL)  | 12–18 g/dL      |
| RBC       | Red Blood Cell count     | 4.0–6.5 M/μL    |
| MCV       | Mean Corpuscular Volume  | 80–100 fL       |
| Gender    | Male / Female            | —               |
| Age       | Patient age (years)      | —               |
| Symptoms  | Text input (NLP analyzed)| —               |

---

## 🎨 Tech Stack

- **Backend:** Python, Flask
- **ML:** scikit-learn (Random Forest, Logistic Regression, Decision Tree, SVM)
- **Frontend:** HTML5, CSS3, JavaScript, Chart.js
- **Data:** Synthetic clinical dataset (1000 samples)
