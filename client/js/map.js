//the map, the saved data routes and the layers
let map = null;
let places = null;
let routes = null;
let drawnLayers = [];

//finds the two dropdowns (post.html and search.html both use these ids)
const pickupSelect = document.getElementById("pickup");
const destinationSelect = document.getElementById("destination");
//the line of text under the map that shows distance and time
const routeInfo = document.getElementById("route-info");

//starts the map which is centred on Cardiff
function startMap() {
    map = L.map("map").setView([51.4875, -3.18], 12);
    //the map pictures come from OpenStreetMap
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
}

//reads the two saved files, the 8 set places and the saved routes
async function loadData() {
    const placesResponse = await fetch("data/places.json");
    const routesResponse = await fetch("data/routes.json");
    places = await placesResponse.json();
    routes = await routesResponse.json();
}

//removes the old markers and line so its ready for a new route to be drawn
function clearMap() {
    drawnLayers.forEach(function (layer) {
        map.removeLayer(layer);
    });
    drawnLayers = [];
    routeInfo.textContent = "";
}

//draws the saved route between two place codes
function showRoute(fromCode, toCode) {
    clearMap();

    //ignore anything that is not one of our 8 places
    if (!places[fromCode] || !places[toCode]) {
        return;
    }
    if (fromCode === toCode) {
        routeInfo.textContent = "Pickup and drop off are the same place.";
        return;
    }

    const from = places[fromCode];
    const to = places[toCode];

    //a marker at each end, with the place name in a popup
    drawnLayers.push(L.marker([from.lat, from.lng]).addTo(map).bindPopup(from.name));
    drawnLayers.push(L.marker([to.lat, to.lng]).addTo(map).bindPopup(to.name));

    //routes are saved under the two codes in alphabetical order
    const key = [fromCode, toCode].sort().join("|");
    const route = routes[key];

    let points;
    if (route) {
        points = route.points;
        const km = (route.distance_m / 1000).toFixed(1);
        const minutes = Math.round(route.duration_s / 60);
        routeInfo.textContent = "About " + km + " km, " + minutes + " minutes by car";
    } else {
        //no saved route, so fall back to a straight line between the two places
        points = [[from.lat, from.lng], [to.lat, to.lng]];
        routeInfo.textContent = "Straight line only, no saved road route.";
    }

    const line = L.polyline(points, { weight: 5 }).addTo(map);
    drawnLayers.push(line);
    //zoom so the whole route fits on screen
    map.fitBounds(line.getBounds(), { padding: [30, 30] });
}

//draws the route when both dropdowns have a choice
function updateMap() {
    if (pickupSelect.value && destinationSelect.value) {
        showRoute(pickupSelect.value, destinationSelect.value);
    } else {
        clearMap();
    }
}

//runs when the page loads
async function setUp() {
    startMap();
    try {
        await loadData();
    } catch (error) {
        routeInfo.textContent = "Could not load the map data.";
        return;
    }
    pickupSelect.addEventListener("change", updateMap);
    destinationSelect.addEventListener("change", updateMap);
}

setUp();