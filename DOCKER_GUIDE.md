# 🐳 Docker Setup Guide - Student Doubt Clarification System

Complete guide to run the application using Docker.

---

## 📋 Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop) installed
- Docker compose installed (comes with Docker Desktop)
- 4GB RAM available for containers

---

## 🚀 Quick Start with Docker

### Option 1: Docker Compose (RECOMMENDED - Easiest)

#### Step 1: Build Images
```bash
docker-compose build
```

#### Step 2: Start Services
```bash
docker-compose up -d
```

#### Step 3: Access Application
- **Frontend:** http://localhost:8501
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

#### Step 4: View Logs
```bash
# All services
docker-compose logs -f

# Just backend
docker-compose logs -f backend

# Just frontend
docker-compose logs -f frontend
```

#### Step 5: Stop Services
```bash
docker-compose down
```

---

### Option 2: Single Docker Image (Combined)

#### Step 1: Build Image
```bash
docker build -t synycs:latest .
```

#### Step 2: Run Container
```bash
docker run -d \
  --name synycs-app \
  -p 8000:8000 \
  -p 8501:8501 \
  -v $(pwd)/backend/doubt_system.db:/app/backend/doubt_system.db \
  synycs:latest
```

**On Windows PowerShell:**
```bash
docker run -d `
  --name synycs-app `
  -p 8000:8000 `
  -p 8501:8501 `
  -v ${PWD}/backend/doubt_system.db:/app/backend/doubt_system.db `
  synycs:latest
```

#### Step 3: Access Application
- **Frontend:** http://localhost:8501
- **Backend:** http://localhost:8000

#### Step 4: View Logs
```bash
docker logs -f synycs-app
```

#### Step 5: Stop Container
```bash
docker stop synycs-app
docker rm synycs-app
```

---

## 📦 Available Docker Files

### Dockerfile
**Single multi-stage Dockerfile** that runs both backend and frontend in one container.

- **Pros:** Simplest setup
- **Cons:** Less flexible for production

### docker-compose.yml
**Best practice setup** with separate containers for backend and frontend.

- **Pros:** Production-ready, separate services, easy scaling
- **Cons:** Slightly more complex

### Dockerfile.backend
**Backend only** - Use this with docker-compose.

### Dockerfile.frontend
**Frontend only** - Use this with docker-compose.

### .dockerignore
**Excludes unnecessary files** from Docker image.

---

## 🛠️ Common Docker Commands

### Check if containers are running
```bash
docker ps
```

### View container logs
```bash
docker logs <container-id-or-name>
```

### Stop all containers
```bash
docker-compose down
```

### Remove containers and images
```bash
docker-compose down -v        # With volumes
docker system prune           # Clean up unused images
```

### Rebuild images
```bash
docker-compose build --no-cache
```

### Access container shell
```bash
docker exec -it <container-name> /bin/bash
```

### View container stats
```bash
docker stats
```

---

## 📊 Docker Compose File Structure

```yaml
services:
  backend:
    - Runs on port 8000
    - Mounts volume for database persistence
    - Health check enabled
    - Waits for startup

  frontend:
    - Runs on port 8501
    - Depends on backend service
    - Auto-starts after backend
    - Same network as backend
```

---

## 🔧 Configuration

### Change Ports

**docker-compose.yml:**
```yaml
backend:
  ports:
    - "9000:8000"    # Change from 8000 to 9000

frontend:
  ports:
    - "9501:8501"    # Change from 8501 to 9501
```

Then access at:
- Frontend: http://localhost:9501
- Backend: http://localhost:9000

### Enable Volume Mounting

For live code changes (development):

**docker-compose.yml:**
```yaml
backend:
  volumes:
    - ./backend:/app/backend  # Mount entire backend folder
    - ./doubt_system.db:/app/backend/doubt_system.db

frontend:
  volumes:
    - ./app.py:/app/app.py    # Mount frontend
```

### Add Environment Variables

Create `.env` file:
```
API_BASE_URL=http://host.docker.internal:8000
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///./doubt_system.db
```

Update docker-compose.yml:
```yaml
services:
  backend:
    env_file:
      - .env
```

---

## 🔍 Troubleshooting

### Container won't start
```bash
# View detailed logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild images
docker-compose build --no-cache

# Start with verbose output
docker-compose up --verbose
```

### Port already in use
```bash
# Find process using port 8000
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Mac/Linux

# Or change port in docker-compose.yml
```

### Database persistence issues
Ensure database file has proper permissions:
```bash
docker-compose down -v  # Reset everything
docker-compose up -d    # Start fresh
```

### Can't connect to backend from frontend
- Check if backend container is running: `docker ps`
- Check logs: `docker logs <backend-container>`
- Verify health: `curl http://localhost:8000/health`

### Memory issues
```bash
# Limit memory usage
docker-compose up --memory=2g
```

---

## 🚀 Production Deployment

### Using Docker Hub

#### Step 1: Tag Image
```bash
docker tag synycs:latest yourusername/synycs:latest
```

#### Step 2: Push to Docker Hub
```bash
docker push yourusername/synycs:latest
```

#### Step 3: Pull and Run on Server
```bash
docker pull yourusername/synycs:latest
docker run -d -p 8000:8000 -p 8501:8501 yourusername/synycs:latest
```

### Using Docker on Cloud

**AWS:**
```bash
# Using ECS, ECR, or EC2 with Docker
aws ecr get-login-password | docker login --username AWS
docker tag synycs:latest <aws-account>.dkr.ecr.<region>.amazonaws.com/synycs:latest
docker push <aws-account>.dkr.ecr.<region>.amazonaws.com/synycs:latest
```

**Heroku:**
```bash
heroku container:login
heroku container:push web
heroku container:release web
```

**DigitalOcean:**
```bash
# Use their Docker registry or deploy directly
docker-machine create --driver digitalocean --digitalocean-access-token <token> synycs
docker-machine env synycs
eval $(docker-machine env synycs)
docker-compose up -d
```

---

## 📈 Monitoring

### Health Check Endpoint
```bash
curl http://localhost:8000/health
```

Should return:
```json
{
  "status": "healthy",
  "service": "Student Doubt Clarification System",
  "timestamp": "2024-01-15T12:00:00"
}
```

### Container Metrics
```bash
docker stats
```

### Check Service Dependencies
```bash
docker-compose ps
```

---

## 📝 Docker Compose Commands Cheat Sheet

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose stop

# Start services
docker-compose start

# Restart services
docker-compose restart

# Down (stop and remove)
docker-compose down

# Down with volumes
docker-compose down -v

# Enter container
docker-compose exec backend bash
docker-compose exec frontend bash

# View services status
docker-compose ps

# Build single service
docker-compose build backend

# Rebuild without cache
docker-compose build --no-cache
```

---

## 🔐 Security Best Practices

1. **Use secrets for sensitive data:**
```yaml
secrets:
  db_password:
    file: ./secrets/db_password.txt

services:
  backend:
    secrets:
      - db_password
```

2. **Don't run as root:**
```dockerfile
RUN useradd -m synycs
USER synycs
```

3. **Use specific image tags:**
```dockerfile
FROM python:3.11-slim  # Good
FROM python:latest     # Avoid
```

4. **Scan images for vulnerabilities:**
```bash
docker scan synycs:latest
```

---

## 📚 Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Docker Hub](https://hub.docker.com/)
- [Best Practices](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)

---

## ✅ Verification

After starting with Docker, verify everything:

```bash
# Check containers running
docker-compose ps

# Check backend health
curl http://localhost:8000/health

# Check API documentation
curl http://localhost:8000/docs

# Visit frontend
# Browser: http://localhost:8501

# View all logs
docker-compose logs
```

---

## 🎉 You're Ready!

Your application is now containerized and ready for:
- ✅ Local development
- ✅ Testing
- ✅ Staging
- ✅ Production deployment

Happy containerizing! 🐳
