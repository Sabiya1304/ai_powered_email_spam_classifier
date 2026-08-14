document.addEventListener("DOMContentLoaded", () => {
    const startButton = document.getElementById("start-btn");
    const questionContainer = document.getElementById("question-container");
    const questionText = document.getElementById("question-text");
    const optionsContainer = document.getElementById("options-container");
    const nextButton = document.getElementById("next-btn");
    const scoreContainer = document.getElementById("score-container");
    const scoreDisplay = document.getElementById("score");
    const restartButton = document.getElementById("restart-btn");
    const homeButton = document.getElementById("home-btn");
    homeButton.addEventListener("click", () => {
        window.location.href = "/home"; // Redirect to home page
    });

    let questions = [];
    let currentQuestionIndex = 0;
    let score = 0;

// Function to shuffle questions randomly using Fisher-Yates algorithm
function shuffleQuestions(array) {
    for (let i = array.length - 1; i > 0; i--) {
        let j = Math.floor(Math.random() * (i + 1));
        [array[i], array[j]] = [array[j], array[i]];
    }
}

async function loadQuestions() {
    try {
        let response = await fetch('/get-questions');  // Call Flask API
        let allQuestions = await response.json(); // Convert response to JSON
        
        // Shuffle questions and select 5 random ones
        let selectedQuestions = allQuestions.sort(() => 0.5 - Math.random()).slice(0, 5);
        console.log(selectedQuestions); // For testing, remove later
        
        startQuiz(selectedQuestions); // Pass questions to quiz function
    } catch (error) {
        console.error("Error loading questions:", error);
        questionText.textContent = "Failed to load questions. Try again later.";
    }
}

function startQuiz(selectedQuestions) {
    resetState();
    questions = selectedQuestions;
    currentQuestionIndex = 0;
    score = 0;

    document.getElementById("question-container").classList.remove("hidden"); // Show container

    showQuestion();
}


function showQuestion() {
    console.log("Showing question:", currentQuestionIndex); // Debugging

    resetState();
    if (currentQuestionIndex < questions.length) {
        let question = questions[currentQuestionIndex];
        console.log("Current Question:", question); // Debugging

        questionText.textContent = question.question;
        optionsContainer.innerHTML = ""; // Clear previous options

        question.options.forEach(option => {
            const button = document.createElement("button");
            button.textContent = option;
            button.classList.add("option-btn");
            button.addEventListener("click", () => selectAnswer(button, question.answer));
            optionsContainer.appendChild(button);
        });
    } else {
        showScore();
    }
}


    function selectAnswer(selectedButton, correctAnswer) {
        const buttons = document.querySelectorAll(".option-btn");
    
        buttons.forEach(button => {
            button.disabled = true; // Disable all buttons
    
            if (button.textContent === correctAnswer) {
                button.classList.add("correct"); // Make the correct answer green
            } else {
                button.classList.remove("correct", "incorrect"); // Reset styles
            }
        });
    
        if (selectedButton.textContent !== correctAnswer) {
            selectedButton.classList.add("incorrect"); // Only make the selected incorrect answer red
        }
    
        if (selectedButton.textContent === correctAnswer) {
            score++;
        }
    
        nextButton.style.display = "block"; // Show Next button
    }
    

    // Reset question UI
    function resetState() {
        nextButton.style.display = "none"; // Hide Next button
        optionsContainer.innerHTML = "";
    }

    // Show next question or final score
    nextButton.addEventListener("click", () => {
        currentQuestionIndex++;
        if (currentQuestionIndex < questions.length) {
            showQuestion();
        } else {
            showScore();
        }
    });
    function startConfetti() {
        let confettiCanvas = document.createElement("canvas");
        confettiCanvas.id = "confettiCanvas";
    
        // Apply styles directly to ensure it appears at the top
        confettiCanvas.style.position = "fixed";
        confettiCanvas.style.top = "0";
        confettiCanvas.style.left = "0";
        confettiCanvas.style.width = "100vw";
        confettiCanvas.style.height = "100vh";
        confettiCanvas.style.pointerEvents = "none"; // Avoids blocking interactions
        confettiCanvas.style.zIndex = "9999"; // Ensures it appears on top
    
        document.body.appendChild(confettiCanvas);
    
        const confettiSettings = { target: "confettiCanvas" };
        const confetti = new ConfettiGenerator(confettiSettings);
        confetti.render();
    
        // Stop confetti after 5 seconds
        setTimeout(() => {
            confetti.clear();
            document.body.removeChild(confettiCanvas);
        }, 5000);
    }
    

    // Display score and update leaderboard
function showScore() {
    questionText.textContent = "Quiz Completed!";
    optionsContainer.innerHTML = "";
    scoreDisplay.textContent = `${score} / ${questions.length}`;
    scoreContainer.classList.remove("hidden");

    nextButton.style.display = "none"; // Hide Next button
    restartButton.classList.remove("hidden"); // Show Restart button
    

    // Start Confetti Animation 🎉
    startConfetti();

}

// // Save user score to leaderboard
// function saveToLeaderboard() {
//     let username = localStorage.getItem("loggedInUser") || "Guest";
//     let leaderboard = JSON.parse(localStorage.getItem("leaderboard")) || [];

//     // Store score and prevent duplicate usernames
//     let existingUser = leaderboard.find(user => user.username === username);
//     if (existingUser) {
//         existingUser.score = Math.max(existingUser.score, score); // Update only if higher
//     } else {
//         leaderboard.push({ username, score });
//     }

//     // Sort leaderboard by highest score
//     leaderboard.sort((a, b) => b.score - a.score);

//     // Save updated leaderboard
//     localStorage.setItem("leaderboard", JSON.stringify(leaderboard));

//     // Display leaderboard preview
//     displayLeaderboard();
// }

// // Display leaderboard under score section
// function displayLeaderboard() {
//     leaderboardContainer.innerHTML = `<h3>🏆 Leaderboard</h3>`;
//     let leaderboard = JSON.parse(localStorage.getItem("leaderboard")) || [];

//     leaderboard.slice(0, 5).forEach((entry, index) => {
//         let item = document.createElement("p");
//         item.innerHTML = `<strong>${index + 1}. ${entry.username}</strong> - ${entry.score} pts`;
//         leaderboardContainer.appendChild(item);
//     });
// }
// // Redirect to the leaderboard page when the button is clicked
// function gotoHome() {
//     window.location.href = "/";
// }



    // Restart Quiz
    restartButton.addEventListener("click", () => {
        startButton.classList.remove("hidden"); // Show start button again
        scoreContainer.classList.add("hidden");
        questionContainer.classList.add("hidden"); // Hide questions until restarted
        restartButton.classList.add("hidden"); // Hide Restart button
    });

    // Start quiz on button click
    startButton.addEventListener("click", () => {
        loadQuestions(); // This will fetch questions and then call startQuiz()
    });
});
