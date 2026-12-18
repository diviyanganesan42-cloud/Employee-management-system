
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const username = document.getElementById("username").value.trim();
        const password = document.getElementById("password").value;
        const message = document.getElementById("message");

        if (username === "" || password === "") {
            message.textContent = "Please enter username and password.";
            message.style.color = "#f87171";
            return;
        }

        message.textContent = "Input received. Backend login connection is next.";
        message.style.color = "#60a5fa";
    });
}
