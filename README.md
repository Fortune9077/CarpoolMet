# CarpoolMet

A carpooling website for Cardiff students. Users can log in, search for rides,
post rides, and chat with other users.

## Project structure
- client/ - the website (HTML, CSS, JavaScript). Runs in the browser, not in Docker.
- server/ - the Flask API and business logic (runs in Docker). Data is stored in SQLite.
- docs/   - diagrams, documents, runbook and evidence screenshots

## Prerequisites
- Git
- Docker Desktop (must be open and running)
- A web browser

## How to run the server (Docker)
1. Clone the repo:
   git clone [your repo link]
   cd [repo name]/server

2. Build the Docker image:
   docker build -t carpoolmet-server .

3. Run the container (SECRET_KEY signs the login tokens; use your own value and never commit it):
   docker run -d --name carpoolmet-server-container -p 8080:8080 -e SECRET_KEY=change-me-dev-only carpoolmet-server

4. Add the sample rides and the test accounts:
   docker exec carpoolmet-server-container python seed.py
   docker exec carpoolmet-server-container python seed_users.py

5. Open http://localhost:8080/health in your browser. You should see {"status":"OK"}.

## How to stop the server
docker stop carpoolmet-server-container
docker rm carpoolmet-server-container

## How to run the client
Open the client folder in VS Code and use the Live Server extension on login.html,
or run:
   cd client
   python -m http.server 3000
then open http://localhost:3000/login.html. The server must be running on port 8080.
The test accounts are listed in server/seed_users.py (fake accounts, for testing only).

## How to run the tests
Without Docker (from the repo folder):
   cd server
   python -m pip install -r requirements.txt
   python -m pytest

Inside Docker:
   cd server
   docker build -t carpoolmet-server .
   docker run --rm carpoolmet-server python -m pytest

## Map routes
The map reads saved routes from client/data/routes.json.
To rebuild them (only needed if you change the places in client/data/places.json), run this from the repo folder:
   python tools/get_routes.py
It asks the free OSRM demo server for each route, with a 2 second pause between requests.
Map data from OpenStreetMap contributors.

## Branching policy
- main holds stable, working code only. Nobody commits directly to it.
- One branch per task, named feature/<name> (for example feature/login),
  fix/<name> or docs/<name>.
- Before opening a pull request, pull the latest main and update your branch from it.
- Every change goes through a pull request. The description says what changed, why,
  and how to test it.
- At least one teammate who did not write the code reviews and approves it, and runs it.
- Tests must pass before merging. After merging, delete the branch and everyone pulls main.
- If two branches conflict, we resolve it together.

## More detail
Deployment, monitoring and troubleshooting: see docs/runbook.md

## Team
Louise, Chloe, Fortune

## Credits and acknowledgements

### Images and logos
Login page hero image Cardiff Met campus building. Source: https://www.flickr.com/photos/cardiffmet/albums
Cardiff Met Logo Source: https://www.vectorlogo.es/logos/logo-vector-cardiff-metropolitan-university/

### Fonts
Lora from Google Fonts, used under the SIL Open Font License.

### Maps
Map tiles and data (c) OpenStreetMap contributors. Map display uses Leaflet.
