pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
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
                    bash -n scripts/release-version.sh
                    bash -n scripts/build-release.sh
                    test -s frontend/index.html
                    docker compose config -q
                '''
            }
        }

        stage('Release Version') {
            steps {
                script {
                    env.RELEASE_VERSION = sh(
                        script: 'bash scripts/release-version.sh',
                        returnStdout: true
                    ).trim()

                    env.RELEASE_IMAGE = "driftsentinel:${env.RELEASE_VERSION}"
                }

                echo "Release: ${env.RELEASE_IMAGE}"
            }
        }

        stage('Build and Test') {
            steps {
                sh 'bash scripts/build-release.sh'
            }
        }

        stage('Release Metadata') {
            steps {
                sh '''
                    mkdir -p release

                    printf '%s\\n' "$RELEASE_VERSION" > release/version.txt

                    printf '%s\\n' "$RELEASE_IMAGE" > release/image.txt

                    git rev-parse HEAD > release/commit.txt

                    docker image inspect "$RELEASE_IMAGE" \
                      --format '{{.Id}}' > release/image-id.txt

                    date -u > release/build-time.txt

                    cat release/*.txt
                '''

                archiveArtifacts(
                    artifacts: 'release/*.txt',
                    fingerprint: true
                )
            }
        }
    }

    post {
        success {
            echo 'DRIFTSENTINEL RELEASE VALIDATION PASSED'
        }

        failure {
            echo 'RELEASE BLOCKED: VALIDATION FAILED'
        }
    }
}
