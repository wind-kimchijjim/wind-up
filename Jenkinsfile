pipeline {
  agent any

  options {
    timestamps()
    ansiColor('xterm')
    disableConcurrentBuilds()
  }

  environment {
    INFRA_DIR = 'infra'
  }

  triggers { pollSCM('H/15 * * * *') }

  stages {
    stage('Check .env') {
      steps {
        withCredentials([file(credentialsId: 'ai-dotenv', variable: 'AI_ENV')]) {
          sh '''
            if grep -q "^GMS_MODEL=" "$AI_ENV"; then
              # 변수 값 추출
              value=$(grep "^GMS_MODEL=" "$AI_ENV" | cut -d '=' -f2-)
              echo "GMS_MODEL 값은: $value"
            else
              echo "GMS_MODEL 변수가 없음"
            fi
          '''
        }
      }
    }

    stage('Checkout') {
      steps {
        checkout scm
        sh 'echo "Branch: $(git rev-parse --abbrev-ref HEAD), Commit: $(git rev-parse --short HEAD)"'
      }
    }

    stage('Prepare .env') {
      steps {
        dir("${INFRA_DIR}") {
          withCredentials([
            file(credentialsId: 'front-dotenv', variable: 'FRONT_ENV'),
            file(credentialsId: 'back-dotenv',  variable: 'BACK_ENV'),
            file(credentialsId: 'ai-dotenv', variable: 'AI_ENV')
          ]) {
            sh '''
              set -eu
              # front/.env
              install -D -m 600 "$FRONT_ENV" ../front/.env
              # back/.env
              install -D -m 600 "$BACK_ENV" ../back/.env
              # ai-server/.env
              install -D -m 600 "$AI_ENV" ../ai-server/.env
            '''
          }
        }
      }
    }

    stage('Build with Docker Compose') {
      when { anyOf { branch 'master'; branch 'develop' } }
      steps {
        dir("${INFRA_DIR}") {
          withCredentials([usernamePassword(
            credentialsId: 'dockerhub-creds',
            usernameVariable: 'DOCKER_USER',
            passwordVariable: 'DOCKER_PASS'
          )]) {
            sh '''
              echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin
              docker compose build
            '''
          }
        }
      }
    }

    stage('Deploy (only master)') {
      when { branch 'master' }
      steps {
        dir("${INFRA_DIR}") {
          sh '''
            docker compose up -d
            docker compose ps
          '''
        }
      }
    }

    stage('Smoke Check (only master)') {
      when { branch 'master' }
      steps {
        sh 'curl -I --max-time 5 https://j13e201.p.ssafy.io/ | head -n 1 || true'
      }
    }
  }

  post {
    always {
      // 보안상 정리(워크스페이스에 남기지 않기)
      sh 'rm -f front/.env back/.env ai-server/.env || true'
    }
    success { echo '성공' }
    failure { echo '실패 - Jenkins 콘솔 로그 확인' }
  }
}