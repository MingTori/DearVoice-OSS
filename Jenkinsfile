// 빌드한 이미지를 다음 단계에서 다시 쓰려고 밖에 선언
def frontendImage
def backendImage

pipeline {
  agent any

  environment {
    // 개인 Docker Hub 계정 (Jenkins Credentials 에 같은 ID 로 아이디/토큰 등록)
    DOCKERHUB_USER = 'minsolkim10'
    DOCKERHUB_CREDENTIALS = 'dockerhub'
    // 배포할 클러스터의 kubeconfig (Jenkins Credentials 에 Secret file 로 등록)
    KUBECONFIG_CREDENTIALS = 'kubeconfig'
    K8S_NAMESPACE = 'dearvoice'
    FRONTEND_IMAGE = "${DOCKERHUB_USER}/dearvoice-frontend"
    BACKEND_IMAGE = "${DOCKERHUB_USER}/dearvoice-backend"
  }

  options {
    disableConcurrentBuilds()
    buildDiscarder(logRotator(numToKeepStr: '20'))
  }

  stages {
    stage('Prepare') {
      steps {
        script {
          // 브랜치마다 빌드 번호가 겹쳐서 커밋 해시를 같이 붙임
          env.SHORT_COMMIT = sh(script: 'git rev-parse --short=7 HEAD', returnStdout: true).trim()
          env.IMAGE_TAG = "${env.BUILD_NUMBER}-${env.SHORT_COMMIT}"
        }
        echo "Branch: ${env.BRANCH_NAME}, Image tag: ${env.IMAGE_TAG}"
      }
    }

    stage('Build frontend image') {
      // npm ci · vite build 가 Dockerfile 안에서 돌기 때문에 이미지가 만들어지면 빌드 확인 완료
      steps {
        script {
          frontendImage = docker.build("${FRONTEND_IMAGE}:${IMAGE_TAG}", './frontend/dearvoice')
        }
      }
    }

    stage('Build backend image') {
      steps {
        script {
          backendImage = docker.build("${BACKEND_IMAGE}:${IMAGE_TAG}", './backend')
        }
      }
    }

    stage('Test backend') {
      // 배포될 이미지 안에서 그대로 테스트 (MySQL · Redis 없이 SQLite 로)
      steps {
        script {
          backendImage.inside {
            dir('backend') {
              sh 'python manage.py check --settings=config.settings_test'
              sh 'python manage.py test --settings=config.settings_test'
            }
          }
        }
      }
    }

    stage('Push images') {
      // PR 은 빌드 · 테스트만 하고 merge 된 브랜치만 Docker Hub 에 올림
      when {
        anyOf {
          branch 'main'
          branch 'solo/cicd'
        }
      }
      steps {
        script {
          docker.withRegistry('https://registry.hub.docker.com', DOCKERHUB_CREDENTIALS) {
            frontendImage.push(IMAGE_TAG)
            frontendImage.push('latest')
            backendImage.push(IMAGE_TAG)
            backendImage.push('latest')
          }
        }
      }
    }

    stage('Deploy to Kubernetes') {
      when {
        anyOf {
          branch 'main'
          branch 'solo/cicd'
        }
      }
      steps {
        withCredentials([file(credentialsId: KUBECONFIG_CREDENTIALS, variable: 'KUBECONFIG')]) {
          sh '''
            set -e
            kubectl get nodes

            # latest 대신 이번 빌드 태그로 바꾼 매니페스트를 만든다
            MANIFEST="$(mktemp)"
            trap 'rm -f "$MANIFEST"' EXIT
            kubectl kustomize k8s \
              | sed -e "s|image: ${BACKEND_IMAGE}:latest|image: ${BACKEND_IMAGE}:${IMAGE_TAG}|" \
                    -e "s|image: ${FRONTEND_IMAGE}:latest|image: ${FRONTEND_IMAGE}:${IMAGE_TAG}|" \
              > "$MANIFEST"

            # Secret 이 없으면 backend 가 뜨지 않으므로 먼저 확인
            kubectl -n "$K8S_NAMESPACE" get secret backend-secret mysql-secret

            # 1) 마이그레이션 Job 을 새 이미지로 다시 만들고 끝날 때까지 대기
            kubectl -n "$K8S_NAMESPACE" delete job backend-migrate --ignore-not-found
            kubectl apply -l app=backend-migrate -f "$MANIFEST"
            kubectl -n "$K8S_NAMESPACE" wait --for=condition=complete job/backend-migrate --timeout=300s

            # 2) 나머지 리소스 적용 (Deployment 는 롤링 업데이트)
            kubectl apply -f "$MANIFEST"
            for d in backend frontend celery-worker celery-beat; do
              kubectl -n "$K8S_NAMESPACE" rollout status deployment/$d --timeout=300s
            done
            kubectl -n "$K8S_NAMESPACE" get pods
          '''
        }
      }
    }
  }

  post {
    always {
      // 빌드마다 쌓이는 중간 이미지 정리
      sh 'docker image prune -f'
    }
  }
}
