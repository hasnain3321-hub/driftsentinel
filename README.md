# DriftSentinel

**Detect. Reconcile. Recover.**

A GitOps Reliability Platform for Kubernetes.

## Features

- Automatic configuration drift detection
- Argo CD self-healing
- Live incident tracking
- Recovery analytics
- Rule-based risk scoring
- Jenkins CI and smoke testing
- Versioned Kubernetes releases
- Git-based rollback
- Non-root container security

## Architecture

    GitHub -> Jenkins -> Docker Build and Test
                            |
                     Manual Promotion
                            |
    GitOps -> Argo CD -> Kubernetes
                            |
                     Live Monitoring
                            |
                   FastAPI + SQLite
                            |
                   DriftSentinel UI

## Verified Results

| Experiment | Result |
|---|---|
| Automatic recovery | 10 seconds |
| Monitored recovery | 10.55 seconds |
| Jenkins CI | SUCCESS |
| Smoke tests | PASS |
| GitOps deployment | PASS |
| Git-based rollback | PASS |

## Technology Stack

Kubernetes, Argo CD, Jenkins, Docker, GitHub,
FastAPI, SQLite, HTML, CSS and JavaScript.

## Local Deployment

    docker compose up -d --build

Dashboard: http://localhost:8095

## Live Monitoring

    python3 scripts/monitor.py

Requires the configured Kubernetes cluster
and Argo CD application.

## GitOps Repository

https://github.com/hasnain3321-hub/driftsentinel-gitops

## Limitations

- Local prototype
- Polling-based monitoring
- Fixed replica baseline
- Manual image promotion
- Kubernetes database persistence pending

## Author

Syed Muhammad Hasnain Abbas Naqvi
