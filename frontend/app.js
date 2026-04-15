document.addEventListener('DOMContentLoaded', () => {
    
    // Set default date to today
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('forecast-date').value = today;
    document.getElementById('fb-date').value = today;

    const btnPredict = document.getElementById('btn-predict');
    const forecastResults = document.getElementById('forecast-results');
    
    // Elements for results
    const resCovers = document.getElementById('res-covers');
    const resServers = document.getElementById('res-servers');
    const resCooks = document.getElementById('res-cooks');
    const resChicken = document.getElementById('res-chicken');
    const resBeef = document.getElementById('res-beef');
    const resVeggies = document.getElementById('res-veggies');

    // Forecast Fetch
    btnPredict.addEventListener('click', async () => {
        const date = document.getElementById('forecast-date').value;
        const weather = document.getElementById('forecast-weather').value;
        const event = document.getElementById('forecast-event').value;

        if (!date) return alert("Please select a date.");

        const payload = {
            date: date,
            weather_condition: parseInt(weather),
            is_special_event: parseInt(event)
        };

        try {
            // Using absolute URL or relative if served from same host
            const response = await fetch('/api/forecast', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();

            // Setup Data
            resCovers.textContent = data.covers;
            resServers.textContent = data.servers;
            resCooks.textContent = data.cooks;
            resChicken.textContent = data.chicken_kg;
            resBeef.textContent = data.beef_kg;
            resVeggies.textContent = data.veggies_kg;

            // Show with animation
            forecastResults.style.display = 'grid';
            forecastResults.style.animation = 'none';
            setTimeout(() => forecastResults.style.animation = 'slideUp 0.5s ease', 10);
            
        } catch (error) {
            console.error("Error fetching forecast:", error);
            alert("Ensure the backend API is running.");
        }
    });

    // Feedback Submission
    const feedbackForm = document.getElementById('feedback-form');
    const feedbackSuccess = document.getElementById('feedback-success');

    feedbackForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const payload = {
            date: document.getElementById('fb-date').value,
            weather_condition: parseInt(document.getElementById('fb-weather').value),
            is_special_event: parseInt(document.getElementById('fb-event').value),
            actual_covers: parseFloat(document.getElementById('fb-covers').value),
            actual_servers: parseFloat(document.getElementById('fb-servers').value),
            actual_cooks: parseFloat(document.getElementById('fb-cooks').value),
            actual_chicken_kg: parseFloat(document.getElementById('fb-chicken').value),
            actual_beef_kg: parseFloat(document.getElementById('fb-beef').value),
            actual_veggies_kg: parseFloat(document.getElementById('fb-veggies').value)
        };

        try {
            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await response.json();

            if (data.status === 'success') {
                feedbackSuccess.style.display = 'block';
                setTimeout(() => feedbackSuccess.style.display = 'none', 5000);
                feedbackForm.reset();
                document.getElementById('fb-date').value = today; // reset date
            }

        } catch (error) {
            console.error("Error submitting feedback:", error);
            alert("Failed to submit feedback. Check console.");
        }
    });
});
