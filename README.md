# Arumugam Calculator — DevOps Learning Project

A Python calculator web application used to learn Linux, Git/GitHub, Docker, Docker Compose, Nginx, GitHub Actions CI/CD, Docker Hub, and Systemd service management.

## Project links

- **GitHub repository:** https://github.com/arum5123/arumugam_ms
- **Complete DevOps learning guide:** [docs/DEVOPS_PROJECT_GUIDE.md](docs/DEVOPS_PROJECT_GUIDE.md)
- **Docker Hub image:** https://hub.docker.com/r/arum5123/arumugam-calculator

## Application overview

The calculator accepts two numbers and an arithmetic operation, then displays the result in a browser.

### Technology stack

| Component | Purpose |
|---|---|
| Python | Calculator application logic |
| Flask | Web application and HTTP routes |
| Gunicorn | WSGI application server |
| Docker | Packages the application |
| Docker Compose | Runs the application and proxy services |
| Nginx | Reverse proxy for browser requests |
| Git and GitHub | Source-code version control and hosting |
| GitHub Actions | Automated tests, image build, and image publishing |
| Docker Hub | Stores published container images |
| Systemd | Starts the Compose deployment when Ubuntu boots |

## Architecture

### Request flow

```text
Browser (http://localhost:8080)
          |
          v
VirtualBox NAT port forwarding
Host port 8080 -> Ubuntu guest port 80
          |
          v
Nginx container (port 80)
          |
          | Docker Compose network
          v
Flask + Gunicorn container (port 5000)
          |
          v
Calculator logic
```

### CI and image publishing flow

```text
Developer pushes code to GitHub
          |
          v
GitHub Actions
  1. Checkout repository
  2. Set up Python
  3. Run unit tests
  4. Configure Docker Buildx
  5. Authenticate to Docker Hub (push event)
  6. Build and publish Docker image
          |
          v
Docker Hub
          |
          v
Ubuntu server can pull and run the image
```

**Deployment note:** The current GitHub Actions workflow tests the code and publishes the Docker image. It does not remotely trigger deployment on an already-running Ubuntu server. The current server deployment can be restarted manually with the Systemd service described below. The Systemd service also pulls the configured image and starts Compose during server boot.

## Run the project on Ubuntu

Clone the repository and enter its directory:

```bash
git clone https://github.com/arum5123/arumugam_ms.git
cd arumugam_ms
```

Check the Compose configuration before starting:

```bash
sudo docker compose config
```

Pull the configured images and start the services:

```bash
sudo docker compose pull
sudo docker compose up -d
```

Check container status:

```bash
sudo docker compose ps
```

View application and proxy logs:

```bash
sudo docker compose logs
sudo docker compose logs -f
```

On the Ubuntu server, test the Nginx endpoint:

```bash
curl -I http://localhost
```

If Ubuntu runs in VirtualBox with NAT port forwarding configured from Windows host port **8080** to Ubuntu guest port **80**, open this address in the Windows browser:

```text
http://localhost:8080
```

The browser address depends on your VirtualBox network configuration. If you use bridged networking, use the Ubuntu VM's reachable IP address instead.

## Run unit tests

From the repository root, run:

```bash
python3 -m unittest discover -s tests -v
```

The GitHub Actions workflow runs the same unit-test discovery command before building the image.

## Docker image

The published image is:

```text
arum5123/arumugam-calculator
```

Pull the latest image manually:

```bash
sudo docker pull arum5123/arumugam-calculator:latest
```

The CI workflow publishes the `latest`, `v1`, and Git commit SHA tags. The `latest` and `v1` tags are mutable; use a unique release tag or image digest when you need a reproducible deployment.

## GitHub Actions secrets

For Docker Hub publishing, configure these repository Actions secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`

Go to **GitHub repository → Settings → Secrets and variables → Actions** to add them.

Never store access tokens, passwords, or private SSH keys in source files or commit them to Git.

## Restart the Ubuntu deployment

If the Systemd service has been installed and configured on the Ubuntu server:

```bash
sudo systemctl status arumugam-calculator.service
sudo systemctl restart arumugam-calculator.service
sudo docker compose ps
```

The service file is expected at:

```text
/etc/systemd/system/arumugam-calculator.service
```

Check the actual service configuration and project working directory on your server before relying on these commands.

## Troubleshooting quick reference

| Problem | First check |
|---|---|
| Compose file not found | Run `pwd` and `ls -la`; change to the repository root |
| YAML parsing error | Run `sudo docker compose config` and check indentation |
| Container is unhealthy | Run `sudo docker compose ps` and `sudo docker compose logs` |
| Browser cannot connect | Check Compose status, Nginx port mapping, and VirtualBox port forwarding |
| Systemd service issue | Run `sudo systemctl status arumugam-calculator.service` and `sudo journalctl -u arumugam-calculator.service -n 50` |
| GitHub Actions publishing fails | Check workflow logs and the two Docker Hub Actions secrets |

For the detailed explanations, command-by-command walkthroughs, architecture, security notes, and next learning steps, read the **[Complete DevOps Project Guide](docs/DEVOPS_PROJECT_GUIDE.md)**.

## Learning roadmap

1. Linux and SSH fundamentals
2. Git branches, commits, and Pull Requests
3. Python testing
4. Docker images, containers, and networks
5. Docker Compose
6. HTTP, ports, and Nginx reverse proxy
7. GitHub Actions CI
8. Docker Hub image publishing
9. Systemd and server operations
10. Secure continuous deployment, rollback, HTTPS, and monitoring

This is a learning project. Review security, TLS, firewall rules, dependency updates, image scanning, and rollback procedures before exposing it to public production traffic.
