import pickle
import numpy as np

with open("model.pkl", "rb") as f:
    model = pickle.load(f)

def preprocess(data):
    return [
        data.get("Age", 0),
        data.get("Parch", 0),
        data.get("SibSp", 0),
        1 if data.get("Embarked") == "S" else 0,
        1 if data.get("Sex") == "male" else 0,
        data.get("Pclass", 3),
        data.get("Fare", 0),
        1 if data.get("Embarked") == "Q" else 0
    ]

def predict(data):
    features = preprocess(data)
    X = np.array(features).reshape(1, -1)

    pred = model.predict(X)[0]
    prob = model.predict_proba(X)[0][1]

    return {
        "survived": int(pred),
        "probability": float(prob)
    }