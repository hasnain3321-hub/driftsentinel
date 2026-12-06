pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 15, unit: 'MINUTES')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Validate') {
            steps {
                sh '''
                    python3 -m py_compile backend/*.py scripts/monitor.py
                    test -s frontend/index.html
                    docker compose config -q
                '''
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t driftsentinel:ci-${BUILD_NUMBER} .'
            }
        }

        stage('Test') {
            steps {
                sh '''
                    set -e
                    NAME="driftsentinel-ci-${BUILD_NUMBER}"
                    trap 'docker rm -f "$NAME" >/dev/null 2>&1 || true' EXIT

                    docker run -d --name "$NAME" \
                      -p 127.0.0.1::8000 \
                      driftsentinel:ci-${BUILD_NUMBER}

                    PORT=$(docker port "$NAME" 8000/tcp | head -1 | cut -d: -f2)

                    for i in $(seq 1 30); do
                        if curl -fsS "http://127.0.0.1:$PORT/api/health"; then
                            break
                        fi
                        sleep 2
                    done

                    bash scripts/smoke-test.sh "http://127.0.0.1:$PORT"
                '''
            }
        }
    }

    post {
        success {
            echo 'DriftSentinel CI validation successful'
        }
        failure {
            echo 'Release validation failed'
        }
    }
}
