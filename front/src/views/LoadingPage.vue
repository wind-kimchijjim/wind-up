<template>
  <div class="loading-page">
    <h1>존 만의 와인바로 가는 중 <span class="loading-icon">✨</span></h1>
    <h2>저 존햄이 무사히 건널 수 있게 기다려주세요</h2>
    <img
      ref="loadingGif"
      :key="gifKey"
      src="@/assets/로딩 페이지/줄타는_존햄ing.gif"
      alt="로딩 존햄"
      class="loading-hamster"
      @load="onGifLoad"
    />
  </div>
</template>

<script>
export default {
  name: "LoadingPage",
  data() {
    return {
      gifKey: Date.now(),
      gifDuration: 2.1, // gif 시간을 2.1초로 설정
      gifTimeout: null
    };
  },
  methods: {
    onGifLoad() {
      // gif가 로드되면 2.1초 후 이동
      if (this.gifTimeout) clearTimeout(this.gifTimeout);
      
      this.gifTimeout = setTimeout(() => {
        // 쿼리 파라미터가 있으면 챗봇 페이지로 전달
        const message = this.$route.query.message;
        if (message) {
          this.$router.replace({ name: 'ChatBot', query: { message } });
        } else {
          this.$router.replace({ name: 'ChatBot' });
        }
      }, this.gifDuration * 1000);
    }
  },
  beforeRouteEnter(to, from, next) {
    next(vm => {
      vm.gifKey = Date.now();
    });
  },
  beforeRouteUpdate(to, from, next) {
    this.gifKey = Date.now();
    next();
  },
  mounted() {
    // 페이지가 마운트될 때 gifKey를 강제로 갱신해 항상 처음부터 재생
    this.gifKey = Date.now();
    // nextTick으로 강제 리렌더링(혹시 vue가 캐싱할 경우 대비)
    this.$nextTick(() => {
      this.gifKey = Date.now();
    });
  },
  beforeUnmount() {
    if (this.gifTimeout) clearTimeout(this.gifTimeout);
  }
};
</script>

<style scoped>
.loading-page {
  min-height: 100vh;
  width: 100vw;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: radial-gradient(ellipse at center, #f8f1e4 60%, #fbe9c6 100%);
  font-family: 'Cafe24Classictype', sans-serif;
}
.loading-page h1 {
  font-size: 2.6rem;
  font-weight: bold;
  color: #3E3C39;
  margin-bottom: 16px;
  margin-top: 85px; /* 기존보다 40px 아래로 내림 */
  text-align: center;
}
.loading-page h2 {
  font-size: 2.5rem;
  color: #3E3C39;
  margin-bottom: 32px;
  margin-top: 16px; /* 기존보다 16px 아래로 내림 */
  text-align: center;
}
.loading-hamster {
  width: 1000px;
  margin-top: -60px; /* 기존보다 50px 아래로 내림 */
}
.loading-icon {
  font-size: 1.5rem;
  vertical-align: middle;
}
</style>
