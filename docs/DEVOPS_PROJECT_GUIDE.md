# Arumugam Calculator — Complete DevOps Project Guide

**Level:** Beginner to practical DevOps  
**Repository:** https://github.com/arum5123/arumugam_ms  
**Docker Hub image:** `arum5123/arumugam-calculator`  
**Application:** Python + Flask, served by Gunicorn  
**Runtime:** Docker Compose + Nginx on Ubuntu Server  
**Automation:** GitHub Actions + Systemd boot deployment

> This guide explains the project built during the learning sessions, why each technology is used, how the components connect, how to verify them, and what remains to be improved. File names and configuration examples should be checked against the current repository before copying them: the project evolved during development.

---

## 1. Project goal

The calculator is a small application used to learn a real software delivery workflow. A user opens a browser, enters two numbers, chooses an operation, and receives a result.

The learning goal is larger than the calculator itself. We want to understand how code is:

1. written and tested;
2. tracked with Git;
3. stored in GitHub;
4. tested and packaged by GitHub Actions;
5. published as a Docker image to Docker Hub;
6. run on an Ubuntu Server;
7. exposed through Nginx; and
8. started again automatically when the server boots.

This is a practical introduction to DevOps: development, delivery, deployment, operations, and continuous improvement.

## 2. Architecture overview

### 2.1 Build and delivery flow

```text
Developer
   |
   v
Local project + Git
   |
   v
GitHub repository (main)
   |
   v
GitHub Actions runner
   |-- checkout source
   |-- configure Python
   |-- run unit tests
   |-- build Docker image
   |-- authenticate to Docker Hub
   |-- push image tags (push event only)
   |
   v
Docker Hub
   |
   v
Ubuntu Server pulls image and runs Compose services
```

### 2.2 Browser request flow

```text
Windows browser: http://localhost:8080
             |
             v
VirtualBox NAT port forwarding
Host TCP 8080 -> Ubuntu guest TCP 80
             |
             v
Nginx container (port 80)
             |
             | Docker Compose network: http://web:5000
             v
Flask application served by Gunicorn
             |
             v
Calculator logic -> HTML response -> browser
```

In the current setup, Nginx publishes host port 80. VirtualBox forwards Windows host port 8080 to Ubuntu guest port 80. Flask port 5000 is exposed to the Compose network, not directly published to the host.

### 2.3 What each component does

| Technology | Why it is used |
|---|---|
| Python | Implements the calculator logic |
| Flask | Handles HTTP requests and returns web pages |
| Gunicorn | Serves the Flask WSGI application |
| Git | Tracks changes and versions of source code |
| GitHub | Hosts the remote repository and collaboration history |
| GitHub Actions | Runs automated tests and image builds |
| Docker | Packages the application and its dependencies |
| Docker Hub | Stores and distributes Docker images |
| Docker Compose | Defines and runs the web and Nginx containers together |
| Nginx | Acts as the browser-facing reverse proxy |
| Docker health checks | Report whether a service responds to a health probe |
| Systemd | Starts the Compose deployment during Ubuntu boot |
| VirtualBox NAT forwarding | Makes the guest service reachable from the host browser |

Each tool solves a different problem. Docker does not replace Git; Docker Hub does not run the application; GitHub Actions does not automatically deploy to the server unless a deployment step is configured.

---

## 3. Ubuntu Server and Linux basics

Ubuntu Server is the Linux operating system hosting the application.

Useful commands:

```bash
whoami                    # current Linux user
pwd                       # current directory
ls -la                    # list files, including hidden files
cat /etc/os-release       # operating-system information
ip addr                   # network interfaces and addresses
df -h                     # disk space
free -h                   # memory
```

Go to the project directory:

```bash
cd ~/projects/arumugam_ms
```

Linux paths are case-sensitive. The command should be run from the directory containing the Compose file when using Docker Compose without an explicit `-f` path.

### 3.1 SSH

SSH (Secure Shell) provides encrypted remote terminal access.

Check the SSH service:

```bash
sudo systemctl status ssh
sudo systemctl enable ssh
sudo systemctl start ssh
```

From Windows Git Bash, connect using the reachable Ubuntu address:

```bash
ssh arum5123@SERVER_IP
```

With VirtualBox NAT, configure a port-forwarding rule for SSH (for example, host port 2222 to guest port 22), then connect using:

```bash
ssh -p 2222 arum5123@127.0.0.1
```

If the VM uses a bridged adapter, it may have an address on the same LAN as Windows and a NAT forwarding rule may not be needed. Do not expose SSH publicly without strong authentication, firewall restrictions, and security updates.

---

## 4. Git and GitHub

Git is a distributed version-control system. It records changes so we can inspect history, collaborate, create branches, and recover earlier versions.

Common commands:

```bash
git status
git add .
git commit -m "Describe the change"
git push origin main
git pull origin main
git log --oneline
git remote -v
```

What they mean:

- `git status`: shows changed, staged, and untracked files.
- `git add`: stages selected changes for the next commit.
- `git commit`: records a local snapshot.
- `git push`: sends local commits to GitHub.
- `git pull`: fetches and integrates remote changes.
- `git log`: shows commit history.
- `git remote -v`: shows remote repository URLs.

A commit is not the same as a push: a commit is saved locally; a push transfers it to the remote repository.

### 4.1 Branches and Pull Requests

A branch isolates work from the main line:

```bash
git switch -c feature/calculator-validation
```

After making and testing changes:

```bash
git add .
git commit -m "Validate calculator inputs"
git push -u origin feature/calculator-validation
```

Open a Pull Request on GitHub, review the changes and checks, then merge it into `main`. This is safer than developing every change directly on `main`.

### 4.2 GitHub authentication

GitHub does not accept a normal account password for HTTPS Git operations. Use GitHub CLI authentication (`gh auth login`), SSH keys, or a Personal Access Token where appropriate. Never place tokens or passwords in source code, command history, screenshots, or this document.

---

## 5. Python application and testing

The calculator logic should be kept separate from the web interface where practical. This makes the calculation functions easier to test independently.

The project has used files such as:

```text
app/
  calculator.py
  web.py
tests/
  test_calculator.py
requirements.txt
```

Use the actual module and file names in the repository as the source of truth.

Run unit tests from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

Unit tests check small pieces of behaviour. The initial test suite covered addition, subtraction, multiplication, division, and division by zero.

Why test? A change to one function can accidentally break another feature. Automated tests provide fast feedback before an image is published.

Five passing unit tests do not prove that the whole web application is bug-free. Useful future tests include:

- Flask route tests;
- missing or invalid input tests;
- division-by-zero behaviour through the web form;
- integration tests that exercise the running application;
- browser-level tests for the user interface.

---

## 6. Docker fundamentals

Docker packages an application and its dependencies into an image. A container is a running (or stopped) instance created from an image.

- **Source code:** the files developers edit.
- **Image:** packaged filesystem and runtime instructions.
- **Container:** an instance created from an image.

Why Docker? It makes the runtime environment more repeatable across a developer machine, CI runner, and server.

Useful commands:

```bash
docker --version
docker compose version
sudo systemctl status docker
sudo docker run hello-world
sudo docker images
sudo docker ps
sudo docker ps -a
```

### 6.1 Dockerfile concepts

The project Dockerfile uses a Python base image and starts the Flask application through Gunicorn. A typical pattern is:

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "web:app"]
```

Check the actual Dockerfile before using this example. In particular, `web:app` means the Python module is `web` and the Flask object inside it is named `app`. If the project uses a different module path, the Gunicorn command must match it.

- `FROM`: chooses the base image.
- `WORKDIR`: sets the working directory inside the image.
- `COPY`: copies files into the image.
- `RUN`: executes build-time commands, such as installing dependencies.
- `EXPOSE`: documents the container port; it does not publish the port to the host.
- `CMD`: defines the default process when a container starts.

Build and run a local image (adjust the tag and Dockerfile to the project):

```bash
sudo docker build -t arumugam-calculator:local .
sudo docker run --rm arumugam-calculator:local
```

A container should normally run one main application process. The application process should write useful logs to standard output/error so Docker can collect them.

---

## 7. Docker Hub and image tags

Docker Hub is a registry for storing and distributing container images.

Project image:

```text
arum5123/arumugam-calculator
```

The workflow publishes tags such as:

- `latest`: a convenient pointer to the most recently published image;
- `v1`: a tag used during initial learning;
- `<commit-sha>`: identifies an image built from a particular Git commit.

Important: the current workflow reuses the `v1` tag, so it is mutable and can be overwritten. For real releases, use unique version tags such as `1.0.0`, `1.0.1`, and immutable commit-SHA tags. Deploying by a pinned digest is even more reproducible than deploying by a mutable tag.

Authenticate interactively:

```bash
sudo docker login -u arum5123
```

Pull and inspect an image:

```bash
sudo docker pull arum5123/arumugam-calculator:latest
sudo docker images arum5123/arumugam-calculator
sudo docker image inspect arum5123/arumugam-calculator:latest
```

Use a Docker Hub Personal Access Token for automation, not an account password. Store it as a GitHub Actions secret. Never commit it.

---

## 8. Docker Compose

Docker Compose describes multiple related containers in a YAML file, commonly `compose.yaml` or `docker-compose.yml`.

This project has two main services:

1. `web`: Flask served by Gunicorn.
2. `nginx`: the reverse proxy exposed to the browser.

Compose creates a project network. Containers on that network can reach each other by service name. Therefore Nginx can proxy to `http://web:5000`.

Important Compose fields:

- `image`: image to run.
- `container_name`: explicit container name, if configured.
- `ports`: publishes a container port on the host, e.g. `80:80`.
- `expose`: documents/makes a port available to other services on the Compose network; it does not publish it on the host.
- `volumes`: mounts files or storage into a container.
- `depends_on`: controls service startup ordering; with health conditions it can wait for a dependency's health check during startup.
- `restart`: controls restart behaviour after a container exits.

Useful commands from the project directory:

```bash
sudo docker compose config
sudo docker compose pull
sudo docker compose up -d
sudo docker compose ps
sudo docker compose logs
sudo docker compose logs -f
sudo docker compose down
```

Always run `docker compose config` after editing YAML. YAML indentation is meaningful; use spaces, not tabs.

`docker compose down` removes the project's containers and network. It does not normally remove images or named volumes unless additional removal options are specified. Be careful with volume deletion because it can destroy persistent data.

---

## 9. Flask and Gunicorn

Flask is the Python web framework that handles HTTP routes and form submissions. It calls the calculator logic and returns an HTML response.

Gunicorn is a WSGI server used to serve the Flask application. Flask's built-in development server is intended for development, not as the production serving process.

A typical command is:

```bash
gunicorn --bind 0.0.0.0:5000 web:app
```

The bind address `0.0.0.0` makes the process listen on the container's network interfaces so another container can connect. Binding only to `127.0.0.1` inside the application container would prevent Nginx from reaching it over the Docker network.

---

## 10. Nginx reverse proxy

Nginx is the browser-facing web server and reverse proxy. It accepts requests and forwards them to the Flask/Gunicorn service.

A typical Nginx server block for this project looks like:

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://web:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Check the actual mounted Nginx configuration before replacing it.

Why a reverse proxy?

- one public entry point;
- separation between the web entry point and application process;
- a place to configure TLS, request limits, headers, and access logs;
- ability to serve static assets or route to more than one application later.

Test from Ubuntu:

```bash
curl -I http://localhost
```

A successful response commonly contains an HTTP 200 status. The exact response depends on the application route and configuration.

---

## 11. VirtualBox networking and port forwarding

The Ubuntu Server runs as a guest VM, while Windows is the host.

With VirtualBox NAT, a port-forwarding rule can map:

| Setting | Example |
|---|---|
| Protocol | TCP |
| Host IP | 127.0.0.1 |
| Host port | 8080 |
| Guest port | 80 |

The request path becomes:

```text
Windows browser localhost:8080
          -> VirtualBox NAT forwarding
          -> Ubuntu guest port 80
          -> Nginx container port 80
          -> Flask service web:5000
```

That is why the browser uses `http://localhost:8080` while Compose publishes Nginx on Ubuntu port 80.

If the VM uses bridged networking instead of NAT, it may be reached directly by its LAN IP address and the forwarding rule may not be needed. Do not expose the Flask port directly unless there is a clear reason.

---

## 12. Docker health checks

A running container is not necessarily a working application. A health check runs a command periodically and reports a status such as `starting`, `healthy`, or `unhealthy`.

Typical settings:

- `test`: the probe command;
- `interval`: time between checks;
- `timeout`: maximum time for a check;
- `retries`: consecutive failures before unhealthy;
- `start_period`: startup grace period.

Check Compose status:

```bash
sudo docker compose ps
```

Inspect health details:

```bash
sudo docker inspect calculator-web --format='{{.State.Health.Status}}'
sudo docker inspect calculator-nginx --format='{{.State.Health.Status}}'
```

A health check reports status; it does not by itself restart a container just because it becomes unhealthy. Docker restart policies generally react to the container process exiting, not solely to an unhealthy status. Monitoring and recovery logic may be needed for more advanced deployments.

---

## 13. GitHub Actions CI pipeline

GitHub Actions runs automated workflows in response to repository events.

The project's workflow is stored at:

```text
.github/workflows/ci.yml
```

The current workflow is intended to:

1. trigger on pushes to `main` and pull requests targeting `main`;
2. check out the repository;
3. set up Python 3.10;
4. run unit tests;
5. configure Docker Buildx;
6. log in to Docker Hub for push events;
7. build the Docker image;
8. push tags on push events; and
9. print a final success message.

A simplified representation of the important workflow logic:

```yaml
name: Python Docker CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  test-and-build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: Run Python tests
        run: python -m unittest discover -s tests -v

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Login to Docker Hub
        if: github.event_name == 'push'
        uses: docker/login-action@v3
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Build and push Docker image
        uses: docker/build-push-action@v6
        with:
          context: .
          push: ${{ github.event_name == 'push' }}
          tags: |
            arum5123/arumugam-calculator:latest
            arum5123/arumugam-calculator:v1
            arum5123/arumugam-calculator:${{ github.sha }}

      - name: CI/CD Success
        run: echo "Python tests and Docker image build completed!"
```

Use the actual workflow in the repository as the source of truth.

### 13.1 Why these steps?

- **Checkout:** makes repository files available to the runner.
- **Set up Python:** provides the required Python runtime.
- **Unit tests:** catch application regressions before publishing.
- **Buildx:** prepares Docker's build functionality.
- **Docker login:** authenticates using repository secrets.
- **Build and push:** packages the application and publishes the image.

The expression `${{ github.event_name == 'push' }}` makes the build action push the image on push events, but not on pull-request events. The login step is also limited to push events.

A green workflow means all configured steps passed. It does not prove that the image has been deployed or that the production browser flow works. Deployment verification is a separate step.

### 13.2 GitHub Secrets

The repository needs these Actions secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

Add them under the repository's **Settings → Secrets and variables → Actions** page.

Never put the token in the YAML file or commit it to Git. Use a narrowly scoped token where possible and rotate it if it is exposed.

---

## 14. Systemd boot deployment

Systemd manages services on Ubuntu. This project uses a oneshot service to run Docker Compose deployment commands when Ubuntu boots.

The service file is:

```text
/etc/systemd/system/arumugam-calculator.service
```

The project has used a configuration with this general pattern:

```ini
[Unit]
Description=Arumugam Calculator Docker Deployment
Requires=docker.service
After=docker.service network-online.target
Wants=network-online.target

[Service]
Type=oneshot
WorkingDirectory=/home/arum5123/projects/arumugam_ms
ExecStartPre=/usr/bin/docker compose pull
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
RemainAfterExit=yes
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Verify the actual file before editing it. The `WorkingDirectory` must match the real project path, and the Compose command must be available at the configured executable path.

### 14.1 Meaning of the important settings

- `Requires=docker.service`: declares a dependency on Docker.
- `After=`: orders this service after Docker and network-online.
- `WorkingDirectory`: ensures Compose runs in the project directory.
- `ExecStartPre`: pulls images before starting.
- `ExecStart`: starts the Compose services in detached mode.
- `ExecStop`: stops the Compose project when this Systemd service is stopped.
- `Type=oneshot`: runs a command sequence rather than managing a long-running foreground process.
- `RemainAfterExit=yes`: keeps the oneshot service marked active after its start commands finish.

Because this is a oneshot service, `active (exited)` can be normal. It means the start commands completed; it does not mean the containers have exited. Check containers separately with `docker compose ps`.

### 14.2 Manage the service

After creating or changing the service file:

```bash
sudo systemctl daemon-reload
sudo systemctl enable arumugam-calculator.service
sudo systemctl start arumugam-calculator.service
sudo systemctl status arumugam-calculator.service
```

Restart the deployment:

```bash
sudo systemctl restart arumugam-calculator.service
```

View logs:

```bash
sudo journalctl -u arumugam-calculator.service -n 50
sudo journalctl -u arumugam-calculator.service -f
```

The `ExecStartPre=docker compose pull` means the service attempts to pull the configured image tags during boot/start. This is why the server can pick up a newer `latest` image after it starts. The `restart: unless-stopped` Compose policy also helps containers restart if Docker restarts, but it is not a substitute for validating the complete deployment.

---

## 15. What is automated today, and what is not?

This distinction is important.

### Already implemented and demonstrated

- Git repository connected to GitHub.
- Python unit tests.
- GitHub Actions workflow.
- Docker image build in CI.
- Docker Hub image publishing.
- Docker Compose with Flask/Gunicorn and Nginx.
- Container health checks.
- Systemd boot-time image pull and Compose startup.
- Manual deployment restart using Systemd.
- Browser access through Nginx and VirtualBox port forwarding.

### Current deployment behaviour

When code is pushed to `main`:

1. GitHub Actions runs tests.
2. The Docker image is built.
3. The image is pushed to Docker Hub.
4. The running Ubuntu server does **not** automatically receive a deployment command from GitHub Actions in the current workflow.
5. If the server is already running, the operator runs:

```bash
sudo systemctl restart arumugam-calculator.service
```

6. If the server is powered off, the Systemd service pulls the configured image and starts the Compose application during the next boot, provided networking and Docker are available.

Therefore, the current solution is automated CI and image publishing, with manual deployment triggering on an already-running server and automated boot-time deployment. It is not yet push-to-server continuous deployment.

### Future CD options

A future pipeline could securely connect to the server after a successful image push and run a deployment script. Before doing that, implement:

- SSH key-based authentication;
- a dedicated deployment user with restricted permissions;
- GitHub Actions environment protection;
- secrets stored in GitHub, never in the repository;
- deployment health verification;
- rollback to a known-good image digest;
- clear handling for an unavailable server.

Do not expose the server's SSH port to the public internet solely for convenience. Consider a private network or a controlled self-hosted runner if appropriate.

---

## 16. Troubleshooting guide

### Git says password authentication is unsupported

Use GitHub CLI authentication, SSH, or a token. A normal GitHub account password is not accepted for HTTPS Git operations.

### `docker: command not found`

Install Docker Engine and the Compose plugin using the official Docker Ubuntu instructions, then verify:

```bash
docker --version
docker compose version
```

### Container name already in use

Inspect before removing anything:

```bash
sudo docker ps -a
```

If a specific old container is confirmed to be obsolete, remove that container only. Do not remove containers or volumes without understanding whether they contain needed data.

### Compose YAML parsing error

Validate the YAML:

```bash
sudo docker compose config
```

Use spaces, consistent indentation, and quote values where YAML interpretation may be ambiguous.

### No Compose configuration file found

Change into the project directory:

```bash
cd ~/projects/arumugam_ms
sudo docker compose ps
```

### `docker-compose` command not found

This project uses the modern Compose plugin syntax:

```bash
docker compose
```

There is a space, not a hyphen.

### Container is unhealthy

Inspect status and logs:

```bash
sudo docker compose ps
sudo docker compose logs web
sudo docker compose logs nginx
sudo docker inspect calculator-web
```

Possible causes include an incorrect Gunicorn module, missing dependencies, application startup failure, incorrect health-check path, port mismatch, or Nginx configuration errors.

### Browser cannot open localhost:8080

Check each layer:

1. Is the Ubuntu VM running?
2. Are both Compose containers running and healthy?
3. Does `curl -I http://localhost` work inside Ubuntu?
4. Is Nginx publishing guest port 80?
5. Is VirtualBox forwarding host 8080 to guest 80?
6. Is the Windows browser using the correct address?

### Systemd reports active (exited)

For a `Type=oneshot` service with `RemainAfterExit=yes`, this can be expected. Check the containers separately:

```bash
sudo systemctl status arumugam-calculator.service
sudo docker compose ps
sudo journalctl -u arumugam-calculator.service -n 50
```

---

## 17. Security essentials

1. Never commit Docker Hub tokens, GitHub tokens, passwords, or SSH private keys.
2. Store CI credentials in GitHub Actions secrets.
3. Use SSH keys and restrict remote access.
4. Keep Ubuntu and Docker components updated.
5. Avoid publishing the Flask port directly to the internet.
6. Use HTTPS for public applications.
7. Run the application as a non-root user inside the container where practical.
8. Pin and regularly update dependencies and base images.
9. Scan images for known vulnerabilities.
10. Restrict firewall rules to the ports actually required.
11. Back up important data and configuration.
12. Remember that membership in the Linux `docker` group effectively grants root-level control over the host.

The current calculator is a learning project. Before exposing it to the public internet, review authentication needs, input validation, TLS, firewall policy, logging, updates, and backups.

---

## 18. Production-readiness gaps and next improvements

The project is a useful beginner DevOps foundation, but it is not yet a complete production platform.

| Area | Current foundation | Recommended next improvement |
|---|---|---|
| Testing | Calculator unit tests | Flask route and integration tests |
| Code review | Push to main | Feature branches and Pull Requests |
| CI | Tests and Docker build | Cache, test reports, dependency checks |
| Image tags | latest, v1, commit SHA | Unique release versions and digest pinning |
| Deployment | Manual restart + boot pull | Controlled automated CD |
| Rollback | Older image may remain locally | Documented rollback to known-good digest |
| Security | GitHub secrets | Least privilege, non-root container, image scanning |
| Web traffic | HTTP through Nginx | Domain and HTTPS/TLS |
| Monitoring | Docker health checks and logs | Metrics, alerts, centralized logs |
| Backup | No application data store required yet | Back up configuration and any future persistent data |
| Reliability | Single Ubuntu VM | Recovery plan and tested restore process |

### Suggested learning order

1. Linux files, permissions, processes, services, and networking.
2. Git branches, Pull Requests, and merge conflicts.
3. Python unit and integration testing.
4. Docker images, layers, containers, volumes, and networks.
5. Docker Compose.
6. HTTP, DNS, TCP, ports, and Nginx.
7. GitHub Actions, workflow events, permissions, and secrets.
8. Continuous deployment and rollback.
9. Linux and container security.
10. Logs, metrics, monitoring, and alerts.
11. Cloud fundamentals.
12. Infrastructure as Code (Terraform).
13. Container orchestration (Kubernetes).

Do not rush to Kubernetes before understanding Linux, networking, Docker, and CI/CD.

---

## 19. Practical command reference

Run commands from the correct directory and use `sudo` where required by the server's permissions.

### Git

```bash
git status
git add .
git commit -m "Meaningful message"
git push origin main
git pull origin main
git log --oneline
git remote -v
```

### Docker

```bash
sudo docker --version
sudo docker images
sudo docker ps
sudo docker ps -a
sudo docker pull arum5123/arumugam-calculator:latest
sudo docker logs calculator-web
sudo docker inspect calculator-web
```

### Docker Compose

```bash
sudo docker compose config
sudo docker compose pull
sudo docker compose up -d
sudo docker compose ps
sudo docker compose logs
sudo docker compose logs -f
sudo docker compose down
```

### Systemd

```bash
sudo systemctl status docker
sudo systemctl status ssh
sudo systemctl status arumugam-calculator.service
sudo systemctl enable arumugam-calculator.service
sudo systemctl start arumugam-calculator.service
sudo systemctl restart arumugam-calculator.service
sudo systemctl daemon-reload
sudo journalctl -u arumugam-calculator.service -n 50
```

### Application checks

```bash
curl -I http://localhost
sudo docker compose ps
sudo docker images arum5123/arumugam-calculator
```

---

## 20. Final project summary

The project began as a simple Python calculator and grew into a multi-container web application with an automated build and image-publishing pipeline.

The key concepts to remember:

- Git manages source-code history.
- GitHub hosts the repository.
- GitHub Actions automates tests and image publishing.
- Python tests check application behaviour.
- Docker packages the application.
- Docker Hub stores the image.
- Docker Compose manages the application and proxy containers.
- Gunicorn serves Flask.
- Nginx forwards browser requests to Flask.
- Health checks report service responsiveness.
- Systemd starts the deployment during Ubuntu boot.
- VirtualBox port forwarding connects the Windows browser to the Ubuntu VM.

The most important learning outcome is not memorizing commands. It is understanding **why each component exists, what problem it solves, how it communicates with the next component, and how to verify it when something fails**.

This project is the foundation. The next milestone is to implement secure continuous deployment, release versioning, rollback, HTTPS, and monitoring.
