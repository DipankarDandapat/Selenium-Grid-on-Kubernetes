
# 🚀 Selenium Grid on Kubernetes — Pytest Automation Framework

A production-ready Python pytest automation framework that runs tests in parallel on Selenium Grid deployed on Kubernetes. Supports two Selenium Grid architectures with full Page Object Model (POM) design pattern implementation.

---

## 📑 Table of Contents

1. [Selenium Grid Architectures](#-selenium-grid-architectures)
   - [Hub and Node (Standard)](#1-hub-and-node-standard)
   - [Dynamic Grid (Native Kubernetes)](#2-dynamic-grid-native-kubernetes)
   - [Architecture Comparison](#-architecture-comparison)
2. [Project Information](#-project-information)
3. [Project Structure](#-project-structure)
4. [Components](#-components)
5. [Prerequisites](#-prerequisites)
6. [How to Setup the Grid](#-how-to-setup-the-grid)
7. [How to Run Tests](#-how-to-run-tests)
8. [How to Use Kubernetes to Run Tests](#-how-to-use-kubernetes-to-run-tests)
9. [Jenkins Pipeline](#-jenkins-pipeline)
10. [Test Report](#-test-report)

---

## 🏗️ Selenium Grid Architectures

Selenium Grid can be deployed on Kubernetes using two distinct architectures. Each has its own advantages, trade-offs, and use cases.

### 1. Hub and Node (Standard)

In this architecture, a **persistent, centralized Hub** deployment manages test routing, while **static or autoscaled browser Node deployments** handle test execution.

**How it works:**
- The Hub receives all WebDriver session requests from test clients
- The Hub routes each session to an available Node (Chrome or Firefox)
- Nodes are pre-deployed as Kubernetes Deployments with fixed replica counts
- Horizontal Pod Autoscaler (HPA) can scale Node pods based on CPU/memory utilization
- Nodes register with the Hub via the Selenium Event Bus (ports 4442/4443)

#### Architecture Diagram

```mermaid
graph TB
    subgraph "pytest-xdist (10 Parallel Workers)"
        W1[Worker 1]
        W2[Worker 2]
        W3[Worker 3]
        WN[Worker N]
    end

    subgraph "Kubernetes Cluster — Namespace: selenium-grid-standard"
        SVC_HUB[Selenium Hub Service<br/>:4444 NodePort]

        subgraph "Hub Deployment"
            HUB["Selenium Hub<br/>Router + Distributor<br/>+ SessionMap + SessionQueue<br/>:4442 :4443 :4444"]
        end

        subgraph "Chrome Node Deployment (replicas: 5)"
            CN1[Chrome Node 1<br/>max-sessions: 2]
            CN2[Chrome Node 2<br/>max-sessions: 2]
            CN3[Chrome Node 3<br/>max-sessions: 2]
        end

        subgraph "Firefox Node Deployment (replicas: 3)"
            FN1[Firefox Node 1<br/>max-sessions: 2]
            FN2[Firefox Node 2<br/>max-sessions: 2]
        end

        HPA["Horizontal Pod<br/>Autoscaler<br/>min: 3, max: 15"]
    end

    W1 -->|HTTP WebDriver| SVC_HUB
    W2 -->|HTTP WebDriver| SVC_HUB
    W3 -->|HTTP WebDriver| SVC_HUB
    WN -->|HTTP WebDriver| SVC_HUB

    SVC_HUB --> HUB

    HUB -->|Event Bus<br/>:4442 :4443| CN1
    HUB -->|Event Bus| CN2
    HUB -->|Event Bus| CN3
    HUB -->|Event Bus| FN1
    HUB -->|Event Bus| FN2

    HPA -.->|Scale Up/Down| CN1
    HPA -.->|Scale Up/Down| CN2
    HPA -.->|Scale Up/Down| CN3

    style HUB fill:#4CAF50,color:#fff
    style SVC_HUB fill:#2196F3,color:#fff
    style HPA fill:#FF9800,color:#fff
```

#### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Hub** | Persistent deployment, always running |
| **Nodes** | Pre-deployed, persistent pods waiting for sessions |
| **Scaling** | Manual replica count or HPA-based autoscaling |
| **Resource Usage** | Higher — Nodes run even when idle |
| **Session Startup** | Fast — Nodes are already running |
| **Session Routing** | Hub distributes sessions via Event Bus |
| **Best For** | Steady, predictable test workloads |

---

### 2. Dynamic Grid (Native Kubernetes)

Available since **Selenium 4.41.0**, the Grid runs natively inside Kubernetes using `KubernetesSessionFactory` to automatically **spin up ephemeral browser pods on demand** and **terminate them after the session ends**.

**How it works:**
- A single Grid deployment runs all components (Router, Distributor, SessionMap, SessionQueue, Node)
- The Node is configured with `KubernetesSessionFactory` instead of local browser drivers
- When a session request arrives, the Grid creates a **new browser Pod** in the Kubernetes namespace
- The Pod runs a Selenium Node with the requested browser
- When the session ends, the **Pod is automatically terminated**
- Resources are freed immediately after use

#### Architecture Diagram

```mermaid
graph TB
    subgraph "pytest-xdist (10 Parallel Workers)"
        W1[Worker 1]
        W2[Worker 2]
        W3[Worker 3]
        WN[Worker N]
    end

    subgraph "Kubernetes Cluster — Namespace: selenium-grid-dynamic"
        SVC_GRID[Selenium Grid Service<br/>:4444 NodePort]

        subgraph "Grid Deployment (Single Pod)"
            GRID["Dynamic Grid<br/>Router + Distributor + Node<br/>KubernetesSessionFactory<br/>:4444"]
            SA["ServiceAccount<br/>+ RBAC<br/>(create/delete pods)"]
        end

        subgraph "Ephemeral Browser Pods (Created On-Demand)"
            POD1["Chrome Pod 1<br/>Created for Session 1<br/>→ Terminated after session"]
            POD2["Chrome Pod 2<br/>Created for Session 2<br/>→ Terminated after session"]
            POD3["Firefox Pod 3<br/>Created for Session 3<br/>→ Terminated after session"]
            PODN["Chrome Pod N<br/>Created for Session N<br/>→ Terminated after session"]
        end

        CM["ConfigMap<br/>config.toml<br/>KubernetesSessionFactory"]
    end

    W1 -->|HTTP WebDriver| SVC_GRID
    W2 -->|HTTP WebDriver| SVC_GRID
    W3 -->|HTTP WebDriver| SVC_GRID
    WN -->|HTTP WebDriver| SVC_GRID

    SVC_GRID --> GRID

    GRID -->|1. Create Pod| POD1
    GRID -->|2. Create Pod| POD2
    GRID -->|3. Create Pod| POD3
    GRID -->|N. Create Pod| PODN

    POD1 -.->|4. Session End → Delete Pod| GRID
    POD2 -.->|4. Session End → Delete Pod| GRID
    POD3 -.->|4. Session End → Delete Pod| GRID
    PODN -.->|4. Session End → Delete Pod| GRID

    SA -.->|RBAC Permissions| GRID
    CM -.->|Configuration| GRID

    style GRID fill:#4CAF50,color:#fff
    style SVC_GRID fill:#2196F3,color:#fff
    style SA fill:#FF9800,color:#fff
    style POD1 fill:#E91E63,color:#fff,stroke-dasharray: 5 5
    style POD2 fill:#E91E63,color:#fff,stroke-dasharray: 5 5
    style POD3 fill:#E91E63,color:#fff,stroke-dasharray: 5 5
    style PODN fill:#E91E63,color:#fff,stroke-dasharray: 5 5
```

#### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Hub** | Single deployment running all Grid components |
| **Nodes** | Ephemeral — created per session, destroyed after |
| **Scaling** | Automatic — pods scale with demand, zero when idle |
| **Resource Usage** | Lower — no idle nodes consuming resources |
| **Session Startup** | Slightly slower — pod creation takes ~5-10 seconds |
| **Session Routing** | Grid creates pod, routes session directly |
| **Best For** | Variable, bursty, or cost-sensitive workloads |

---

### 📊 Architecture Comparison

```mermaid
graph LR
    subgraph "Hub & Node (Standard)"
        direction TB
        SN_HUB["Persistent Hub<br/>Always Running"]
        SN_NODE["Persistent Nodes<br/>Always Running<br/>(5 Chrome + 3 Firefox)"]
        SN_HPA["HPA Autoscaler<br/>CPU/Memory Based"]
        SN_HUB --> SN_NODE
        SN_HPA -.-> SN_NODE
    end

    subgraph "Dynamic Grid (Native K8s)"
        direction TB
        DG_GRID["Single Grid Pod<br/>Always Running"]
        DG_PODS["Ephemeral Pods<br/>Created On-Demand<br/>Destroyed After Session"]
        DG_GRID -->|"Session Request"| DG_PODS
        DG_PODS -.->|"Session End"| DG_GRID
    end

    style SN_HUB fill:#4CAF50,color:#fff
    style SN_NODE fill:#2196F3,color:#fff
    style SN_HPA fill:#FF9800,color:#fff
    style DG_GRID fill:#4CAF50,color:#fff
    style DG_PODS fill:#E91E63,color:#fff,stroke-dasharray: 5 5
```

| Feature | Hub and Node (Standard) | Dynamic Grid (Native K8s) |
|---------|------------------------|---------------------------|
| **Deployment Model** | Separate Hub + Node deployments | Single Grid deployment |
| **Node Lifecycle** | Persistent (always running) | Ephemeral (created per session) |
| **Resource When Idle** | High (nodes stay running) | Low (only Grid pod running) |
| **Session Startup Time** | ⚡ Fast (~1-2s) | 🐢 Slower (~5-10s, pod creation) |
| **Scaling** | HPA on CPU/Memory | Automatic (pod per session) |
| **Max Parallel Sessions** | Fixed by node replicas × max-sessions | Limited by cluster resources |
| **Browser Pod Isolation** | Shared (multiple sessions per node) | Full (one session per pod) |
| **Cleanup** | Manual (pods persist) | Automatic (pods auto-terminated) |
| **RBAC Required** | No | Yes (create/delete pods) |
| **K8s Native** | No (just runs in K8s) | Yes (uses K8s API) |
| **Min Selenium Version** | Any Selenium 4.x | Selenium 4.41.0+ |
| **ConfigMap Needed** | No | Yes (config.toml) |
| **Best For** | High-volume, predictable workloads | Variable, bursty, cost-sensitive workloads |
| **Cost Efficiency** | Lower (pays for idle nodes) | Higher (pays only for active sessions) |
| **Complexity** | Simple | Moderate (RBAC, ConfigMap) |

---

## 📋 Project Information

This is a **Python pytest automation framework** designed to run **10 test cases in parallel** on a Selenium Grid deployed on Kubernetes. It implements the **Page Object Model (POM)** design pattern for maintainable and scalable test code.

### Key Features

- ✅ **Page Object Model (POM)** — Clean separation of page logic and test logic
- ✅ **Parallel Execution** — Run 10 tests simultaneously using `pytest-xdist`
- ✅ **Two Grid Architectures** — Support for both Hub-Node and Dynamic Grid
- ✅ **Kubernetes Native** — Full K8s deployment YAMLs with Kustomize
- ✅ **Jenkins Pipeline** — CI/CD ready with parameterized pipeline
- ✅ **HTML Reports** — Self-contained test reports with screenshots
- ✅ **Configurable** — Environment variable driven configuration
- ✅ **Logging** — Comprehensive logging throughout the framework

---

## 📁 Project Structure

```text
Selenium Grid on Kubernetes/
│
├── README.md                          # This file
├── Jenkinsfile                        # Jenkins CI/CD pipeline
├── requirements.txt                   # Python dependencies
├── pytest.ini                         # Pytest configuration
├── conftest.py                        # Root conftest (path setup)
├── .gitignore
│
├── k8s/                               # Kubernetes manifests
│   ├── hub-node-standard/             # Hub-Node architecture YAMLs
│   │   ├── namespace.yaml
│   │   ├── selenium-hub-deployment.yaml
│   │   ├── selenium-hub-service.yaml
│   │   ├── selenium-node-chrome-deployment.yaml
│   │   ├── selenium-node-firefox-deployment.yaml
│   │   ├── selenium-node-chrome-hpa.yaml
│   │   └── kustomization.yaml
│   │
│   └── dynamic-grid/                  # Dynamic Grid architecture YAMLs
│       ├── namespace.yaml
│       ├── rbac.yaml
│       ├── configmap.yaml
│       ├── selenium-grid-deployment.yaml
│       ├── selenium-grid-service.yaml
│       └── kustomization.yaml
│
├── src/                               # Source code (POM)
│   ├── __init__.py
│   ├── pages/                         # Page Object classes
│   │   ├── __init__.py
│   │   ├── base_page.py               # Base page with common methods
│   │   ├── login_page.py              # Login page object
│   │   ├── checkboxes_page.py         # Checkboxes page object
│   │   ├── dropdown_page.py           # Dropdown page object
│   │   ├── dynamic_loading_page.py    # Dynamic loading page object
│   │   └── key_presses_page.py        # Key presses page object
│   │
│   ├── utils/                         # Utility modules
│   │   ├── __init__.py
│   │   ├── config.py                  # Configuration from env vars
│   │   ├── driver_factory.py          # Remote WebDriver factory
│   │   └── logger.py                  # Logging utility
│   │
│   └── locators/                      # Web element locators
│       ├── __init__.py
│       ├── login_locators.py
│       ├── checkboxes_locators.py
│       ├── dropdown_locators.py
│       ├── dynamic_loading_locators.py
│       └── key_presses_locators.py
│
├── tests/                             # Test files (10 test cases)
│   ├── __init__.py
│   ├── conftest.py                    # Test fixtures
│   ├── test_login.py                  # 2 tests (login valid/invalid)
│   ├── test_checkboxes.py             # 2 tests (check/uncheck all)
│   ├── test_dropdown.py               # 2 tests (select by text/value)
│   ├── test_dynamic_loading.py        # 2 tests (hidden/not-rendered)
│   └── test_key_presses.py            # 2 tests (TAB/ENTER keys)
│
└── reports/                           # Generated test reports
    └── .gitkeep
```

---

## 🧩 Components

### Page Object Model (POM) Layers

```mermaid
graph TB
    subgraph "Test Layer"
        T1[test_login.py]
        T2[test_checkboxes.py]
        T3[test_dropdown.py]
        T4[test_dynamic_loading.py]
        T5[test_key_presses.py]
    end

    subgraph "Page Object Layer"
        BP[BasePage]
        LP[LoginPage]
        CP[CheckboxesPage]
        DP[DropdownPage]
        DLP[DynamicLoadingPage]
        KPP[KeyPressesPage]
    end

    subgraph "Locator Layer"
        LL[LoginLocators]
        CL[CheckboxesLocators]
        DL[DropdownLocators]
        DLL[DynamicLoadingLocators]
        KPL[KeyPressesLocators]
    end

    subgraph "Utility Layer"
        CFG[Config]
        DF[DriverFactory]
        LOG[Logger]
    end

    subgraph "Infrastructure Layer"
        SG[Selenium Grid on K8s]
        K8S[Kubernetes Cluster]
    end

    T1 --> LP
    T2 --> CP
    T3 --> DP
    T4 --> DLP
    T5 --> KPP

    LP --> BP
    CP --> BP
    DP --> BP
    DLP --> BP
    KPP --> BP

    LP --> LL
    CP --> CL
    DP --> DL
    DLP --> DLL
    KPP --> KPL

    BP --> DF
    BP --> LOG
    DF --> CFG
    DF --> SG
    SG --> K8S

    style BP fill:#4CAF50,color:#fff
    style DF fill:#2196F3,color:#fff
    style SG fill:#FF9800,color:#fff
```

### Component Descriptions

| Component | File | Description |
|-----------|------|-------------|
| **Config** | `src/utils/config.py` | Reads configuration from environment variables (GRID_URL, BROWSER, timeouts, etc.) |
| **DriverFactory** | `src/utils/driver_factory.py` | Creates Remote WebDriver instances connecting to Selenium Grid |
| **Logger** | `src/utils/logger.py` | Provides configured loggers for all components |
| **BasePage** | `src/pages/base_page.py` | Abstract base with common WebDriver operations (click, type, wait, etc.) |
| **Page Objects** | `src/pages/*.py` | Specific page objects inheriting from BasePage |
| **Locators** | `src/locators/*.py` | Centralized element locators (By.ID, By.CSS_SELECTOR, etc.) |
| **Test Files** | `tests/test_*.py` | Test cases using page objects and pytest fixtures |
| **conftest.py** | `tests/conftest.py` | Pytest fixtures for driver and page objects |
| **K8s Manifests** | `k8s/**/*.yaml` | Kubernetes deployment YAMLs for both architectures |
| **Jenkinsfile** | `Jenkinsfile` | CI/CD pipeline with parameterized Grid deployment |

---

## ✅ Prerequisites

### Local Development
- **Python 3.10+**
- **pip** (Python package manager)
- **kubectl** (Kubernetes CLI)
- **A running Kubernetes cluster** (Minikube, Kind, EKS, GKE, AKS, etc.)

### Kubernetes Cluster
- **Kubernetes 1.24+**
- **Minimum resources:** 4 CPU cores, 8GB RAM
- **kubectl** configured to connect to your cluster

### Jenkins (Optional)
- **Jenkins 2.400+**
- **Kubernetes plugin** installed
- **Jenkins agent** with kubectl access

---

## 🔧 How to Setup the Grid

### Option A: Hub and Node (Standard) Architecture

```bash
# 1. Navigate to the project root
cd Selenium Grid on Kubernetes

# 2. Deploy using Kustomize
kubectl apply -k k8s/hub-node-standard/

# 3. Verify deployments
kubectl get all -n selenium-grid-standard

# 4. Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app=selenium-hub -n selenium-grid-standard --timeout=180s
kubectl wait --for=condition=ready pod -l app=selenium-node-chrome -n selenium-grid-standard --timeout=180s

# 5. Get the Grid URL (if using Minikube)
minikube service selenium-hub -n selenium-grid-standard --url

# Or use port-forward
kubectl port-forward svc/selenium-hub -n selenium-grid-standard 4444:4444

# 6. Verify Grid is running
curl http://localhost:4444/status
```

### Option B: Dynamic Grid (Native Kubernetes) Architecture

```bash
# 1. Navigate to the project root
cd Selenium Grid on Kubernetes

# 2. Deploy using Kustomize
kubectl apply -k k8s/dynamic-grid/

# 3. Verify deployments
kubectl get all -n selenium-grid-dynamic

# 4. Wait for Grid pod to be ready
kubectl wait --for=condition=ready pod -l app=selenium-grid -n selenium-grid-dynamic --timeout=180s

# 5. Get the Grid URL (if using Minikube)
minikube service selenium-hub -n selenium-grid-dynamic --url

# Or use port-forward
kubectl port-forward svc/selenium-hub -n selenium-grid-dynamic 4444:4444

# 6. Verify Grid is running
curl http://localhost:4444/status
```

### Cleanup

```bash
# Remove Hub-Node architecture
kubectl delete -k k8s/hub-node-standard/

# Remove Dynamic Grid architecture
kubectl delete -k k8s/dynamic-grid/
```

---

## 🏃 How to Run Tests

### Install Dependencies

```bash
cd selenium-grid-k8s-pytest
pip install -r requirements.txt
```

### Run Tests Locally (with Grid running)

```bash
# Set the Grid URL (adjust based on your setup)
export GRID_URL="http://localhost:4444"
export BROWSER="chrome"
export HEADLESS="true"

# Run all 10 tests sequentially
pytest

# Run all 10 tests in parallel (10 workers)
pytest -n 10

# Run with auto-detect workers
pytest -n auto

# Run specific test file
pytest tests/test_login.py -v

# Run specific test
pytest tests/test_login.py::TestLogin::test_login_with_valid_credentials -v

# Run tests by marker
pytest -m smoke -v
pytest -m "login and smoke" -v

# Run with HTML report
pytest -n 10 --html=reports/report.html --self-contained-html

# Run with JUnit XML report (for CI)
pytest -n 10 --junitxml=reports/junit-report.xml
```

### Parallel Execution Example

With 10 test cases and 10 parallel workers, each test runs on its own Grid session simultaneously:

```bash
# This runs all 10 tests in parallel, saving ~90% of execution time
export GRID_URL="http://localhost:4444"
pytest -n 10 -v --html=reports/report.html --self-contained-html
```

**Execution Time Comparison:**

| Mode | Workers | Approx. Time | Speedup |
|------|---------|-------------|---------|
| Sequential | 1 | ~120 seconds | 1x |
| Parallel | 5 | ~24 seconds | 5x |
| Parallel | 10 | ~12 seconds | 10x |

---

## ☸️ How to Use Kubernetes to Run Tests

### Full Workflow: Deploy Grid → Run Tests → Collect Results → Cleanup

```bash
#!/bin/bash
set -e

# ============================================
# Step 1: Deploy Selenium Grid on Kubernetes
# ============================================
echo ">>> Deploying Selenium Grid (Hub-Node Standard)..."
kubectl apply -k k8s/hub-node-standard/

# ============================================
# Step 2: Wait for Grid to be ready
# ============================================
echo ">>> Waiting for Selenium Hub to be ready..."
kubectl wait --for=condition=ready pod -l app=selenium-hub -n selenium-grid-standard --timeout=180s
kubectl wait --for=condition=ready pod -l app=selenium-node-chrome -n selenium-grid-standard --timeout=180s

# ============================================
# Step 3: Port-forward Grid to localhost
# ============================================
echo ">>> Setting up port-forward..."
kubectl port-forward svc/selenium-hub -n selenium-grid-standard 4444:4444 &
PORT_FORWARD_PID=$!
sleep 5

# ============================================
# Step 4: Run tests in parallel
# ============================================
echo ">>> Running 10 tests in parallel..."
export GRID_URL="http://localhost:4444"
export BROWSER="chrome"
export HEADLESS="true"

pytest -n 10 \
    --html=reports/report.html \
    --self-contained-html \
    --junitxml=reports/junit-report.xml \
    -v

# ============================================
# Step 5: Cleanup
# ============================================
echo ">>> Cleaning up..."
kill $PORT_FORWARD_PID
kubectl delete -k k8s/hub-node-standard/

echo ">>> Done! Check reports/report.html for results."
```

### Running Tests from Inside Kubernetes (Pod-to-Pod)

If your test runner is inside the cluster (e.g., Jenkins agent pod), use the internal service URL:

```bash
# For Hub-Node Standard architecture
export GRID_URL="http://selenium-hub.selenium-grid-standard.svc.cluster.local:4444"

# For Dynamic Grid architecture
export GRID_URL="http://selenium-grid.selenium-grid-dynamic.svc.cluster.local:4444"

pytest -n 10 -v
```

### Monitor Grid Status

```bash
# Watch Grid pods
kubectl get pods -n selenium-grid-standard -w

# For Dynamic Grid, watch ephemeral browser pods being created/deleted
kubectl get pods -n selenium-grid-dynamic -w

# Check Grid status via API
kubectl exec -it deploy/selenium-hub -n selenium-grid-standard -- curl -s localhost:4444/status | python -m json.tool
```

---

## 🔧 Jenkins Pipeline

The `Jenkinsfile` provides a fully parameterized CI/CD pipeline:

### Pipeline Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `GRID_ARCHITECTURE` | `hub-node` | Choose `hub-node` (Standard) or `dynamic` (Dynamic Grid) |
| `BROWSER` | `chrome` | Browser to test against (`chrome` or `firefox`) |
| `PARALLEL_WORKERS` | `10` | Number of parallel test workers |
| `SELENIUM_VERSION` | `4.21.0` | Selenium Grid Docker image version |
| `K8S_NAMESPACE` | *(auto)* | Override Kubernetes namespace |

### Pipeline Stages

```mermaid
graph LR
    S1[Checkout] --> S2[Setup Python]
    S2 --> S3[Cleanup Existing Grid]
    S3 --> S4[Deploy Selenium Grid]
    S4 --> S5[Verify Grid is Up]
    S5 --> S6[Run Tests in Parallel]
    S6 --> S7[Collect Test Results]
    S7 --> S8[Archive & Publish]
    S8 --> S9[Cleanup Grid]

    style S4 fill:#4CAF50,color:#fff
    style S6 fill:#2196F3,color:#fff
    style S8 fill:#FF9800,color:#fff
```

### How to Use the Jenkins Pipeline

1. **Create a new Pipeline job in Jenkins:**
   - Go to Jenkins → New Item
   - Select "Pipeline"
   - Name it `selenium-grid-k8s-tests`

2. **Configure the Pipeline:**
   - Under "Pipeline" section:
     - Definition: `Pipeline script from SCM`
     - SCM: `Git`
     - Repository URL: `https://github.com/your-repo/selenium-grid-k8s-pytest.git`
     - Script Path: `Jenkinsfile`

3. **Ensure Jenkins has Kubernetes access:**
   - Jenkins agent must have `kubectl` access to your cluster
   - Or use the Kubernetes plugin with a Jenkins agent pod

4. **Run the pipeline:**
   - Click "Build with Parameters"
   - Select Grid Architecture, Browser, and Parallel Workers
   - Click "Build"

5. **View results:**
   - Check "Test Results" for JUnit reports
   - Check "Test Results Report" for HTML report
   - Check "Build Artifacts" for all reports

---

## 📊 Test Report

After running tests, the following reports are generated in the `reports/` directory:

| File | Description |
|------|-------------|
| `report.html` | Self-contained HTML report with test details |
| `junit-report.xml` | JUnit XML format for CI/CD integration |
| `test-output.log` | Raw console output |
| `screenshots/` | Screenshots captured during test failures |

### Sample Test Output

```text
============================================== test session starts ==============================================
platform linux -- Python 3.11.0, pytest-8.2.0, pluggy-1.5.0
plugins: xdist-3.6.1, html-4.1.1, metadata-3.1.1, timeout-2.3.1
rootdir: /app
configfile: pytest.ini
plugins: xdist-3.6.1, html-4.1.1, metadata-3.1.1
10 workers [10 items]

tests/test_login.py::TestLogin::test_login_with_valid_credentials                    PASSED [ 10%]
tests/test_login.py::TestLogin::test_login_with_invalid_credentials                  PASSED [ 20%]
tests/test_checkboxes.py::TestCheckboxes::test_check_all_checkboxes                  PASSED [ 30%]
tests/test_checkboxes.py::TestCheckboxes::test_uncheck_all_checkboxes                PASSED [ 40%]
tests/test_dropdown.py::TestDropdown::test_select_option_by_visible_text             PASSED [ 50%]
tests/test_dropdown.py::TestDropdown::test_select_option_by_value                    PASSED [ 60%]
tests/test_dynamic_loading.py::TestDynamicLoading::test_dynamic_content_element_hidden   PASSED [ 70%]
tests/test_dynamic_loading.py::TestDynamicLoading::test_dynamic_content_element_not_rendered PASSED [ 80%]
tests/test_key_presses.py::TestKeyPresses::test_press_tab_key                        PASSED [ 90%]
tests/test_key_presses.py::TestKeyPresses::test_press_enter_key                      PASSED [100%]

============================================== 10 passed in 12.45s ==============================================
```

---

## 📝 License

This project is licensed under the MIT License.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Summary

This project provides a **complete, production-ready** framework with:

### What's Included

| Component | Count | Details |
|-----------|-------|---------|
| **K8s YAML Files (Hub-Node)** | 7 files | Namespace, Hub Deploy+Service, Chrome/Firefox Node Deployments, HPA, Kustomization |
| **K8s YAML Files (Dynamic Grid)** | 6 files | Namespace, RBAC, ConfigMap, Grid Deploy+Service, Kustomization |
| **Page Objects** | 6 classes | BasePage + 5 specific page objects |
| **Locator Classes** | 5 classes | One per page |
| **Utility Classes** | 3 classes | Config, DriverFactory, Logger |
| **Test Files** | 5 files | 10 test cases total |
| **Jenkinsfile** | 1 file | Full parameterized CI/CD pipeline |
| **README.md** | 1 file | Complete documentation with Mermaid diagrams |

### How 10 Tests Run in Parallel

```bash
pytest -n 10
```

This spawns **10 pytest-xdist workers**, each:
1. Creates its own **Remote WebDriver** session connecting to the Selenium Grid
2. The Grid routes each session to an available Node (Standard) or creates an ephemeral Pod (Dynamic)
3. All 10 tests execute **simultaneously**, reducing total time from ~120s to ~12s

### Two Architecture Choices

- **Hub-Node (Standard):** Best for predictable, high-volume workloads with fast session startup
- **Dynamic Grid (Native K8s):** Best for variable, cost-sensitive workloads with automatic resource cleanup
```