
import pandas as pd
import joblib
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import os
from sklearn.preprocessing import LabelEncoder

# --- Configuración de la app ---
app = FastAPI(
    title="API de Predicción de Partidos de Fútbol",
    description="Una API para predecir resultados de la Liga Peruana usando un modelo de CatBoost.",
    version="1.0.0"
)

# --- Rutas a los archivos ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, '..', 'modelo')
DATA_DIR = os.path.join(BASE_DIR, '..', 'datos')

# --- Carga de modelos y datos ---
try:
    model = joblib.load(os.path.join(MODEL_DIR, 'modelo_CatBoost.pkl'))
    scaler = joblib.load(os.path.join(MODEL_DIR, 'scaler.pkl'))
    le_home = joblib.load(os.path.join(MODEL_DIR, 'label_encoder_home.pkl'))
    le_away = joblib.load(os.path.join(MODEL_DIR, 'label_encoder_away.pkl'))
    
    df_processed = pd.read_csv(os.path.join(DATA_DIR, 'Liga_1_Matches_Processed.csv'))
    df_processed['DateTime'] = pd.to_datetime(df_processed['DateTime'])
    
    # Recrear el codificador de resultados ya que no se guardó
    le_result = LabelEncoder()
    le_result.fit(df_processed['Result'])

    print("✅ Modelos y datos cargados exitosamente.")

except FileNotFoundError as e:
    print(f"❌ Error: No se encontró el archivo {e.filename}. Asegúrate de que los archivos del modelo y datos están en las carpetas correctas.")
    model = None

# --- Middleware de CORS ---
# Esto es crucial para permitir que tu frontend (en otro puerto) se comunique con el backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite cualquier origen. Para producción, deberías limitarlo.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Modelos Pydantic ---
class MatchPredictionRequest(BaseModel):
    home_team: str
    away_team: str

# --- Funciones de Ingeniería de Características ---
def calcular_forma(equipo, fecha, df, ventana=5):
    partidos_anteriores = df[
        ((df['Home Team'] == equipo) | (df['Away Team'] == equipo)) &
        (df['DateTime'] < fecha)
    ].tail(ventana)

    if len(partidos_anteriores) == 0:
        return 0.5

    puntos = 0
    for _, partido in partidos_anteriores.iterrows():
        if partido['Home Team'] == equipo:
            if partido['Result'] == 'W': puntos += 3
            elif partido['Result'] == 'D': puntos += 1
        else:
            if partido['Result'] == 'L': puntos += 3
            elif partido['Result'] == 'D': puntos += 1
    
    return puntos / (3 * len(partidos_anteriores))

# --- Endpoints de la API ---
@app.get("/teams", summary="Obtener la lista de equipos disponibles")
async def get_teams():
    if model is None: raise HTTPException(status_code=500, detail="Modelo no cargado.")
    return {"teams": sorted(list(le_home.classes_))}

@app.post("/predict", summary="Predecir el resultado de un partido")
async def predict(request: MatchPredictionRequest):
    if model is None: raise HTTPException(status_code=500, detail="Modelo no cargado.")

    home_team = request.home_team
    away_team = request.away_team

    if home_team not in le_home.classes_ or away_team not in le_away.classes_:
        raise HTTPException(status_code=400, detail="Uno o ambos equipos no son válidos.")

    fecha_partido = pd.Timestamp.now()

    forma_local = calcular_forma(home_team, fecha_partido, df_processed)
    forma_visitante = calcular_forma(away_team, fecha_partido, df_processed)
    diferencia_calidad = forma_local - forma_visitante
    es_local = 1
    
    dia_semana = fecha_partido.dayofweek
    dias_dummies = [1 if i == dia_semana else 0 for i in range(7)]

    home_team_encoded = le_home.transform([home_team])[0]
    away_team_encoded = le_away.transform([away_team])[0]

    feature_columns = [
        'Diferencia_Calidad', 'Es_Local', 'Dia_0', 'Dia_1', 'Dia_2', 'Dia_3', 
        'Dia_4', 'Dia_5', 'Dia_6', 'Home Team_encoded', 'Away Team_encoded'
    ]
    
    features_vector = [
        diferencia_calidad, es_local, *dias_dummies, 
        home_team_encoded, away_team_encoded
    ]
    
    X_pred = pd.DataFrame([features_vector], columns=feature_columns)
    X_pred_scaled = scaler.transform(X_pred)

    prediction_encoded = model.predict(X_pred_scaled)[0]
    prediction_proba = model.predict_proba(X_pred_scaled)[0]
    
    prediction_label = le_result.inverse_transform([prediction_encoded])[0]

    if prediction_label == 'W':
        resultado_texto = f"Victoria {home_team}"
    elif prediction_label == 'L':
        resultado_texto = f"Victoria {away_team}"
    else:
        resultado_texto = "Empate"

    prob_d = prediction_proba[list(le_result.classes_).index('D')]
    prob_l = prediction_proba[list(le_result.classes_).index('L')]
    prob_w = prediction_proba[list(le_result.classes_).index('W')]

    return {
        "home_team": home_team,
        "away_team": away_team,
        "prediction": resultado_texto,
        "confidence": {
            "prob_victoria_local": round(prob_w, 2),
            "prob_empate": round(prob_d, 2),
            "prob_victoria_visitante": round(prob_l, 2)
        }
    }

# --- Para ejecutar la app localmente ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
