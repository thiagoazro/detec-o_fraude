import os
import mlflow
import mlflow.pyfunc
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel

TRACKING_URI = os.environ.get("MLFLOW_TRACKING_URI", "http://mlflow-svc:5000")
MODEL_URI = os.environ.get("MODEL_URI", "models:/fraud-xgb/Production")

mlflow.set_tracking_uri(TRACKING_URI)
model = mlflow.pyfunc.load_model(MODEL_URI)

app = FastAPI(title="Fraud Detection API (XGBoost + MLflow)")

class PredictRequest(BaseModel):
    x: list[list[float]]  # batch: [[...],[...]]

@app.get("/health")
def health():
    return {"status": "ok", "model_uri": MODEL_URI}

@app.post("/predict")
def predict(req: PredictRequest):
    X = np.array(req.x, dtype=float)
    preds = model.predict(X)
    # preds = probabilidade (se o pyfunc estiver retornando prob); ou classe (depende)
    return {"predictions": preds.tolist()}
