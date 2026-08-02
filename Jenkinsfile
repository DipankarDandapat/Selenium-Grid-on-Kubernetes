pipeline {
    agent {
        kubernetes {
            yaml '''
apiVersion: v1
kind: Pod
spec:
  containers:
  - name: python
    image: python:3.11-slim
    command: ["sleep", "infinity"]
    resources:
      requests:
        cpu: "500m"
        memory: "1Gi"
      limits:
        cpu: "1000m"
        memory: "2Gi"
  - name: kubectl
    image: bitnami/kubectl:latest
    command: ["sleep", "infinity"]
'''
        }
    }

    environment {
        PYTHONUNBUFFERED = "1"
        PYTHONDONTWRITEBYTECODE = "1"
        REPORTS_DIR = "reports"
    }

    parameters {
        choice(name: 'GRID_ARCHITECTURE', choices: ['hub-node', 'dynamic'], description: 'Select Selenium Grid architecture')
        choice(name: 'BROWSER', choices: ['chrome', 'firefox'], description: 'Browser to test against')
        string(name: 'PARALLEL_WORKERS', defaultValue: '10', description: 'Number of parallel test workers')
        string(name: 'SELENIUM_VERSION', defaultValue: '4.21.0', description: 'Selenium Grid Docker image version')
        string(name: 'K8S_NAMESPACE', defaultValue: '', description: 'Kubernetes namespace (leave empty for default)')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    if (params.K8S_NAMESPACE) {
                        env.GRID_NAMESPACE = params.K8S_NAMESPACE
                    } else if (params.GRID_ARCHITECTURE == 'hub-node') {
                        env.GRID_NAMESPACE = 'selenium-grid-standard'
                    } else {
                        env.GRID_NAMESPACE = 'selenium-grid-dynamic'
                    }
                }
            }
        }

        stage('Setup Python Environment') {
            steps {
                container('python') {
                    sh '''
                        python -m pip install --upgrade pip
                        pip install -r requirements.txt
                    '''
                }
            }
        }

        stage('Cleanup Existing Grid') {
            steps {
                container('kubectl') {
                    sh "kubectl delete namespace ${env.GRID_NAMESPACE} --ignore-not-found=true --timeout=60s || true"
                }
            }
        }

        stage('Deploy Selenium Grid') {
            steps {
                container('kubectl') {
                    script {
                        if (params.GRID_ARCHITECTURE == 'hub-node') {
                            sh """
                                kubectl apply -k k8s/hub-node-standard/
                                kubectl wait --for=condition=ready pod -l app=selenium-hub -n ${env.GRID_NAMESPACE} --timeout=180s
                                kubectl wait --for=condition=ready pod -l app=selenium-node-chrome -n ${env.GRID_NAMESPACE} --timeout=180s || true
                            """
                            env.GRID_URL = "http://selenium-hub.${env.GRID_NAMESPACE}.svc.cluster.local:4444"
                        } else {
                            sh """
                                kubectl apply -k k8s/dynamic-grid/
                                kubectl wait --for=condition=ready pod -l app=selenium-grid -n ${env.GRID_NAMESPACE} --timeout=180s
                            """
                            env.GRID_URL = "http://selenium-grid.${env.GRID_NAMESPACE}.svc.cluster.local:4444"
                        }
                    }
                }
            }
        }

        stage('Verify Grid is Up') {
            steps {
                container('python') {
                    sh """
                        python -c "
import requests, time, sys
url = '${env.GRID_URL}/status'
for i in range(30):
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200 and resp.json().get('value', {}).get('ready', False):
            print('Selenium Grid is ready!'); sys.exit(0)
    except: pass
    time.sleep(5)
sys.exit(1)
"
                    """
                }
            }
        }

        stage('Run Tests in Parallel') {
            steps {
                container('python') {
                    sh """
                        mkdir -p ${REPORTS_DIR}/screenshots
                        export GRID_URL="${env.GRID_URL}"
                        export BROWSER="${params.BROWSER}"
                        export HEADLESS=true
                        python -m pytest -n ${params.PARALLEL_WORKERS} --html=${REPORTS_DIR}/report.html --self-contained-html --junitxml=${REPORTS_DIR}/junit-report.xml -v --tb=short 2>&1 | tee ${REPORTS_DIR}/test-output.log
                    """
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            junit testResults: 'reports/junit-report.xml', allowEmptyResults: true
            publishHTML(target: [allowMissing: true, alwaysLinkToLastBuild: true, keepAll: true, reportDir: 'reports', reportFiles: 'report.html', reportName: 'Test Results Report'])
            container('kubectl') {
                sh "kubectl delete namespace ${env.GRID_NAMESPACE} --ignore-not-found=true --timeout=60s || true"
            }
        }
    }
}
