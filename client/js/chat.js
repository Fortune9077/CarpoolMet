//the chat page: my conversations on the left, the live chat on the right.
//needs js/config.js (the server address) and the Socket.IO library to load first

//check whether the user has an authentication token
const token = localStorage.getItem("token");
//if there is no token, redirect the user to the login page
if (!token) {
    window.location.href = "login.html";
}

//find the parts of the page we use
const conversationList = document.getElementById("conversation-list");
const noChatsMessage = document.getElementById("no-chats");
const chatTitle = document.getElementById("chat-title");
const leaveButton = document.getElementById("leave-button");
const chatInfo = document.getElementById("chat-info");
const chatMessages = document.getElementById("chat-messages");
const messageText = document.getElementById("message-text");
const sendButton = document.getElementById("send-message");

//things we remember while the page is open
let places = {};            //place code -> readable name, from data/places.json
let chats = [];             //the conversations: [{ride_id, pickup, destination, departure_time, role}]
let myUserId = null;        //my own user id, sent by the server
let currentRideId = null;   //the ride whose chat is open (null when none is open)
let shownIds = new Set();   //ids of the messages already on screen, so none appear twice
let socket = null;          //the WebSocket connection

//turns a place code into a readable name
function placeName(code) {
    return places[code] ? places[code].name : code;
}

//readable date and time
function formatTime(isoText) {
    return new Date(isoText).toLocaleString("en-GB", {
        weekday: "short",
        day: "numeric",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
    });
}

//reads the place names (it is fine if this fails, the codes are shown instead)
async function loadPlaces() {
    try {
        const response = await fetch("data/places.json");
        places = await response.json();
    } catch (error) {
        places = {};
    }
}

//asks the server for the rides I drive or have booked
async function loadChats() {
    try {
        const response = await fetch(API_BASE_URL + "/my-chats", {
            headers: { Authorization: "Bearer " + token }
        });
        //the token is old or not accepted, so log in again
        if (response.status === 401) {
            localStorage.removeItem("token");
            window.location.href = "login.html";
            return false;
        }
        const data = await response.json();
        myUserId = data.user_id;
        chats = data.chats;
        return true;
    } catch (error) {
        chatInfo.textContent = "Could not reach the server. Is it running?";
        return false;
    }
}

//draws the list of conversations on the left
function renderConversations() {
    conversationList.replaceChildren();
    noChatsMessage.style.display = chats.length === 0 ? "block" : "none";

    chats.forEach(function (chat) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "conversation";
        if (chat.ride_id === currentRideId) {
            button.classList.add("selected");
        }

        const title = document.createElement("h3");
        title.textContent = placeName(chat.pickup) + " to " + placeName(chat.destination);
        const details = document.createElement("p");
        const roleText = chat.role === "driver" ? "You are the driver" : "You are a passenger";
        details.textContent = formatTime(chat.departure_time) + " - " + roleText;
        button.appendChild(title);
        button.appendChild(details);

        button.addEventListener("click", function () {
            openChat(chat);
        });
        conversationList.appendChild(button);
    });
}

//adds one message to the screen
function showMessage(message) {
    if (shownIds.has(message.id)) {
        return;   //we already have this one
    }
    shownIds.add(message.id);

    const bubble = document.createElement("p");
    bubble.classList.add("chat-bubble");
    if (message.is_system) {
        bubble.classList.add("system");        //a notice such as "A passenger has left this ride."
    } else if (message.sender_id !== myUserId) {
        bubble.classList.add("theirs");        //the other person's message
    }
    bubble.textContent = message.body;         //textContent means a message can never run as code
    chatMessages.appendChild(bubble);
    chatMessages.scrollTop = chatMessages.scrollHeight;   //scroll down to the newest message
}

//loads the messages that were sent before the page was opened
async function loadHistory(rideId) {
    try {
        const response = await fetch(API_BASE_URL + "/rides/" + rideId + "/messages", {
            headers: { Authorization: "Bearer " + token }
        });
        const data = await response.json();
        if (rideId !== currentRideId) {
            return;   //the user has already opened a different chat
        }
        if (response.ok) {
            data.messages.forEach(showMessage);
        } else {
            chatInfo.textContent = data.error || "Could not load the messages.";
        }
    } catch (error) {
        chatInfo.textContent = "Could not reach the server. Is it running?";
    }
}

//opens one conversation
function openChat(chat) {
    currentRideId = chat.ride_id;
    shownIds = new Set();
    chatMessages.replaceChildren();
    chatInfo.textContent = "";
    chatTitle.textContent = placeName(chat.pickup) + " to " + placeName(chat.destination);

    //only a passenger can leave. the driver owns the ride, so there is no leave button
    leaveButton.style.display = chat.role === "passenger" ? "inline-block" : "none";
    if (chat.role === "driver") {
        chatInfo.textContent = "You are the driver of this ride.";
    }

    messageText.disabled = false;
    sendButton.disabled = false;
    renderConversations();    //so the open conversation is highlighted

    socket.emit("join", { ride_id: chat.ride_id });   //join this ride's live chat room
    loadHistory(chat.ride_id);
}

//sends what is typed in the message box
function sendMessage() {
    const text = messageText.value.trim();
    if (currentRideId === null || text === "") {
        return;
    }
    chatInfo.textContent = "";
    socket.emit("send_message", { ride_id: currentRideId, body: text });
    messageText.value = "";
}

//what the page looks like once the user has left a ride
function showLeftRide(rideId) {
    //take the ride out of the list of conversations
    chats = chats.filter(function (chat) {
        return chat.ride_id !== rideId;
    });
    currentRideId = null;
    renderConversations();

    chatTitle.textContent = "You have left this ride";
    leaveButton.style.display = "none";
    chatInfo.textContent = "";
    messageText.disabled = true;
    sendButton.disabled = true;

    chatMessages.replaceChildren();
    const notice = document.createElement("p");
    notice.classList.add("chat-bubble", "system");
    notice.textContent = "You have left this ride. Your seat is free for someone else.";
    chatMessages.appendChild(notice);

    const linkLine = document.createElement("p");
    const link = document.createElement("a");
    link.href = "search.html";
    link.textContent = "Find another ride";
    linkLine.appendChild(link);
    chatMessages.appendChild(linkLine);
}

//runs when the passenger presses 'Leave this ride'
async function leaveRide() {
    if (currentRideId === null) {
        return;
    }
    //ask first, because this cannot be undone
    if (!confirm("Leave this ride? Your seat will be given back and you will lose this chat.")) {
        return;
    }
    const rideId = currentRideId;
    try {
        const response = await fetch(API_BASE_URL + "/rides/" + rideId + "/booking", {
            method: "DELETE",
            headers: { Authorization: "Bearer " + token }
        });
        const data = await response.json();
        if (!response.ok) {
            chatInfo.textContent = data.error || "Could not leave this ride.";
            return;
        }
        showLeftRide(rideId);
    } catch (error) {
        chatInfo.textContent = "Could not reach the server. Please try again.";
    }
}

//opens the WebSocket and listens for what the server sends
function connectSocket() {
    //the login token is sent so the server knows who we are
    socket = io(API_BASE_URL, {
        auth: { token: token },
        transports: ["websocket"]   //a real WebSocket only
    });

    //runs when the connection opens, and again if it drops and comes back
    socket.on("connect", function () {
        if (currentRideId !== null) {
            socket.emit("join", { ride_id: currentRideId });
        }
    });
    socket.on("connect_error", function () {
        chatInfo.textContent = "Could not connect to the live chat. Please log in again.";
    });
    //runs every time anyone in this ride's chat sends a message (or a notice)
    socket.on("new_message", function (message) {
        if (message.ride_id === currentRideId) {
            showMessage(message);
        }
    });
    //runs when the server refuses something (empty message, not part of the ride, and so on)
    socket.on("chat_error", function (data) {
        chatInfo.textContent = data.error;
    });
}

//runs when the page loads
async function start() {
    await loadPlaces();
    const loaded = await loadChats();
    if (!loaded) {
        return;
    }
    connectSocket();
    renderConversations();

    //if the address says which ride, e.g. chat.html?ride=3, open that chat straight away
    const wanted = Number(new URLSearchParams(window.location.search).get("ride"));
    const chat = chats.find(function (c) {
        return c.ride_id === wanted;
    });
    if (chat) {
        openChat(chat);
    }
}

sendButton.addEventListener("click", sendMessage);
messageText.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});
leaveButton.addEventListener("click", leaveRide);

if (token) {
    start();
}
