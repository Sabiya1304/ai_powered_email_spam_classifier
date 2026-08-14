document.addEventListener("DOMContentLoaded", function () {
    // Function to apply blur effect on background
    function toggleBlur() {
        document.body.classList.add('blur-background');
    }

    // Function to remove the blur effect when closing login/register form
    function removeBlur() {
        document.body.classList.remove('blur-background');
    }

    // Add event listeners to your buttons or links for blur effect
    const loginButton = document.getElementById('login-button');
    const registerButton = document.getElementById('register-button');

    if (loginButton) {
        loginButton.addEventListener('click', toggleBlur);
    }

    if (registerButton) {
        registerButton.addEventListener('click', toggleBlur);
    }

    // Add event listener for closing the form and removing the blur effect
    const closeButton = document.getElementById('close-form');
    if (closeButton) {
        closeButton.addEventListener('click', removeBlur);
    }

    // Theme switching functionality
    const lightThemeButton = document.getElementById('light-theme');
    const darkThemeButton = document.getElementById('dark-theme');
    const body = document.body;

    // Check if the theme was previously set
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        body.classList.add(savedTheme); // Apply saved theme
    }

    // Apply Light Theme
    if (lightThemeButton) {
        lightThemeButton.addEventListener('click', () => {
            body.classList.remove('dark-mode');
            body.classList.add('light-mode');
            localStorage.setItem('theme', 'light-mode'); // Save light mode preference
        });
    }

    // Apply Dark Theme
    if (darkThemeButton) {
        darkThemeButton.addEventListener('click', () => {
            body.classList.remove('light-mode');
            body.classList.add('dark-mode');
            localStorage.setItem('theme', 'dark-mode'); // Save dark mode preference
        });
    }
});
