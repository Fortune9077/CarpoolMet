# Agile-dev-ops
# CarpoolMet

A carpooling website for Cardiff students. Users can log in, search for rides,
post rides, and chat with other users.

## Project structure
- client/ - the website (what users see)
- server/ - the API and business logic (runs in Docker)
- docs/   - diagrams and documents

## Prerequisites
- Git
- Docker Desktop

## How to run the server
1. Clone the repo:
   git clone [your repo link]
   cd [repo name]/server

2. Build the Docker image:
   docker build -t carpoolmet-server .

3. Run the container:
   docker run --name carpoolmet-server-container -p 8080:8080 carpoolmet-server

4. Open http://localhost:8080/health in your browser. You should see {"status":"OK"}.

## How to stop the server
docker stop carpoolmet-server-container
docker rm carpoolmet-server-container

## Team
Louise, Chloe, Fortune

## Credits and acknowledgements

### Images and logos
Login page hero image Cardiff Met campus building. Source: https://www.flickr.com/photos/cardiffmet/albums
Cardiff Met Logo Source: https://www.vectorlogo.es/logos/logo-vector-cardiff-metropolitan-university/

### Fonts
Lora from Google Fonts, used under the SIL Open Font License.