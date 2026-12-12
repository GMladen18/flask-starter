// Interactive visual exercises for the accessible sign-language course.
// Everything also has a text fallback inside <details>.

document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-quiz]").forEach((quiz) => {
        const button = quiz.querySelector('[data-action="check-quiz"]');
        const feedback = quiz.querySelector("[data-quiz-feedback]");
        const correctIndex = Number(quiz.dataset.correct);
        if (!button || !feedback) {
            return;
        }

        quiz.addEventListener("submit", (event) => event.preventDefault());

        button.addEventListener("click", () => {
            const selected = quiz.querySelector('input[type="radio"]:checked');
            if (!selected) {
                feedback.textContent = "Избери един отговор, преди да провериш.";
                feedback.className = "quiz__feedback quiz__feedback--hint";
                return;
            }

            const selectedIndex = Number(selected.dataset.optionIndex);
            if (selectedIndex === correctIndex) {
                feedback.textContent =
                    `Правилно! ${quiz.dataset.correctText}. ${quiz.dataset.explanation}`;
                feedback.className = "quiz__feedback quiz__feedback--correct";
                quiz.classList.add("quiz--solved");
            } else {
                feedback.textContent =
                    "Още не е правилният отговор. Опитай отново или отвори обяснението.";
                feedback.className = "quiz__feedback quiz__feedback--wrong";
            }
        });
    });
});
