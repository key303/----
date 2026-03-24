import numpy as np
from sklearn.linear_model import LogisticRegression
import joblib
import os

MODEL_PATH = os.path.join('data', 'health_demo_model.pkl')

def train_demo_model():
    X = np.array([
        [1, 1, 1],
        [1, 0, 0],
        [0, 1, 1],
        [0, 0, 0]
    ])
    y = np.array([1, 0, 1, 0])
    clf = LogisticRegression()
    clf.fit(X, y)
    os.makedirs('data', exist_ok=True)
    joblib.dump(clf, MODEL_PATH)

def predict_risk(features):
    if not os.path.exists(MODEL_PATH):
        train_demo_model()
    model = joblib.load(MODEL_PATH)
    pred = model.predict([features])[0]
    prob = model.predict_proba([features])[0].tolist()
    return int(pred), prob