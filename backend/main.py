from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from sklearn.linear_model import SGDRegressor
from sklearn.preprocessing import StandardScaler
from pydantic import BaseModel
import datetime
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure frontend dir exists for mounting
os.makedirs("frontend", exist_ok=True)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

models = {}
scalers = {}

class ForecastRequest(BaseModel):
    date: str
    weather_condition: int
    is_special_event: int

class FeedbackRequest(BaseModel):
    date: str
    weather_condition: int
    is_special_event: int
    actual_covers: float
    actual_servers: float
    actual_cooks: float
    actual_chicken_kg: float
    actual_beef_kg: float
    actual_veggies_kg: float

@app.on_event("startup")
def startup_event():
    print("Initializing Model from Historical Data...")
    df = pd.read_csv("restaurant_data.csv")
    
    X1 = df[['day_of_week', 'is_weekend', 'weather_condition', 'is_special_event']].values
    y_covers = df['actual_covers'].values
    X2 = y_covers.reshape(-1, 1)

    scalers['x1'] = StandardScaler().fit(X1)
    scalers['x2'] = StandardScaler().fit(X2)

    features = ['covers', 'servers', 'cooks', 'chicken', 'beef', 'veggies']
    for f in features:
        # Use appropriate learning rate strategies to ensure it adjusts to feedback
        models[f] = SGDRegressor(max_iter=1000, tol=1e-3, learning_rate='invscaling', eta0=0.01)

    models['covers'].fit(scalers['x1'].transform(X1), y_covers)
    models['servers'].fit(scalers['x2'].transform(X2), df['actual_servers'].values)
    models['cooks'].fit(scalers['x2'].transform(X2), df['actual_cooks'].values)
    models['chicken'].fit(scalers['x2'].transform(X2), df['actual_chicken_kg'].values)
    models['beef'].fit(scalers['x2'].transform(X2), df['actual_beef_kg'].values)
    models['veggies'].fit(scalers['x2'].transform(X2), df['actual_veggies_kg'].values)
    print("Models ready!")

@app.get("/")
def read_root():
    # Will serve our vanilla UI
    index_path = os.path.join("frontend", "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Loading UI...</h1>")

@app.post("/api/forecast")
def get_forecast(req: ForecastRequest):
    dt = datetime.datetime.strptime(req.date, "%Y-%m-%d")
    day_of_week = dt.weekday()
    is_weekend = 1 if day_of_week >= 5 else 0

    x1_input = np.array([[day_of_week, is_weekend, req.weather_condition, req.is_special_event]])
    x1_scaled = scalers['x1'].transform(x1_input)

    pred_covers = models['covers'].predict(x1_scaled)[0]
    pred_covers = max(0, int(round(pred_covers)))

    x2_input = np.array([[pred_covers]])
    x2_scaled = scalers['x2'].transform(x2_input)

    pred_servers = max(1, int(round(models['servers'].predict(x2_scaled)[0])))
    pred_cooks = max(1, int(round(models['cooks'].predict(x2_scaled)[0])))
    pred_chicken = max(0, round(models['chicken'].predict(x2_scaled)[0], 1))
    pred_beef = max(0, round(models['beef'].predict(x2_scaled)[0], 1))
    pred_veggies = max(0, round(models['veggies'].predict(x2_scaled)[0], 1))

    return {
        "covers": pred_covers,
        "servers": pred_servers,
        "cooks": pred_cooks,
        "chicken_kg": pred_chicken,
        "beef_kg": pred_beef,
        "veggies_kg": pred_veggies
    }

@app.post("/api/feedback")
def submit_feedback(req: FeedbackRequest):
    # Online learning step! Adjust weights based on accurate daily data.
    dt = datetime.datetime.strptime(req.date, "%Y-%m-%d")
    day_of_week = dt.weekday()
    is_weekend = 1 if day_of_week >= 5 else 0

    # 1. Update covers model
    x1_input = np.array([[day_of_week, is_weekend, req.weather_condition, req.is_special_event]])
    x1_scaled = scalers['x1'].transform(x1_input)
    models['covers'].partial_fit(x1_scaled, [req.actual_covers])

    # 2. Update dependent models using the *actual* covers
    x2_input = np.array([[req.actual_covers]])
    x2_scaled = scalers['x2'].transform(x2_input)
    models['servers'].partial_fit(x2_scaled, [req.actual_servers])
    models['cooks'].partial_fit(x2_scaled, [req.actual_cooks])
    models['chicken'].partial_fit(x2_scaled, [req.actual_chicken_kg])
    models['beef'].partial_fit(x2_scaled, [req.actual_beef_kg])
    models['veggies'].partial_fit(x2_scaled, [req.actual_veggies_kg])

    return {"status": "success", "message": "Feedback integrated. Model coefficients updated."}
