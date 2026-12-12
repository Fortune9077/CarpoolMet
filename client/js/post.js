//find the form and the place where messages will be shown
const postForm = document.getElementById("search-form");
const statusMessage = document.getElementById("status-message");

//you must be logged in to post, so look for the token saved at login
const token = localStorage.getItem("token");
if (!token) {
    //no token means not logged in, so go to the login page
    window.location.href = "login.html";
}

//runs when someone clicks 'Post my Ride'
postForm.addEventListener("submit", async function (event) {
    //stops the page refreshing
    event.preventDefault();
    statusMessage.textContent = "Posting your ride...";

    //build the ride from what the person typed
    //seats and price are turned into numbers because the server expects numbers
    const ride = {
        pickup: document.getElementById("pickup").value,
        destination: document.getElementById("destination").value,
        date: document.getElementById("date").value,
        time: document.getElementById("time").value,
        seats: Number(document.getElementById("seats").value),
        price: Number(document.getElementById("seat-price").value),
        accessible: document.getElementById("wheelchair").checked
    };

    try {
        //send the ride to the server, with the token to prove who we are
        const response = await fetch(API_BASE_URL + "/rides", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + token
            },
            body: JSON.stringify(ride)
        });
        const data = await response.json();

        if (response.status === 201) {
            //201 means the ride was saved
            statusMessage.textContent = "Ride posted!";
            postForm.reset();
        } else if (response.status === 401) {
            //401 means the token is missing or has expired, so log in again
            localStorage.removeItem("token");
            window.location.href = "login.html";
        } else {
            //400 means the server did not like something, so show its message
            statusMessage.textContent = data.error;
        }
    } catch (error) {
        //the server could not be reached at all
        statusMessage.textContent = "Could not reach the server. Is it running?";
    }
});