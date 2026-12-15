//the admin page: shows a table of every user.
//the server only sends the list to admins, so this page cannot show anything to a student.
//needs js/config.js (the server address) to load first

//check whether the user has an authentication token
const token = localStorage.getItem("token");
//if there is no token, redirect the user to the login page
if (!token) {
    window.location.href = "login.html";
}

//find the parts of the page we use
const userSummary = document.getElementById("user-summary");
const adminMessage = document.getElementById("admin-message");
const usersBody = document.getElementById("users-body");
const usersTable = document.getElementById("users-table");

//adds one row to the table
function addRow(user) {
    const row = document.createElement("tr");

    const cells = [user.id, user.email, user.role, user.rides_posted, user.rides_booked];
    cells.forEach(function (value, position) {
        const cell = document.createElement("td");
        cell.textContent = value;          //textContent means an email can never run as code
        if (position === 2 && value === "admin") {
            cell.className = "role-admin"; //makes the word admin stand out
        }
        row.appendChild(cell);
    });

    usersBody.appendChild(row);
}

//asks the server for the users and fills the table
async function loadUsers() {
    try {
        const response = await fetch(API_BASE_URL + "/admin/users", {
            headers: { Authorization: "Bearer " + token }
        });

        //read the answer, but cope with the server sending something that is not JSON
        let data = {};
        try {
            data = await response.json();
        } catch (error) {
            //not JSON, so data stays empty
        }

        //the token is old or not accepted, so log in again
        if (response.status === 401) {
            localStorage.removeItem("token");
            window.location.href = "login.html";
            return;
        }
        //logged in, but not an admin
        if (response.status === 403) {
            usersTable.style.display = "none";
            adminMessage.textContent = "Only admins can see this page.";
            return;
        }
        if (!response.ok) {
            adminMessage.textContent = data.error || "The server had a problem (status " + response.status + "). Check the server window.";
            return;
        }

        data.users.forEach(addRow);
        const admins = data.users.filter(function (user) {
            return user.role === "admin";
        }).length;
        userSummary.textContent = data.users.length + " users (" + admins + " admin)";
    } catch (error) {
        adminMessage.textContent = "Could not reach the server. Is it running?";
    }
}

if (token) {
    loadUsers();
}
