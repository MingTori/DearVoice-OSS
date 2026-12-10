// 빌드한 이미지를 다음 단계에서 다시 쓰려고 밖에 선언
def frontendImage
def backendImage

pipeline {
  agent any

  environment {
    // 개인 Docker Hub 계정 (Jenkins Credentials 에 같은 ID 로 아이디/토큰 등록)
    DOCKERHUB_USER = 'minsolkim10'
    DOCKERHUB_CREDENTIALS = 'dockerhub'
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
  }

  post {
    always {
      // 빌드마다 쌓이는 중간 이미지 정리
      sh 'docker image prune -f'
    }
  }
}
