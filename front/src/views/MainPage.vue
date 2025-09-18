<template>
  <div class="main-page">
    <transition name="fade-slide" mode="out-in">
      <div v-if="page === 1" key="main1" class="main-center-col">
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
        <div class="mainpage-arrow-down">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="page = 2" />
        </div>
      </div>
      <div v-else-if="page === 2" key="main2" class="main-center-col">
        <section class="wine-section">
          <div class="wine-title-row">
            <img src="@/assets/메인페이지/디오니햄.png" alt="디오니햄" class="dioniham-img" />
            <h1 class="wine-section-title">지금 인기있는 와인</h1>
          </div>
          <div class="wine-card-list">
            <div v-for="n in 5" :key="'popular'+n" class="wine-card" @click="goToWineDetail(n)">
              <img src="@/assets/메인페이지/john_ham.png" class="wine-img" />
              <div class="wine-info">
                <div class="wine-type-badge" :class="{red: n===1, blue: n===2, yellow: n>2}">
                  {{ n===1 ? '레드' : n===2 ? '디저트' : '스파클링' }}
                </div>
                <div class="wine-name">와인{{n}}</div>
                <div class="wine-price">₩32,000</div>
                <div class="wine-rating"><span class="star">★</span> {{ n===1 ? '4.3' : n===2 ? '4.1' : '4.7' }}</div>
              </div>
            </div>
          </div>
        </section>
        <div class="mainpage-arrow-down">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="page = 3" />
        </div>
      </div>
      <div v-else-if="page === 3" key="main3" class="main-center-col">
        <section class="wine-section">
          <div class="wine-title-row">
            <img src="@/assets/메인페이지/디오니햄.png" alt="디오니햄" class="dioniham-img" />
            <h1 class="wine-section-title">이 와인도 마음에 쏙 드실 거 같아요!</h1>
          </div>
          <div class="wine-card-list">
            <div v-for="n in 5" :key="'similar'+n" class="wine-card" @click="goToWineDetail(n)">
              <img src="@/assets/메인페이지/john_ham.png" class="wine-img" />
              <div class="wine-info">
                <div class="wine-type-badge" :class="{red: n===1, blue: n===2, yellow: n>2}">
                  {{ n===1 ? '레드' : n===2 ? '디저트' : '스파클링' }}
                </div>
                <div class="wine-name">와인{{n}}</div>
                <div class="wine-price">₩32,000</div>
                <div class="wine-rating"><span class="star">★</span> {{ n===1 ? '4.3' : n===2 ? '4.1' : '4.7' }}</div>
              </div>
            </div>
            <!-- 로그인 안내 오버레이 -->
            <div class="login-overlay" @click="goToLogin">로그인 시 사용가능합니다<br>로그인하러 가기</div>
          </div>
        </section>
        <div class="mainpage-arrow-down">
          <img src="@/assets/메인페이지/arrow_down.png" alt="아래로" @click="page = 1" />
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
import { ref } from 'vue'
export default {
  name: "MainPage",
  setup() {
  const page = ref(1)
    const onSearchClick = function() {
      if (typeof window !== 'undefined' && window.location) {
        window.location.href = '/loading';
      } else if (this && this.$router) {
        this.$router.push('/loading');
      }
    }
    const goToLoading = function() {
      if (typeof window !== 'undefined' && window.location) {
        window.location.href = '/loading';
      } else if (this && this.$router) {
        this.$router.push('/loading');
      }
    }
    const goToLogin = function() {
      if (typeof window !== 'undefined' && window.location) {
        window.location.href = '/login';
      } else if (this && this.$router) {
        this.$router.push('/login');
      }
    }
    const goToWineDetail = function(n) {
      // 실제로는 wine id 등으로 이동해야 함. 예시로 /wine/ + n
      if (typeof window !== 'undefined' && window.location) {
        window.location.href = `/wine/${n}`;
      } else if (this && this.$router) {
        this.$router.push(`/wine/${n}`);
      }
    }
    return { page, onSearchClick, goToLoading, goToLogin, goToWineDetail }
  }
};
</script>

<style scoped src="../styles/MainPage.css"></style>