<template>
  <div class="mypage">
    <!-- 왼쪽 프로필 영역 -->
    <aside class="profile">
      <div class="avatar">
        <img src="https://via.placeholder.com/100" alt="profile" />
      </div>
      <h2 class="nickname">김치찜맛 와인</h2>
      <p class="email">ssafy1234@gmail.com</p>
      <div class="stats">
        <p>관심 와인 수 <span>28</span></p>
        <p>작성 리뷰 수 <span>12</span></p>
      </div>
    </aside>

    <!-- 오른쪽 메인 영역 -->
    <main class="content">
      <h2 class="welcome">반갑습니다,<br />김치찜맛 와인님!</h2>

      <!-- 관심 와인 영역 -->
      <section class="favorite">
        <h3>내 관심 와인</h3>
        <div class="wine-list">
          <div v-for="(wine, index) in wines" :key="index" class="wine-card">
            <img :src="wine.img" alt="wine" />
            <p class="wine-name">{{ wine.name }}</p>
            <p class="wine-info">{{ wine.type }} | ★ {{ wine.rating }}</p>
            <p class="wine-price">{{ wine.price }}</p>
          </div>
        </div>
      </section>

      <!-- 내가 작성한 리뷰 영역 -->
      <section class="reviews">
        <h3>내가 작성한 리뷰</h3>
        <div class="review-box">리뷰 영역 (추후 데이터 바인딩)</div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref } from "vue";

const wines = ref([
  { name: "와인A", type: "레드", rating: 4.3, price: "₩32,000", img: "https://via.placeholder.com/80" },
  { name: "와인B", type: "디저트", rating: 4.1, price: "₩32,000", img: "https://via.placeholder.com/80" },
  { name: "와인C", type: "스파클링", rating: 4.7, price: "₩32,000", img: "https://via.placeholder.com/80" },
  { name: "와인D", type: "스파클링", rating: 4.7, price: "₩32,000", img: "https://via.placeholder.com/80" },
]);
</script>

<style scoped>
.mypage {
  display: flex;
  min-height: 100vh;
  font-family: 'Noto Sans KR', sans-serif;
}

/* 왼쪽 프로필 */
.profile {
  width: 280px;
  background: #3a1d1d;
  color: white;
  padding: 2rem 1rem;
  text-align: center;
}
.profile .avatar img {
  border-radius: 50%;
  width: 120px;
  height: 120px;
}
.profile .nickname {
  margin-top: 1rem;
  font-size: 1.2rem;
}
.profile .email {
  font-size: 0.9rem;
  margin-bottom: 1.5rem;
  color: #ddd;
}
.stats p {
  margin: 0.5rem 0;
  font-size: 0.95rem;
}
.stats span {
  font-weight: bold;
  margin-left: 0.5rem;
}

/* 오른쪽 메인 */
.content {
  flex: 1;
  background: #f8f5ef;
  padding: 2rem;
}
.welcome {
  font-size: 1.6rem;
  margin-bottom: 2rem;
}
.favorite {
  margin-bottom: 2rem;
}
.wine-list {
  display: flex;
  gap: 1rem;
  overflow-x: auto;
}
.wine-card {
  flex: 0 0 auto;
  background: white;
  border-radius: 10px;
  padding: 1rem;
  text-align: center;
  box-shadow: 0 2px 6px rgba(0,0,0,0.1);
}
.wine-card img {
  width: 60px;
  margin-bottom: 0.5rem;
}
.wine-name {
  font-weight: bold;
}
.wine-info {
  font-size: 0.9rem;
  color: #666;
}
.wine-price {
  margin-top: 0.5rem;
  font-weight: bold;
  color: #333;
}
.reviews .review-box {
  background: white;
  border-radius: 10px;
  padding: 1.5rem;
  text-align: center;
  color: #aaa;
}
</style>
