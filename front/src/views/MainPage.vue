<template>
  <div class="main-page">
    <div class="main-center-col">
      <div class="main-header-row">
        <div class="main-header-image-col">
          <img src="@/assets/메인페이지/john_ham.png" alt="Main Header" class="header-image" />
        </div>
        <div class="main-header-text-col">
          <h1>완벽한 와인을 추천받으세요</h1>
          <p>AI 소믈리에 존 햄과 함께 대화하면서 당신에게 꼭 맞는 와인을 만나보세요.</p>
        </div>
      </div>
      <section class="search-section">
        <div class="search-container">
          <div class="search-input-wrapper">
            <textarea placeholder="ex) 오늘 저녁 파스타에 어울리는 와인 추천해줘" class="search-input"></textarea>
            <button class="search-icon-btn" @click="onSearchClick">
              <img src="@/assets/메인페이지/새로운_돋보기.png" alt="Search" class="search-icon-inside" />
            </button>
          </div>
        </div>
      </section>
      <section class="tags-section">
        <button class="tag" @click="goToLoading"># 오늘 저녁에 마실 와인 추천해줘</button>
        <button class="tag" @click="goToLoading"># 만찬용 와인 추천해줘</button>
        <button class="tag" @click="goToLoading"># 데이트할 때 좋은 와인 추천해줘</button>
      </section>
    </div>
  </div>
</template>

<script>
export default {
  name: "MainPage",
  methods: {
    onSearchClick() {
      this.$router.push('/loading');
    },
    goToLoading() {
      this.$router.push('/loading');
    }
  }
};
</script>

<style scoped>
@font-face {
  font-family: 'Cafe24Classictype';
  src: url('@/assets/fonts/Cafe24Classictype-v1.1.woff') format('woff');
  font-weight: normal;
  font-style: normal;
}

body {
  margin: 0;
}

.main-page {
  background: radial-gradient(ellipse at center, #f8f1e4 60%, #fbe9c6 100%);
  min-height: 100vh;
  width: 100vw;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-family: 'Cafe24Classictype', sans-serif;
}

.main-center-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
  min-height: 100vh;
  margin-top: -70px;
}

.main-header-row {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  justify-content: center;
  position: relative;
  width: 100%;
  margin-bottom: -10px;
  min-height: 220px;
  max-width: 1100px;
}

.main-header-image-col {
  position: relative;
  z-index: 2;
  min-width: 220px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  margin-left: -120px;
}

.header-image {
  width: 220px;
  height: auto;
  margin-left: 80px;
  margin-bottom: 0;
  filter: drop-shadow(0 8px 32px rgba(0, 0, 0, 0.08));
}

.main-header-text-col {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: flex-end;
  margin-left: -30px;
  margin-top: 90px;
  z-index: 1;
}

.main-header-text-col h1 {
  font-size: 3rem;
  font-weight: bold;
  margin-bottom: 10px;
  margin-top: 0;
  letter-spacing: -2px;
  color: #3E3C39;
}

.main-header-text-col p {
  font-size: 1.3rem;
  color: #3E3C39;
  margin-top: 5px;
}

.search-section {
  margin: 0 0 18px 0;
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
}

.search-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  width: 100%;
  max-width: 1100px;
}

.search-input-wrapper {
  position: relative;
  width: 940px; /* 기존보다 좁게 */
  display: flex;
  align-items: center;
}

.search-input {
  width: 100%;
  height: 100px;
  min-height: 100px;
  max-height: 200px;
  padding: 15px 80px 15px 15px;
  border: 2px solid #ccc;
  border-radius: 100px;
  font-size: 16px;
  box-sizing: border-box;
  font-family: 'Cafe24Classictype', sans-serif;
  white-space: pre-line;
  word-break: break-all;
  overflow-wrap: break-word;
  resize: none;
  line-height: 1.5;
  outline: none;
  text-align: left;
  vertical-align: top;
}

.search-input::placeholder {
  position: absolute;
  top: 50%;
  left: 15px;
  transform: translateY(-50%);
  font-family: 'Cafe24Classictype', sans-serif;
  color: #888;
  font-size: 16px;
  pointer-events: none;
}

.search-icon-btn {
  background: none;
  border: none;
  padding: 0;
  position: absolute;
  right: 25px;
  top: 50%;
  transform: translateY(-50%);
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 2;
}

.search-icon-inside {
  width: 28px;
  height: 28px;
  pointer-events: none;
  font-family: 'Cafe24Classictype', sans-serif;
}

.tags-section {
  margin-top: -10px;
  width: 100%;
  display: flex;
  justify-content: center;
  align-items: center;
  flex-wrap: wrap;
  max-width: 1100px;
}

.tag {
  margin: 5px 8px 0 0;
  padding: 10px 20px;
  background-color: rgba(230, 231, 231, 0.5);
  border: none;
  border-radius: 20px;
  font-size: 17px;
  cursor: pointer;
  font-family: 'Cafe24Classictype', sans-serif;
}

@media (max-width: 900px) {
  .main-header-row {
    flex-direction: column;
    align-items: center;
    min-height: unset;
    margin-bottom: 20px;
  }
  .main-header-image-col {
    align-items: center;
    margin-bottom: 0;
  }
  .main-header-text-col {
    align-items: center;
    margin-left: 0;
    margin-top: 10px;
  }
  .main-header-text-col h1 {
    font-size: 2rem;
    text-align: center;
  }
  .main-header-text-col p {
    text-align: center;
  }
  .search-container {
    justify-content: center;
  }
  .tags-section {
    justify-content: center;
  }
}
</style>