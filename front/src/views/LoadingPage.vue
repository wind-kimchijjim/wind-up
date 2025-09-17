<template>
  <div class="loading-page">
    <h1>존 만의 와인바로 가는 중 <span class="loading-icon">✨</span></h1>
    <h2>저 존햄이 무사히 건널 수 있게 기다려주세요</h2>
    <img :key="gifKey" src="@/assets/로딩 페이지/줄타는_존햄ing.gif" alt="로딩 존햄" class="loading-hamster" />
  </div>
</template>

<script>
export default {
  name: "LoadingPage",
  data() {
    return {
      gifKey: Date.now()
    };
  },
  beforeRouteEnter(to, from, next) {
    next(vm => {
      vm.gifKey = Date.now();
    });
  },
  beforeRouteUpdate(to, from, next) {
    this.gifKey = Date.now();
    next();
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
  margin-top: 0;
  text-align: center;
}
.loading-page h2 {
  font-size: 2.5rem;
  color: #3E3C39;
  margin-bottom: 32px;
  margin-top: 0;
  text-align: center;
}
.loading-hamster {
  width: 1000px;
  margin-top: -110px;
}
.loading-icon {
  font-size: 1.5rem;
  vertical-align: middle;
}
</style>
