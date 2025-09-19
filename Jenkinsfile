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
    stage('Checkout') {
      steps {
        checkout scm
        sh 'echo "Branch: $(git rev-parse --abbrev-ref HEAD), Commit: $(git rev-parse --short HEAD)"'
      }
    }

    stage('Build with Docker Compose') {
      when { anyOf { branch 'master'; branch 'develop' } }
      steps {
        dir("${INFRA_DIR}") {
          sh 'docker compose build'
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
    success { echo '성공' }
    failure { echo '실패 - Jenkins 콘솔 로그 확인' }
  }
}
