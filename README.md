# Codomax Cloud Web Deployment & DevOps Automation

## Project Overview

A Flask-based Cloud Task Manager developed as part of the **Codomax Digital Solutions Cloud Computing & DevOps Internship**.

The project demonstrates Docker containerization, cloud infrastructure concepts, CI/CD automation, automated testing, deployment automation, and application health monitoring.

## Technologies Used

- Python and Flask
- Docker and Docker Compose
- Git and GitHub
- GitHub Actions
- Pytest
- SQLite Database
- RustFS Object Storage
- Docker Volumes and Networking
- Render Cloud Hosting

## Project Features

### Cloud Infrastructure & Containerization
- Flask-based Cloud Task Manager
- Docker containerization
- Docker image creation
- Docker Compose configuration
- Persistent database storage
- RustFS S3-compatible object storage
- Docker networking
- Environment variable configuration
- CPU and memory resource limits

### DevOps & CI/CD
- Git and GitHub version control
- GitHub Actions automation
- Automated Python testing using Pytest
- Automated Docker image builds
- Continuous Integration (CI)
- Render automatic deployment from GitHub
- Application health monitoring

## CI/CD Pipeline

The project follows this automated workflow:

**GitHub → Build → Test → Docker → Deploy → Monitor**

1. Code is pushed to the GitHub repository.
2. GitHub Actions checks out the source code.
3. Python dependencies are installed.
4. Automated tests are executed using Pytest.
5. A Docker image is built.
6. Render automatically deploys new GitHub commits.
7. GitHub Actions periodically checks application health.

## Automated Testing

The project includes automated tests for:

- Application health endpoint
- Homepage loading
- Task creation functionality

Run tests locally:

```bash
python -m pytest -v
```

## Monitoring

- Automated health checks using GitHub Actions
- Application health endpoint: `/health`
- Scheduled monitoring every 15 minutes
- GitHub Actions execution logs
- Render deployment logs

## Resource Configuration

- CPU limit: 1 CPU
- Memory limit: 512 MB
- Application port: 5000
- RustFS console port: 9001

## Live Application

https://codomax-cloud-web-deployment.onrender.com

Health Check:

https://codomax-cloud-web-deployment.onrender.com/health

## GitHub Repository

https://github.com/riddhisinghdeo8-byte/Codomax-Cloud-Web-Deployment

## Run Locally

Start the application using Docker Compose:

```bash
docker compose up -d --build
```

Application:

http://localhost:5000

RustFS Console:

http://localhost:9001

## Project Screenshots

The `screenshots` folder contains project evidence, including Docker container execution, Docker Compose, application deployment, and CI/CD automation.

## Learning Outcomes

Through this project, I gained practical experience in:

- Cloud infrastructure fundamentals
- Docker and containerization
- Git and GitHub workflows
- Continuous Integration and Continuous Deployment
- Automated testing
- Docker build automation
- Deployment automation
- Application monitoring and observability

## Project Note

This project combines locally simulated cloud infrastructure services with a publicly hosted Flask application on Render. RustFS and the local SQLite/Docker infrastructure are part of the local simulation.
