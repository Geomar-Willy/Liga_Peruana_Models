
document.addEventListener('DOMContentLoaded', () => {

    const API_URL = 'http://127.0.0.1:8000';

    const homeTeamDropdown = document.getElementById('home-team');
    const awayTeamDropdown = document.getElementById('away-team');
    const predictButton = document.getElementById('predict-button');
    const resultContainer = document.getElementById('result-container');

    // Elementos del resultado
    const homeLogo = document.getElementById('home-logo');
    const awayLogo = document.getElementById('away-logo');
    const homeTeamName = document.getElementById('home-team-name');
    const awayTeamName = document.getElementById('away-team-name');
    const predictionText = document.getElementById('prediction-text');
    const confidenceBars = document.getElementById('confidence-bars');

    // --- 1. Cargar equipos en los dropdowns ---
    fetch(`${API_URL}/teams`)
        .then(response => response.json())
        .then(data => {
            const teams = data.teams.sort(); // Ordenar alfabéticamente
            
            const defaultOption = '<option value="" disabled selected>Selecciona un equipo</option>';
            homeTeamDropdown.innerHTML = defaultOption;
            awayTeamDropdown.innerHTML = defaultOption;

            teams.forEach(team => {
                const option = document.createElement('option');
                option.value = team;
                option.textContent = team;
                homeTeamDropdown.appendChild(option.cloneNode(true));
                awayTeamDropdown.appendChild(option);
            });
        })
        .catch(error => {
            console.error('Error al cargar los equipos:', error);
            alert('No se pudieron cargar los equipos. Asegúrate de que el backend esté funcionando.');
        });

    // --- 2. Event Listener para el botón de predecir ---
    predictButton.addEventListener('click', () => {
        const homeTeam = homeTeamDropdown.value;
        const awayTeam = awayTeamDropdown.value;

        if (!homeTeam || !awayTeam) {
            alert('Por favor, selecciona ambos equipos.');
            return;
        }

        if (homeTeam === awayTeam) {
            alert('Los equipos no pueden ser los mismos.');
            return;
        }

        predictButton.disabled = true;
        predictButton.textContent = 'Analizando...';
        resultContainer.classList.add('hidden');

        // --- 3. Llamada a la API de predicción ---
        fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                home_team: homeTeam, 
                away_team: awayTeam 
            }),
        })
        .then(response => response.json())
        .then(data => {
            if (data.detail) { // FastAPI puede devolver errores en 'detail'
                throw new Error(data.detail);
            }
            displayResults(data);
        })
        .catch(error => {
            console.error('Error en la predicción:', error);
            alert(`Error en la predicción: ${error.message}`);
        })
        .finally(() => {
            predictButton.disabled = false;
            predictButton.textContent = 'Predecir Partido';
        });
    });

    // --- 4. Función para mostrar los resultados ---
    function displayResults(data) {
        homeTeamName.textContent = data.home_team;
        awayTeamName.textContent = data.away_team;
        
        // Usar placeholders para los logos
        homeLogo.src = `images/${data.home_team}.png`;
        awayLogo.src = `images/${data.away_team}.png`;
        
        const placeholder = 'https://via.placeholder.com/100/16213e/FFFFFF?text=LOGO';
        homeLogo.onerror = () => { homeLogo.src = placeholder; };
        awayLogo.onerror = () => { awayLogo.src = placeholder; };

        predictionText.textContent = data.prediction;

        confidenceBars.innerHTML = '';
        if (data.confidence && typeof data.confidence === 'object') {
            const confidenceData = [
                { label: `Victoria ${data.home_team}`, value: data.confidence.prob_victoria_local },
                { label: 'Empate', value: data.confidence.prob_empate },
                { label: `Victoria ${data.away_team}`, value: data.confidence.prob_victoria_visitante },
            ];

            confidenceData.forEach(item => {
                const barHtml = `
                    <div class="bar-container">
                        <div class="bar-label">
                            <span>${item.label}</span>
                            <span>${(item.value * 100).toFixed(0)}%</span>
                        </div>
                        <div class="bar-background">
                            <div class="bar-foreground" style="width: ${item.value * 100}%;"></div>
                        </div>
                    </div>
                `;
                confidenceBars.innerHTML += barHtml;
            });
        }

        resultContainer.classList.remove('hidden');
    }
});
