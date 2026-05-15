document.addEventListener('DOMContentLoaded', () => {
    const timerElement = document.getElementById('time-display');
    if (!timerElement) return;

    // Time in seconds (e.g., 5 minutes = 300)
    let timeLeft = 300;

    const updateTimer = () => {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;

        // Format to mm:ss
        timerElement.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;

        if (timeLeft <= 0) {
            clearInterval(timerInterval);
            alert("Time is up! Submitting quiz automatically.");
            document.getElementById('quiz-form').submit();
        } else if (timeLeft <= 60) {
            // Make timer red when less than 1 minute left
            timerElement.style.color = '#ef4444';
        }

        timeLeft--;
    };

    // Initial call
    updateTimer();

    // Update every second
    const timerInterval = setInterval(updateTimer, 1000);
});
