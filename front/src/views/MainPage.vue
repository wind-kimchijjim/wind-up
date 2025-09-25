<template>
  <div class="main-page">
    <transition name="fade-slide" mode="out-in">
      <div v-if="page === 1" key="main1" class="main-center-col">
        <div class="main-header-row">
          <div class="main-header-image-col">
            <img src="@/assets/메인페이지/main_test8.png" alt="Main Header" class="header-image" />
          </div>
          <div class="main-header-text-col">
            <h1>완벽한 <span class="wine-highlight">와인</span>을 추천받으세요</h1>
            <p>AI 소믈리에 존 햄과 함께 대화하면서 당신에게 꼭 맞는 와인을 만나보세요.</p>
          </div>
        </div>
        <div class="main-header-text-col">
          <h1>완벽한 와인을 추천받으세요</h1>
          <p>AI 소믈리에 존 햄과 함께 대화하면서 당신에게 꼭 맞는 와인을 만나보세요.</p>
        </div>
      </div>
      <section class="search-section">
        <div class="search-container">
          <div class="search-input-wrapper">
            <textarea ref="searchInput" v-model="searchText" placeholder="ex) 오늘 저녁 파스타에 어울리는 와인 추천해줘" class="search-input"></textarea>
            <button class="search-icon-btn" @click="onSearchClick">
              <img src="@/assets/메인페이지/새로운_돋보기.png" alt="Search" class="search-icon-inside" />
            </button>
          </div>
        </div>
      </section>
      <section class="tags-section">
        <button class="tag" @click="() => goToLoadingWithMessage('오늘 저녁에 마실 와인 추천해줘')"># 오늘 저녁에 마실 와인 추천해줘</button>
        <button class="tag" @click="() => goToLoadingWithMessage('만찬용 와인 추천해줘')"># 만찬용 와인 추천해줘</button>
        <button class="tag" @click="() => goToLoadingWithMessage('데이트할 때 좋은 와인 추천해줘')"># 데이트할 때 좋은 와인 추천해줘</button>
      </section>
      <div class="mainpage-arrow-down">
        <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="goToPopularWines" />
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: "MainPage",
  data() {
    return {
      searchText: "",
    };
  },
  methods: {
    onSearchClick() {
      if (this.searchText.trim()) {
        this.goToLoadingWithMessage(this.searchText);
      }
    },
    async goToLoadingWithMessage(message) {
      try {
        await this.$router.push({
          name: "ChatBot",
          query: { message: message }
        });
      } catch (error) {
        console.error('챗봇 페이지로 이동 중 오류:', error);
      }
    },
    goToPopularWines() {
      this.$router.push({ name: 'popularWines' });
    }
  },
  mounted() {
    this.$refs.searchInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        this.onSearchClick();
      }
    });
  },
};
</script>

<style scoped src="../styles/MainPage.css"></style>