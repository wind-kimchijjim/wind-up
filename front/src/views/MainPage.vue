<template>
  <div class="main-page">
    <header class="main-header">
      <img src="@/assets/SignUp_Login/ham.png" alt="Main Header" class="header-image" />
      <h1>완벽한 와인을 추천받으세요</h1>
      <p>AI 소믈리에와 함께 대화하며 당신에게 꼭 맞는 와인을 만나보세요.</p>
    </header>
    <section class="search-section">
      <div class="search-container">
        <input type="text" placeholder="ex) 오늘 저녁 파스타에 어울리는 와인 추천해줘" class="search-input" />
        <button class="search-button">
          <img src="@/assets/screens/mag_big.png" alt="Search" class="search-icon" />
        </button>
      </div>
    </section>
    <section class="tags-section">
      <button class="tag"># 오늘 저녁에 마실 와인 추천해줘</button>
      <button class="tag"># 만찬용 와인 추천해줘</button>
      <button class="tag"># 데이트할 때 좋은 와인 추천해줘</button>
    </section>
  </div>
</template>

<script>
export default {
  name: "MainPage",
};
</script>

<style scoped>

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  background-color: #f8f1e4;
  border-bottom: 1px solid #ccc;
}

.logo-image {
  height: 40px;
}

.nav-links {
  list-style: none;
  display: flex;
  gap: 20px;
}

.nav-links li {
  display: inline;
}

.nav-links a {
  text-decoration: none;
  color: #6c757d;
  font-size: 18px;
  font-weight: bold;
}

.nav-links a:hover {
  text-decoration: underline;
}

.main-page {
  background-color: #f8f1e4; /* 바디 대신 여기 */
  min-height: 100vh;         /* 화면 전체 채우기 */
  text-align: center;
}

.main-header {
  background-color: #f8f1e4;
  padding: 40px 20px;
}

.header-image {
  width: 200px;
  margin-bottom: 20px;
}

.search-section {
  margin: 20px 0;
}

.search-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
}

.search-input {
  width: 400px;
  padding: 15px;
  border: 2px solid #ccc;
  border-radius: 30px;
  font-size: 16px;
}

.search-button {
  background-color: #6c757d;
  border: none;
  border-radius: 50%;
  width: 50px;
  height: 50px;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
}

.search-icon {
  width: 20px;
  height: 20px;
}

.tags-section {
  margin-top: 20px;
}

.tag {
  margin: 5px;
  padding: 10px 20px;
  background-color: #e9ecef;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  cursor: pointer;
}
</style>