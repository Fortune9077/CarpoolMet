//find the two views in the HTML
const searchView = document.getElementById("search-view");
const resultsView = document.getElementById("results-view");

//find the form and the buttons we listen to
const searchForm = document.getElementById("search-form");
const backButton = document.getElementById("back-button");
const filterButton = document.getElementById("filter-button");
const filterOptions = document.getElementById("filter-options");

//find the filter inputs shown on the results screen
const filterDate = document.getElementById("filter-date");
const filterWheelchair = document.getElementById("filter-wheelchair");

//find the places where the status message and ride cards will go
const statusMessage = document.getElementById("status-message");
const rideList = document.getElementById("ride-list");

//find the search form inputs so we can read what the person chose
const pickupBox = document.getElementById("pickup");
const destinationBox = document.getElementById("destination");
const dateBox = document.getElementById("date");
const timeBox = document.getElementById("time");
const wheelchairBox = document.getElementById("wheelchair");

//turns a place code into a readable name from the dropdown
function placeName(code) {
    //look through the dropdown options for the one with this code
    const option = Array.from(destinationBox.options).find(function (o) {
        return o.value === code;
    });
    //use its visible text, or the raw code if no match is found
    return option ? option.textContent : code;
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

//builds the address we ask the server, using what the person chose in the form
function buildSearchUrl() {
    const params = new URLSearchParams();

    //destination is always needed
    params.set("destination", destinationBox.value);
    //pickup is optional, so only add it if one was chosen
    if (pickupBox.value) {
        params.set("pickup", pickupBox.value);
    }
    //use the filter date if there is one, otherwise the date from the form
    const day = filterDate.value || dateBox.value;
    if (day) {
        params.set("date", day);
    }
    //the server wants the time joined to the date
    if (timeBox.value && day) {
        params.set("time", day + "T" + timeBox.value);
    }
    //only ask for accessible rides if a wheelchair box is ticked
    if (wheelchairBox.checked || filterWheelchair.checked) {
        params.set("accessible", "true");
    }

    return API_BASE_URL + "/rides?" + params.toString();
}

//adds one line like "Price: £2.50" to a ride card
function addLine(card, label, value) {
    const paragraph = document.createElement("p");
    const bold = document.createElement("strong");
    bold.textContent = label + ": ";
    paragraph.appendChild(bold);
    //plain text only, so odd data from the server can never run as code
    paragraph.appendChild(document.createTextNode(String(value)));
    card.appendChild(paragraph);
}

//builds one ride card from one ride sent by the server
function createCard(ride) {
    const card = document.createElement("div");
    card.className = "ride-option";

    const title = document.createElement("h3");
    title.textContent = placeName(ride.pickup) + " to " + placeName(ride.destination);
    card.appendChild(title);

    addLine(card, "Departure time", formatTime(ride.departure_time));
    addLine(card, "Price", "£" + ride.price.toFixed(2));
    addLine(card, "Seats left", ride.seats_available);
    addLine(card, "Wheelchair accessible", ride.accessible ? "Yes" : "No");

    //the button that books a seat on this ride
    const bookButton = document.createElement("button");
    bookButton.type = "button";
    bookButton.textContent = "Book this ride";
    bookButton.addEventListener("click", function () {
        bookRide(ride.id, bookButton);
    });
    card.appendChild(bookButton);

    return card;
}

//books a seat on a ride, then opens its chat
async function bookRide(rideId, button) {
    const token = localStorage.getItem("token");
    //you have to be logged in to book
    if (!token) {
        window.location.href = "login.html";
        return;
    }
    //stop the button being pressed twice
    button.disabled = true;

    try {
        const response = await fetch(API_BASE_URL + "/rides/" + rideId + "/book", {
            method: "POST",
            headers: { Authorization: "Bearer " + token }
        });
        const data = await response.json();

        //the login has run out, so log in again
        if (response.status === 401) {
            localStorage.removeItem("token");
            window.location.href = "login.html";
            return;
        }
        //it worked, so go to the chat with the driver
        if (response.ok) {
            alert("Booking request sent successfully!")
            window.location.href = "chat.html?ride=" + rideId;
            return;
        }
        //the server said no (no seats left, already booked and so on)
        statusMessage.textContent = data.error || "Could not book this ride.";
    } catch (error) {
        statusMessage.textContent = "Could not reach the server. Please try again";
    }
    button.disabled = false;
}

//asks the server for rides and shows what comes back
async function runSearch() {
    //clear any old ride cards
    rideList.replaceChildren();
    //show a loading message while we wait
    statusMessage.textContent = "Loading rides...";

    //try to ask the server for rides
    try {
        const response = await fetch(buildSearchUrl());
        //turn the servers reply into data that can be used
        const data = await response.json();
        //if the server sent an error show its message and stop
        if (!response.ok) {
            statusMessage.textContent = data.error || "Something went wrong";
            return;
        }

        //no matching rides
        if (data.rides.length === 0) {
            statusMessage.textContent = "No rides found. Try a different time";
            return;
        }

        //show how many rides were found
        const count = data.rides.length;
        statusMessage.textContent = "Found " + count + (count === 1 ? " ride" : " rides");

        //make a card for each ride and add it to the page
        data.rides.forEach(function (ride) {
            rideList.appendChild(createCard(ride));
        });

    } catch (error) {
        //the server could not be reached at all
        statusMessage.textContent = "Could not reach the server. Please try again";
    }
}




//listen for someone submitting the search form (clicking 'find my ride')
searchForm.addEventListener("submit", function (event) {
    //stops the page refreshing
    event.preventDefault();
    //hide the search form
    searchView.style.display = "none";
    //show the available rides section
    resultsView.style.display = "block";
    //ask the server for rides
    runSearch();
});

//listen for someone clicking the back button
backButton.addEventListener("click", function () {
    //hide the available rides section
    resultsView.style.display = "none";
    //show the search form
    searchView.style.display = "block";
});

//listen for someone clicking the filter button
filterButton.addEventListener("click", function () {
    //check whether the filter options are currently hidden
    if (filterOptions.style.display === "none") {
        //show the filter options
        filterOptions.style.display = "block";
    } else {
        //hide the filter options
        filterOptions.style.display = "none";
    }
});

//run the search again when the filter date changes
filterDate.addEventListener("change", runSearch);
//run the search again when the filter wheelchair box is ticked or unticked
filterWheelchair.addEventListener("change", runSearch);