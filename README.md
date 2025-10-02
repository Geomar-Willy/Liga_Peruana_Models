# Proyecto de Predicción de Partidos de Fútbol de la Liga Peruana

Este proyecto es una aplicación web que predice los resultados de los partidos de fútbol de la Liga 1 de Perú utilizando un modelo de Machine Learning. La aplicación cuenta con un backend desarrollado en FastAPI y un frontend en HTML, CSS y JavaScript.

## Capturas de Pantalla

Aquí puedes ver cómo se ve la aplicación:

|                   Captura 1                   |                   Captura 2                   |
| :--------------------------------------------: | :--------------------------------------------: |
| ![Captura de pantalla 1](docs/images/image1.jpg) | ![Captura de pantalla 2](docs/images/image2.jpg) |
|                     image1                     |                     image2                     |

|                   Captura 3                   |                   Captura 4                   |
| :--------------------------------------------: | :--------------------------------------------: |
| ![Captura de pantalla 3](docs/images/image3.jpg) | ![Captura de pantalla 4](docs/images/image4.jpg) |
|                     image3                     |                     image4                     |

|                   Captura 5                   |                   Captura 6                   |
| :--------------------------------------------: | :--------------------------------------------: |
| ![Captura de pantalla 5](docs/images/image5.jpg) | ![Captura de pantalla 6](docs/images/image6.jpg) |
|                     image5                     |                     image6                     |

## Características

- **Predicción de Resultados:** Selecciona un equipo local y uno visitante para obtener una predicción del resultado del partido (Victoria Local, Empate, Victoria Visitante).
- **Interfaz Moderna:** Diseño atractivo y fácil de usar con un tema oscuro.
- **Logos de Equipos:** Muestra los logos de los equipos seleccionados.
- **API RESTful:** Backend con FastAPI que expone endpoints para obtener la lista de equipos y realizar predicciones.

## Tecnologías Utilizadas

- **Backend:**
  - Python 3.12
  - FastAPI
  - Uvicorn
  - Pandas
  - Scikit-learn
  - CatBoost
- **Frontend:**
  - HTML5
  - CSS3
  - JavaScript
- **Modelo de Machine Learning:**
  - CatBoost Classifier

## Instalación

Sigue estos pasos para configurar el entorno de desarrollo:

### Prerrequisitos

- Python 3.12 o superior
- Node.js y npm (opcional, para desarrollo frontend)

### Pasos

1. **Clona el repositorio:**

   ```bash
   git clone https://github.com/Geomar-Willy/Liga_Peruana_Models
   cd 
   ```
2. **Configura el Backend:**

   - Navega a la carpeta `backend`:
     ```bash
     cd backend
     ```
   - Crea un entorno virtual:
     ```bash
     python -m venv venv
     ```
   - Activa el entorno virtual:
     - En Windows:
       ```bash
       venv\Scripts\activate
       ```
     - En macOS/Linux:
       ```bash
       source venv/bin/activate
       ```
   - Instala las dependencias:
     ```bash
     pip install -r requirements.txt
     ```
3. **Configura el Frontend:**

   - No se requiere instalación para el frontend. Simplemente abre el archivo `frontend/index.html` en tu navegador.

## Uso

1. **Inicia el Backend:**

   - Asegúrate de estar en la carpeta `backend` con el entorno virtual activado.
   - Inicia el servidor de FastAPI:
     ```bash
     uvicorn main:app --reload
     ```
   - El backend estará disponible en `http://127.0.0.1:8000`.
2. **Usa la Aplicación:**

   - Abre el archivo `frontend/index.html` en tu navegador web.
   - Selecciona los equipos y haz clic en "Predecir" para ver el resultado.

## Endpoints de la API

- `GET /teams`: Retorna una lista de todos los equipos disponibles.
- `POST /predict`: Acepta un JSON con los nombres del equipo local y visitante y retorna la predicción.
  - **Request Body:**
    ```json
    {
      "home_team": "Nombre del Equipo Local",
      "away_team": "Nombre del Equipo Visitante"
    }
    ```
  - **Response Body:**
    ```json
    {
      "prediction": "Resultado (W, L, o D)"
    }
    ```

## Modelo de Machine Learning

El modelo utilizado es un `CatBoostClassifier` entrenado con datos históricos de partidos de la Liga 1 de Perú desde 2014 hasta 2024. El preprocesamiento y entrenamiento del modelo se encuentran en los notebooks de Jupyter en la carpeta `notebook`.

## Futuro Trabajo

- Añadir más características al modelo (ej. estadísticas de jugadores, clima).
- Desplegar la aplicación en un servicio en la nube.
- Mejorar la interfaz de usuario con más visualizaciones y estadísticas.
