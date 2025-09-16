<template>
  <div class="mypage">
    <!-- 프로필 영역 -->
    <section class="profile">
      <img :src="user.avatar" alt="avatar" class="avatar" />
      <div class="info">
        <h2>{{ user.name }}</h2>
        <p>{{ user.email }}</p>
      </div>
    </section>

    <!-- 구분선 -->
    <hr />

    <!-- 카드 목록 -->
    <section class="cards">
      <h3>나의 와인 카드</h3>
      <div class="card-list">
        <WineCard
          v-for="c in myCards"
          :key="c.id"
          v-bind="c"
          clickable
          @click="goDetail(c.id)"
        />
      </div>
    </section>
  </div>
</template>

<script setup>
import WineCard from '@/components/WineCard.vue'

const user = {
  name: '김가현',
  email: 'gahyun@example.com',
  avatar: 'https://picsum.photos/100/100'
}

const myCards = [
  { id: 1, type: '레드', name: '알피노', rating: 4.3, price: 32900, image: 'https://picsum.photos/seed/red/480/320' },
  { id: 2, type: '화이트', name: '디아볼로', rating: 4.1, price: 26900, image: 'https://picsum.photos/seed/white/480/320' }
]

function goDetail(id) {
  console.log('go detail:', id)
}
</script>

<style scoped>
/* ====== 기본 레이아웃 ====== */
.mypage {
  min-height: calc(100vh - 64px); /* Navbar 높이 빼고 화면에 꽉 */
  padding: 24px 32px;
  box-sizing: border-box;
  background: var(--ivory, #f8f1e4);
  overflow-x: hidden;
}

/* 프로필 */
.profile {
  display: flex;
  align-items: center;
  gap: 18px;
  margin-bottom: 20px;
}
.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #ddd;
}
.info h2 {
  margin: 0;
  font-size: 20px;
}
.info p {
  margin: 4px 0 0;
  color: #555;
}

/* 카드 섹션 */
.cards {
  margin-top: 20px;
}
.card-list {
  display: flex;
  gap: 18px;
  flex-wrap: wrap;
}
</style>
