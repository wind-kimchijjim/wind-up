<template>
  <article class="wine-card" :class="{ clickable }" @click="onCardClick">
    <img :src="image" alt="" class="thumb" loading="lazy" />

    <div class="meta">
      <div class="pill" :class="pillClass">{{ type }}</div>
      <h4 class="name">{{ name }}</h4>

      <div class="sub">
        <span aria-label="별점">★ {{ displayRating }}</span>
        <span class="price" v-if="displayPrice">₩{{ displayPrice }}</span>
      </div>

      <button
        class="cta"
        type="button"
        @click.stop="emit('detail', id)"
        v-if="showButton"
      >
        상세 보기
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'   // ✅ 누락되면 렌더 실패

const props = defineProps({
  id:         { type: [String, Number], required: true },
  name:       { type: String, required: true },
  type:       { type: String, required: true },  // '레드' | '화이트' | '스파클링' ...
  rating:     { type: Number, default: null },
  price:      { type: Number, default: null },
  image:      { type: String, required: true },
  clickable:  { type: Boolean, default: false },
  showButton: { type: Boolean, default: true },
})

const emit = defineEmits(['detail', 'click'])

const pillClass = computed(() => {
  if (/레드/i.test(props.type)) return 'pill-red'
  if (/화이트/i.test(props.type)) return 'pill-white'
  if (/스파클링/i.test(props.type)) return 'pill-spark'
  return 'pill-default'
})

const displayRating = computed(() =>
  props.rating != null ? props.rating.toFixed(1) : '–'
)
const displayPrice = computed(() =>
  props.price != null ? props.price.toLocaleString() : ''
)

function onCardClick() {
  if (props.clickable) emit('click', props.id)
}
</script>

<style scoped>
.wine-card{
  min-width: 260px;
  background:#fff;
  border:1px solid rgba(60,40,40,.08);
  border-radius:12px;
  box-shadow: 0 2px 6px rgba(0,0,0,.05);
  overflow:hidden;
  transition: transform .12s ease, box-shadow .12s ease;
}
.wine-card.clickable:hover{
  transform: translateY(-2px);
  box-shadow: 0 6px 14px rgba(0,0,0,.08);
  cursor: pointer;
}

.thumb{ width:100%; height:160px; object-fit:cover; display:block; }

.meta{ padding:10px 12px 12px; }
.name{ margin:4px 0 6px; font-size:16px; }
.sub{ display:flex; justify-content:space-between; color:#6b5f58; font-size:12px; }

.pill{
  display:inline-block; padding:2px 8px; border-radius:999px;
  font-size:12px; font-weight:700; margin-bottom:6px;
  background:#eee; color:#333;
}
.pill-red   { background:#fde3e3; color:#7b2020; }
.pill-white { background:#f1ffe8; color:#2e6e2e; }
.pill-spark { background:#eaf7ff; color:#0b5c7d; }

.cta{
  width:100%; margin-top:10px; padding:8px 0; border:none;
  background:#3e2f2f; color:#fff; border-radius:8px; cursor:pointer;
}
</style>
