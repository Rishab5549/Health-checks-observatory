# Health Checks Observatory
### A Containerized Linux Monitoring Platform

**Health Checks Observatory** is a lightweight monitoring platform built to collect, process, and visualize system health metrics through a centralized dashboard. I wanted to build a system that continuously observes resource utilization, identifies potential issues, and presents useful information in one place.

The platform uses Bash-based collectors to gather CPU, memory, disk, network, and process metrics. Python processes and structures the collected data into JSON reports, evaluates health conditions, and communicates with a FastAPI backend. The backend stores historical reports in SQLite, while a browser-based dashboard presents system health, resource trends, and alerts.

Rather than building a standalone script, I focused on developing a deployable system. This involved handling scheduled execution, overlapping monitoring runs, partial collector failures, communication between independent services, persistent storage, and containerized deployment. The application is Dockerized using Docker Compose, its images are published on Docker Hub, and the platform has been deployed on an AWS EC2 Linux instance.

---

## Dashboard Preview

<!-- Add your dashboard screenshots here -->

![Dashboard Preview](screenshots/dashboard.png)

*More screenshots and a demonstration video will be added here.*

---

## Features

| Feature | Description |
|---|---|
| System Monitoring | CPU, memory, disk, network and process metrics |
| Structured Reporting | Timestamped JSON reports generated using Python |
| Health Evaluation | Threshold-based warnings and critical alerts |
| Historical Data | SQLite storage for previous monitoring reports |
| Automated Collection | Cron-based execution at one-minute intervals |
| Execution Safety | `flock` prevents overlapping monitoring runs |
| Fault Tolerance | Handles missing metrics and partial collector failures |
| REST API | FastAPI endpoints for reports and historical data |
| Web Dashboard | Visualizes resource usage, trends and system health |
| Containerization | Three independent Docker services managed using Compose |
| Cloud Deployment | Deployed on an AWS EC2 Linux instance |

---

## Architecture

```mermaid
flowchart TD
    A["Bash Collectors"] --> B["Python Formatter"]
    B --> C["Monitoring Agent"]
    C -->|"HTTP POST"| D["FastAPI Backend"]
    D --> E[("SQLite Database")]
    E --> F["Web Dashboard"]

    style A fill:#2563eb,color:#fff
    style B fill:#2563eb,color:#fff
    style C fill:#2563eb,color:#fff
    style D fill:#16a34a,color:#fff
    style E fill:#16a34a,color:#fff
    style F fill:#7c3aed,color:#fff
```

### Containerized Services

| Service | Responsibility |
|---|---|
| Monitoring Agent | Collects metrics, generates reports and sends them to the backend |
| Backend | Exposes REST APIs and manages SQLite storage |
| Frontend | Displays monitoring information through a web dashboard |

---

## Technology Stack

| Area | Technologies |
|---|---|
| System Monitoring | Linux, Bash, Shell Scripting |
| Data Processing | Python, JSON |
| Backend | FastAPI, REST APIs |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Containerization | Docker, Docker Compose, Docker Hub |
| Automation | Cron, flock |
| Cloud | AWS EC2 |
| Version Control | Git, GitHub |

---

## Engineering Challenges & Solutions

Some of the most valuable parts of this project involved solving problems beyond simply writing the monitoring scripts.

- **Reliable scheduled execution:** Configured Cron inside the monitoring container and used `flock` to prevent overlapping executions.
- **Container environment differences:** Resolved restricted Cron environment variables, including PATH and backend connectivity, to ensure scheduled jobs behaved correctly.
- **Partial failures:** Designed the collection workflow to continue when individual collectors fail or metrics are unavailable, rather than terminating the entire monitoring process.
- **Service communication:** Configured Docker Compose networking and service discovery so the monitoring agent could communicate with the backend.
- **Data persistence:** Used Docker named volumes to preserve SQLite data and monitoring reports beyond individual container lifecycles.

These challenges helped me understand how individual components behave when combined into a continuously running application.

---

## Deployment

The application is deployed using Docker Compose and published Docker Hub images.

**Docker Hub Images:**
- [Monitoring Agent](https://hub.docker.com/r/rishab4u/health-checks-agent)
- [Backend](https://hub.docker.com/r/rishab4u/health-checks-backend)
- [Frontend](https://hub.docker.com/r/rishab4u/health-checks-frontend)

---

## Future Improvements

- Host-level monitoring support through appropriate Linux namespaces and read-only host filesystem access.
- Automated SQLite backups to Amazon S3 using IAM roles and scheduled uploads.
- Database restoration and recovery workflows.
- Improved monitoring and deployment reliability.

---

## Getting Started

### Prerequisites

- A Linux environment (or WSL2 with Docker support).
- Docker Engine or Docker Desktop.
- Docker Compose.
- Internet connectivity to pull the published images.

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/YOUR_USERNAME/health-checks-observatory.git

cd health-checks-observatory
```

**2. Review the Docker Compose configuration**

Check the published image names, ports, environment variables, and persistent volumes.

**3. Pull the Docker images**

```bash
docker compose pull
```

**4. Start the application**

```bash
docker compose up -d
```

**5. Verify the running services**

```bash
docker compose ps
```

**6. Access the application**

- Dashboard: `http://localhost:5500`
- Backend API: `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`

For remote EC2 deployment, use the server's public IP address and configure the required network access in its Security Group.

**7. Stop the application**

```bash
docker compose down
```

Named Docker volumes are retained when using this command. Avoid `docker compose down -v` unless you intentionally want to delete the stored data.

---

## Project Status

The monitoring platform initially worked as intended, with metrics collected continuously through Bash scripts and Cron, processed by the backend, and displayed on the dashboard in real time. After containerization, Docker's isolation introduced a limitation in accessing certain host-level metrics, affecting the monitoring scope. I’m currently working on a host-aware monitoring approach and plan to raise a PR with the required changes to address this limitation.
