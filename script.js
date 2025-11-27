async function getRecommendations() {
    const input = document.getElementById('movieInput');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    const resultsSection = document.getElementById('results-section');
    const list = document.getElementById('recommendations-list');
    const errorDiv = document.getElementById('error-message');
    const searchedSpan = document.getElementById('searched-movie');

    const movieName = input.value.trim();
    if (!movieName) return;

    // UI Loading State
    btnText.classList.add('hidden');
    btnLoader.classList.remove('hidden');
    errorDiv.classList.add('hidden');
    resultsSection.classList.add('hidden');

    try {
        const response = await fetch('/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ movie_name: movieName })
        });

        const data = await response.json();

        // Reset Button
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');

        if (data.error) {
            errorDiv.textContent = data.error;
            errorDiv.classList.remove('hidden');
            // Shake animation
            errorDiv.animate([
                { transform: 'translateX(-10px)' },
                { transform: 'translateX(10px)' },
                { transform: 'translateX(0)' }
            ], { duration: 300 });
        } else {
            // Success
            searchedSpan.textContent = data.movie_found;
            list.innerHTML = '';

            data.recommendations.forEach(movie => {
                const card = document.createElement('div');
                card.className = 'movie-card';
                card.innerHTML = \
                    <span class="movie-title">\</span>
                    <span class="movie-genres">\</span>
                \;
                list.appendChild(card);
            });

            resultsSection.classList.remove('hidden');
        }

    } catch (err) {
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');
        errorDiv.textContent = "Server connection failed. Is python running?";
        errorDiv.classList.remove('hidden');
    }
}

document.getElementById('movieInput').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') getRecommendations();
});
