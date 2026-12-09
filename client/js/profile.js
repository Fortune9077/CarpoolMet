//find the parts of the page we need
const emailText = document.getElementById("profile-email");
const logoutButton = document.getElementById("logout-button");

//get what was saved when the user logged in
const token = localStorage.getItem("token");
const email = localStorage.getItem("email");

//if there is no saved login, send the user to the login page
if (!token || !email) {
    window.location.href = "login.html";
} else {
    //show the email on the page
    emailText.textContent = email;
        //put the first letter of the email in the round picture
    document.getElementById("avatar").textContent = email.charAt(0).toUpperCase();
}

//runs when the Log out button is pressed
logoutButton.addEventListener("click", function () {
    //remove everything saved at login
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    localStorage.removeItem("email");

    //go back to the login page
    window.location.href = "login.html";
});