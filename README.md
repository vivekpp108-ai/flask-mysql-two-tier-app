# Flask + MySQL Two-Tier Notes Application

A small two-tier app for practicing Docker, Docker Compose, and Jenkins.

## Architecture
- Tier 1: Python Flask application.
- Tier 2: MySQL database.
- Compose creates the containers and private network.
- A named volume persists MySQL data.

## Run with Docker Compose
1. Install Docker Engine and the Docker Compose plugin.
2. Copy `.env.example` to `.env` and edit the values:
   ```bash
   cp .env.example .env
   ```
3. Start the app:
   ```bash
   docker compose up -d --build
   ```
4. Open `http://localhost:5000`.
5. Check the database-backed health endpoint:
   ```bash
   curl http://localhost:5000/health
   ```

Useful commands:
```bash
docker compose ps
docker compose logs -f app
docker compose logs -f db
docker compose down
```

Remove the database volume too (this deletes stored notes):
```bash
docker compose down -v
```

## Jenkins setup
The Jenkins agent needs Git, Docker, the Docker Compose plugin, curl, and permission to run Docker commands.

Create a Jenkins credential:
- Kind: Username with password
- ID: `dockerhub-creds`
- Username: Docker Hub username
- Password: Docker Hub access token

Change `IMAGE_NAME` in `Jenkinsfile` to your Docker Hub image, for example:
`jibin321/flask-mysql-notes`

Create a Pipeline job using **Pipeline script from SCM** and point it to this repository. This example deploys to the Docker Engine on the Jenkins agent itself and checks `localhost:5000` on that same machine.

## Pipeline stages
1. Checkout source code.
2. Build an image with the Jenkins build number and `latest` tags.
3. Log in to Docker Hub using Jenkins credentials.
4. Push both tags.
5. Deploy using Docker Compose.
6. Verify `/health`.

## Teaching notes
- Do not use sample passwords in production; set strong values in `.env`.
- The app connects to the database using hostname `db` (the Compose service name), not `localhost`.
- Compose waits for the MySQL health check before starting the app.
- The named volume preserves database data when containers are recreated.
- For deployment to a separate production server, replace the local deployment stage with an SSH-based deployment stage.
