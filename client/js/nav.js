//adds a "Users" button to the nav bar, but only when an admin is logged in.
//the role was saved by login.js. the server still checks the role on every request,

const savedRole = localStorage.getItem("role");
const navBar = document.querySelector("nav");

if (savedRole === "admin" && navBar && !navBar.querySelector('a[href="admin.html"]')) {
    const usersLink = document.createElement("a");
    usersLink.href = "admin.html";
    usersLink.textContent = "Users";     
    navBar.appendChild(usersLink);
}
