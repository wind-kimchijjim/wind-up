# 🍷wind up(와인드업)
> **2025.08.18 ~ 2025.09.26 (6주)**

## 프로젝트 소개
<p>
  <img src="./docs/assets/john_ham.png" alt="존햄">
</p>
“와인을 고르기 망설이시나요?
저 존햄이 감히 말씀드리건대, 이제는 취향을 헤매실 필요가 없습니다.

와인 빅데이터와 사용자 취향 데이터를 반영한 AI 추천 알고리즘, 그리고 맥락·예산·분위기까지 읽어내는 LLM 챗봇.
이 둘이 만나, 마치 개인 소믈리에처럼 당신의 순간에 꼭 맞는 와인을 추천해 드립니다.

저 존햄도 이만한 소믈리에는 본 적이 없지요.”

## 팀원 소개

<!-- 깃허브 링크 있으면 추가 -->

| 이름                                    | 역할                     |
| --------------------------------------- | ------------------------ |
| [양정은]()                              | PM & AI                   |
| [김가현]()                              | Frontend                  |
| [김민지]()                              | Backend & Infra           |
| [박신영]()                              | Backend & AI              |
| [이유니]()                              | Frontend                  |
| [조창현]()                              | Frontend                  |

## 주요 기능

1. 사용자 입력 기반 **자연어 이해 & 키워드 추출**
2. 와인 빅데이터 기반 **AI 추천 알고리즘**
3. 맥락·예산·분위기까지 반영한 **맞춤형 추천 제공**
4. LLM **챗봇 대화 인터페이스**
5. **유사 와인 및 인기 와인 추천**
6. 사용자 선호 데이터 학습 및 **개인화 강화**
7. 관심 와인 기반 **맞춤형 추천**

## 기술 스택

| 구분 | 기술 |
|-------------------|---------------------------------------------------------------------------------------------------------|
| **Backend**       | ![Java](https://img.shields.io/badge/Java-007396?style=for-the-badge&logo=openjdk&logoColor=white) ![Spring Boot](https://img.shields.io/badge/Spring%20Boot-6DB33F?style=for-the-badge&logo=springboot&logoColor=white) ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white) |
| **Frontend**      | ![Vue.js](https://img.shields.io/badge/Vue.js-4FC08D?style=for-the-badge&logo=vue.js&logoColor=white) ![SCSS](https://img.shields.io/badge/SCSS-CC6699?style=for-the-badge&logo=sass&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black) ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white) |
| **Infra**         | ![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white) ![Docker Compose](https://img.shields.io/badge/Docker%20Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white) ![NGINX](https://img.shields.io/badge/NGINX-009639?style=for-the-badge&logo=nginx&logoColor=white) ![Jenkins](https://img.shields.io/badge/Jenkins-D24939?style=for-the-badge&logo=jenkins&logoColor=white) ![AWS EC2](https://img.shields.io/badge/AWS%20EC2-FF9900?style=for-the-badge&logo=amazon-ec2&logoColor=white) ![AWS S3](https://img.shields.io/badge/AWS%20S3-569A31?style=for-the-badge&logo=amazon-s3&logoColor=white) |
| **Collaboration** | ![Git(Gitlab)](https://img.shields.io/badge/GitLab-FCA121?style=for-the-badge&logo=gitlab&logoColor=white) ![Jira](https://img.shields.io/badge/Jira-0052CC?style=for-the-badge&logo=jira&logoColor=white) ![Notion](https://img.shields.io/badge/Notion-000000?style=for-the-badge&logo=notion&logoColor=white) ![Mattermost](https://img.shields.io/badge/Mattermost-0058CC?style=for-the-badge&logo=mattermost&logoColor=white) ![Figma](https://img.shields.io/badge/Figma-F24E1E?style=for-the-badge&logo=figma&logoColor=white) |

## 프로젝트 폴더 구조
### ai-server
<details>
  <summary>ai-server</summary>

```plaintext
ai-server/
└── app/
    ├── artifacts/
    │   └── cbf_e5/
    ├── models/
    ├── routers/
    ├── schemas/
    ├── services/
    │   └── recommenders/
    │       └── jobs/
    ├── data_import.py
    ├── database.py
    ├── export_wines_to_csv.py
    ├── main.py
    ├── processed_wine_data.csv
    ├── wine_neighbors_data_import.py
    ├── wine_neighbors.csv
    └── wines.csv
├── Dockerfile
├── README.md
├── requirements-train.txt
└── requirements.txt
```

</details>

### Backend
<details> <summary>back</summary>

```plaintext
back/
├── gradle/
│   └── wrapper/
├── src/
│   ├── main/
│   │   ├── java/
│   │   │   └── com/
│   │   │       └── project/
│   │   │           └── back/
│   │   │               ├── auth/
│   │   │               │   ├── dto/
│   │   │               │   ├── jwt/
│   │   │               │   ├── oauth/
│   │   │               │   │   ├── client/
│   │   │               │   │   ├── controller/
│   │   │               │   │   ├── handler/
│   │   │               │   │   └── service/
│   │   │               │   ├── principal/
│   │   │               │   └── repository/
│   │   │               ├── chat/
│   │   │               │   ├── controller/
│   │   │               │   ├── dto/
│   │   │               │   │   ├── request/
│   │   │               │   │   └── response/
│   │   │               │   ├── repository/
│   │   │               │   └── service/
│   │   │               ├── common/
│   │   │               │   ├── config/
│   │   │               │   ├── domain/
│   │   │               │   ├── entity/
│   │   │               │   ├── enums/
│   │   │               │   ├── exception/
│   │   │               │   └── handler/
│   │   │               ├── user/
│   │   │               │   ├── controller/
│   │   │               │   ├── dto/
│   │   │               │   ├── repository/
│   │   │               │   └── service/
│   │   │               ├── wine/
│   │   │               │   ├── controller/
│   │   │               │   ├── dto/
│   │   │               │   │   ├── external/
│   │   │               │   │   ├── request/
│   │   │               │   │   └── response/
│   │   │               │   ├── repository/
│   │   │               │   ├── service/
│   │   │               │   └── util/
│   │   │               ├── BackApplication.java
│   │   │               └── ExController.java
│   │   └── resources/
│   └── test/
│       └── java/
│           └── com/
│               └── project/
│                   └── back/
├── build.gradle
├── Dockerfile
├── gradlew
├── gradlew.bat
└── settings.gradle
```

</details>

### Frontend
<details> <summary>front</summary>

```plaintext
front/
├── public/
├── src/
│   ├── assets/
│   │   ├── avatars/
│   │   ├── chat_bot/
│   │   ├── Country/
│   │   ├── detail/
│   │   │   ├── aromas/
│   │   │   └── pairings/
│   │   ├── fonts/
│   │   ├── icons/
│   │   ├── Loading/
│   │   ├── MyPage/
│   │   ├── screens/
│   │   ├── SignUp_Login/
│   │   ├── wine_list/
│   │   ├── 로그인 및 회원가입 페이지/
│   │   ├── 로딩 페이지/
│   │   ├── 마이페이지/
│   │   ├── 메인페이지/
│   │   ├── 와인 목록 페이지/
│   │   └── 추천 챗봇 페이지/
│   ├── components/
│   ├── router/
│   ├── services/
│   ├── stores/
│   ├── styles/
│   ├── utils/
│   ├── views/
│   ├── App.vue
│   └── main.js
├── Dockerfile
├── eslint.config.js
├── index.html
├── jsconfig.json
├── nginx.conf
├── package-lock.json
├── package.json
├── README.md
└── vite.config.js
```

</details>

## 인프라 구조도
![인프라구조도](./docs/assets/wind_up_system_architecture.png)

## 협업 방식
- **Git**
  - Mattermost Webhook 알림 설정 : commit 시 자동으로 알림을 보내 코드 리뷰 진행 및 merge 상태 관리
  - 구현 기능별로 branch 이름 설정

- **Jira**
  - 매주 인당 24 story point 이상을 목표로 스프린트 진행
  - story 당 1/2/4/6/8 story point를 설정하도록 협의

- **Notion**
  - 회의록 및 피드백 내용 공유
  - 프로젝트용 자료 및 산출물 관리

- **회의**
  - 데일리 스크럼을 통해 매일 할 일 공유
  - 파트별로 개발 상황을 공유하며 업무 진행 상황 확인

## 프로젝트 산출물
- [기획서](./docs/와인드업_기획서.pdf)
- [목업](./docs/와인드업_목업.pdf)
- [기능명세서](./docs/와인드업_기능_명세서.pdf)
- [ERD](./docs/와인드업_ERD_최종.png)
- [API명세서](./docs/와인드업_API_명세서.pdf)

## 화면 구성

### 회원가입

- 구글 소셜 로그인 방식으로 회원가입 가능
  ![로그인](./docs/assets/로그인_페이지.png)

### 메인페이지

- 와인 추천을 위한 챗봇을 이용할 수 있는 입력창
 ![메인_챗봇](./docs/assets/메인_챗봇.png)
- 현재 인기있는 와인 목록
  ![메인_인기와인](./docs/assets/메인_인기와인.png)
- 내 관심 와인 데이터 기반 추천
  ![메인_관심와인기반_추천](./docs/assets/메인_관심와인추천.png)

### 챗봇

- 사용자가 입력한 상황, 분위기, 맛 등 정보에서 키워드를 추출해 와인을 추천
- 로그인 시 대화 기록 저장
- 와인에 어울리는 음식 추천 정보 확인
  ![챗봇_와인_음식_추천](./docs/assets/챗봇_와인_음식_추천.gif)

### 와인 목록 페이지

- 와인 종류/가격/맛(당도, 산도, 바디, 타닌)/평점/나라로 필터링 해 와인 검색
- 평점순/가격 낮은순/가격 높은순으로 정렬
- 와인 카드에서 종류/도수/이름/빈티지/가격/나라/평점 확인
  ![와인_목록](./docs/assets/와인_목록.gif)

### 와인 상세 페이지

- 해당 와인에 대한 정보 확인(맛, 향, 음식매칭 정보 등)
- 해당 와인과 유사한 와인 추천
- 리뷰 작성 및 평점 남기기 가능
- 관심 와인 등록 가능
  ![와인_상세](./docs/assets/상세페이지.gif)

### 마이 페이지

- 닉네임, 이메일, 프로필 사진 확인
  ![마이페이지](./docs/assets/마이페이지.png)
- 관심 와인 목록 확인
  ![관심와인](./docs/assets/마이_관심와인.gif)
- 리뷰 작성한 와인 목록 확인
  ![리뷰목록](./docs/assets/마이_리뷰목록.png)