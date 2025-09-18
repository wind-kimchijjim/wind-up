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
      gifDuration: 2.7, // gif 한 바퀴 도는 시간(초) - 필요시 조정
      gifTimeout: null
    };
  },
  methods: {
    onGifLoad() {
      // gif가 로드되면 duration 후 이동 (gif의 실제 duration을 측정)
      if (this.gifTimeout) clearTimeout(this.gifTimeout);
      const img = this.$refs.loadingGif;
      let duration = this.gifDuration;
      // gif의 loopCount와 duration을 추정 (브라우저에서 정확히 알 수 없으나, 대략적으로 naturalWidth/height로 체크)
      // 혹시 duration을 props 등으로 전달받을 수도 있음
      // fallback: 3초로 설정
      if (img && img.naturalWidth > 0) {
        // duration을 props로 전달받거나, 필요시 더 정확히 조정 가능
        duration = 3.5;
      }
      this.gifTimeout = setTimeout(() => {
        this.$router.replace({ name: 'ChatBot' });
      }, duration * 1000);
    }
  },
  beforeRouteEnter(to, from, next) {
    next(vm => {
      vm.gifKey = Date.now();
      // gifKey가 바뀌면 <img :key>가 바뀌어 항상 새로 렌더링됨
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
