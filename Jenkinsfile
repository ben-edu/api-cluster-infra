pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        REGISTRY = "harbor.proxbenovh.cloud"
        PROJECT = "devops-project-harbor"
        BACKEND_IMAGE = "${REGISTRY}/${PROJECT}/fastapi-backend"
        FRONTEND_IMAGE = "${REGISTRY}/${PROJECT}/fastapi-frontend"

        RENDERED_MANIFEST = "/tmp/fastapi-rendered-${BUILD_NUMBER}.yaml"
    }

    stages {
        stage('Checkout info') {
            steps {
                sh '''
                    echo "=== current directory ==="
                    pwd

                    echo "=== branch name ==="
                    echo "${BRANCH_NAME}"

                    echo "=== git commit ==="
                    git rev-parse --short HEAD

                    echo "=== git commit message ==="
                    git log -1 --pretty=%B
                '''
            }
        }

        stage('Skip CI for Jenkins sync commits') {
            steps {
                script {
                    env.LAST_COMMIT_MESSAGE = sh(
                        script: 'git log -1 --pretty=%B',
                        returnStdout: true
                    ).trim()

                    if (env.LAST_COMMIT_MESSAGE.contains('[skip ci]')) {
                        currentBuild.description = 'Skipped: Jenkins sync commit'
                        env.SKIP_PIPELINE = 'true'
                    } else {
                        env.SKIP_PIPELINE = 'false'
                    }
                }

                echo "SKIP_PIPELINE=${env.SKIP_PIPELINE}"
            }
        }

        stage('Resolve deployment target') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                script {
                    echo "Detected branch: ${env.BRANCH_NAME}"

                    if (env.BRANCH_NAME == 'main') {
                        env.DEPLOY_ENV = 'prod'
                        env.KUSTOMIZE_OVERLAY = 'kubernetes/fastapi-platform/overlays/prod'
                        env.K8S_NAMESPACE = 'fastapi-platform'
                        env.DEPLOY_ENABLED = 'true'
                        env.FRONTEND_URL = 'https://fastapi.soria-academie.fr/'
                        env.BACKEND_HEALTH_URL = 'https://api-fastapi.soria-academie.fr/api/v1/utils/health-check/'
                    } else if (env.BRANCH_NAME == 'dev') {
                        env.DEPLOY_ENV = 'dev'
                        env.KUSTOMIZE_OVERLAY = 'kubernetes/fastapi-platform/overlays/dev'
                        env.K8S_NAMESPACE = 'fastapi-platform-dev'
                        env.DEPLOY_ENABLED = 'true'
                        env.FRONTEND_URL = 'https://dev-fastapi.soria-academie.fr/'
                        env.BACKEND_HEALTH_URL = 'https://api-dev-fastapi.soria-academie.fr/api/v1/utils/health-check/'
                    } else {
                        env.DEPLOY_ENV = 'none'
                        env.KUSTOMIZE_OVERLAY = ''
                        env.K8S_NAMESPACE = ''
                        env.DEPLOY_ENABLED = 'false'
                        env.FRONTEND_URL = ''
                        env.BACKEND_HEALTH_URL = ''
                    }
                }

                echo "DEPLOY_ENV=${env.DEPLOY_ENV}"
                echo "KUSTOMIZE_OVERLAY=${env.KUSTOMIZE_OVERLAY}"
                echo "K8S_NAMESPACE=${env.K8S_NAMESPACE}"
                echo "DEPLOY_ENABLED=${env.DEPLOY_ENABLED}"
                echo "FRONTEND_URL=${env.FRONTEND_URL}"
                echo "BACKEND_HEALTH_URL=${env.BACKEND_HEALTH_URL}"
            }
        }

        stage('Compute SHA') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                script {
                    env.GIT_SHA = sh(
                        script: 'git rev-parse --short HEAD',
                        returnStdout: true
                    ).trim()
                }
                echo "Using SHA tag: ${env.GIT_SHA}"
            }
        }

        stage('Preflight checks') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                sh '''
                    echo "=== kubectl path ==="
                    which kubectl


                    echo "=== kubectl client version ==="
                    kubectl version --client

                    if [ "${DEPLOY_ENABLED}" = "true" ]; then


                      echo "=== overlay render check ==="
                      kubectl kustomize "${KUSTOMIZE_OVERLAY}" >/dev/null
                    else
                      echo "No GitOps manifest publication planned for branch ${BRANCH_NAME}"
                    fi
                '''
            }
        }

        stage('Build backend image') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                sh '''
                    docker build \
                      -t ${BACKEND_IMAGE}:${GIT_SHA} \
                      -f applications/fastapi-platform/backend/Dockerfile \
                      applications/fastapi-platform
                '''
            }
        }

        stage('Push backend image') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                sh '''
                    docker push ${BACKEND_IMAGE}:${GIT_SHA}
                '''
            }
        }

        stage('Build frontend image') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                sh '''
                    docker build \
                      -t ${FRONTEND_IMAGE}:${GIT_SHA} \
                      -f applications/fastapi-platform/frontend/Dockerfile \
                      applications/fastapi-platform
                '''
            }
        }

        stage('Push frontend image') {
            when {
                expression { env.SKIP_PIPELINE != 'true' }
            }
            steps {
                sh '''
                    docker push ${FRONTEND_IMAGE}:${GIT_SHA}
                '''
            }
        }

        stage('Update Kustomize tags') {
            when {
                expression { env.SKIP_PIPELINE != 'true' && env.DEPLOY_ENABLED == 'true' }
            }
            steps {
                sh '''
                    sed -i "s|newTag: .*|newTag: ${GIT_SHA}|g" "${KUSTOMIZE_OVERLAY}/kustomization.yaml"

                    echo "=== overlay after tag update ==="
                    sed -n '1,160p' "${KUSTOMIZE_OVERLAY}/kustomization.yaml"
                '''
            }
        }

        stage('Validate rendered images') {
            when {
                expression { env.SKIP_PIPELINE != 'true' && env.DEPLOY_ENABLED == 'true' }
            }
            steps {
                sh '''
                    kubectl kustomize "${KUSTOMIZE_OVERLAY}" > "${RENDERED_MANIFEST}"

                    echo "=== rendered image lines ==="
                    sed -n '/image:/p' "${RENDERED_MANIFEST}"

                    echo "=== validate backend image uses SHA ==="
                    grep -q "${BACKEND_IMAGE}:${GIT_SHA}" "${RENDERED_MANIFEST}"

                    echo "=== validate frontend image uses SHA ==="
                    grep -q "${FRONTEND_IMAGE}:${GIT_SHA}" "${RENDERED_MANIFEST}"

                    echo "=== validate no latest tag remains ==="
                    if grep -E 'image: .*:latest' "${RENDERED_MANIFEST}" >/dev/null; then
                      echo "ERROR: rendered manifest still contains :latest"
                      exit 1
                    fi
                '''
            }
        }

        stage('Publish desired image tags to Git') {
            when {
                expression { env.SKIP_PIPELINE != 'true' && env.DEPLOY_ENABLED == 'true' }
            }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'github-ben-edu-fgpat',
                    usernameVariable: 'GIT_USERNAME',
                    passwordVariable: 'GIT_PASSWORD'
                )]) {
                    sh '''
                        git config user.name "Jenkins"
                        git config user.email "jenkins@local"

                        echo "=== git status before sync ==="
                        git status --short || true

                        echo "=== current branch before checkout ==="
                        git branch --show-current || true

                        echo "=== checkout real branch from detached HEAD ==="
                        set +x
                        export GIT_ASKPASS="$(mktemp)"
                        trap 'rm -f "$GIT_ASKPASS"' EXIT
                        cat > "$GIT_ASKPASS" <<'ASKPASS'
#!/bin/sh
case "$1" in
  *Username*) echo "$GIT_USERNAME" ;;
  *Password*) echo "$GIT_PASSWORD" ;;
esac
ASKPASS
                        chmod 700 "$GIT_ASKPASS"
                        export GIT_TERMINAL_PROMPT=0
                        git remote set-url origin https://github.com/ben-edu/api-cluster-infra.git
                        BUILD_COMMIT="$(git rev-parse HEAD)"
                        git fetch origin "${BRANCH_NAME}"
                        if [ "$(git rev-parse FETCH_HEAD)" != "$BUILD_COMMIT" ]; then
                          echo "Branch advanced during build; newer pipeline must publish its own images."
                          exit 1
                        fi
                        git checkout -B "${BRANCH_NAME}" "origin/${BRANCH_NAME}"

                        sed -i "s|newTag: .*|newTag: ${GIT_SHA}|g" "${KUSTOMIZE_OVERLAY}/kustomization.yaml"

                        git add "${KUSTOMIZE_OVERLAY}/kustomization.yaml"

                        if git diff --cached --quiet; then
                          echo "No Git sync needed."
                        else
                          git commit -m "ci: sync ${DEPLOY_ENV} image tag to ${GIT_SHA} [skip ci]"
                          git push origin "HEAD:${BRANCH_NAME}"
                        fi
                    '''
                }
            }
        }
    }

    post {
        success {
            script {
                if (env.SKIP_PIPELINE == 'true') {
                    echo "Pipeline skipped for Jenkins sync commit."
                } else {
                    echo "Backend image pushed: ${BACKEND_IMAGE}:${GIT_SHA}"
                    echo "Frontend image pushed: ${FRONTEND_IMAGE}:${GIT_SHA}"

                    if (env.DEPLOY_ENABLED == 'true') {
                        echo "Desired image tags published to Git for ${env.DEPLOY_ENV} (${env.K8S_NAMESPACE}); Argo CD owns deployment. Runtime health not verified by Jenkins."
                    } else {
                        echo "Build succeeded. No deployment performed for branch ${env.BRANCH_NAME}."
                    }
                }
            }
        }
        failure {
            echo "Pipeline failed."
        }
        always {
            sh '''
                rm -f "${RENDERED_MANIFEST}" || true
            '''
        }
    }
}
