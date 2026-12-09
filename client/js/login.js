//find the parts of the page we need
const form = document.getElementById("login-form");
const emailBox = document.getElementById("email");
const passwordBox = document.getElementById("password");
const errorText = document.getElementById("error-message");

//address of the server (WILL COME FROM CONFIG.JS LATER ON)
const API_URL = "http://localhost:8080";

//runs when the Log In button is pressed
form.addEventListener("submit", async function (event) {
    //stops the page reloading
    event.preventDefault();

    //clears any old error message
    errorText.textContent = "";

    const email = emailBox.value.trim();
    const password = passwordBox.value;

    //checks if both input boxes are filled in
    if (email === "" || password === "") {
        errorText.textContent = "Please enter your email and password.";
        return;
    }

    //checks if email is a Cardiff Met address
    if (!email.toLowerCase().endsWith("@outlook.cardiffmet.ac.uk")) {
        errorText.textContent = "Please use your Cardiff Met email";
        return;
    }

    try {
        //sends the email and password to the server
        const response = await fetch(API_URL + "/auth/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: email, password: password })
        });
        const data = await response.json();

        if (response.ok) {
            //login worked so it saves the token and role, then goes to the search page
            localStorage.setItem("token", data.token);
            localStorage.setItem("role", data.user.role);
            localStorage.setItem("email", data.user.email);
            window.location.href = "search.html";
        } else {
            //login failed so it shows the server's message
            errorText.textContent = data.error;
        }
    } catch (error) {
        //the server could not be reached errror message
        errorText.textContent = "Could not reach the server. Please try again.";
    }
});