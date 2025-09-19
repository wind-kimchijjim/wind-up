<template>
  <div class="multi-range-slider">
    <input
      type="range"
      :min="min"
      :max="max"
      :step="step"
      v-model.number="localMin"
      @input="setLeftValue"
      id="input-left"
    />
    <input
      type="range"
      :min="min"
      :max="max"
      :step="step"
      v-model.number="localMax"
      @input="setRightValue"
      id="input-right"
    />
    <div class="slider">
      <div class="track"></div>
      <div class="range" :style="{ left: leftPercent + '%', right: (100 - rightPercent) + '%' }"></div>
      <div class="thumb left" :style="{ left: leftPercent + '%' }"></div>
      <div class="thumb right" :style="{ left: rightPercent + '%' }"></div>
    </div>
    <div class="label-group">
      <span>₩{{ localMin.toLocaleString() }}</span>
      <span>
        ₩{{ localMax >= props.max ? localMax.toLocaleString() + '+' : localMax.toLocaleString() }}
      </span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  min: { type: Number, default: 0 },
  max: { type: Number, default: 5000000 },
  step: { type: Number, default: 10000 },
  modelValue: { type: Array, default: () => [0, 5000000] }
})
const emit = defineEmits(['update:modelValue'])

const localMin = ref(props.modelValue[0])
const localMax = ref(props.modelValue[1])

const leftPercent = computed(() => ((localMin.value - props.min) / (props.max - props.min)) * 100)
const rightPercent = computed(() => ((localMax.value - props.min) / (props.max - props.min)) * 100)

const setLeftValue = () => {
  if (localMin.value > localMax.value - props.step) {
    localMin.value = localMax.value - props.step
  }
  emit('update:modelValue', [localMin.value, localMax.value])
}
const setRightValue = () => {
  if (localMax.value < localMin.value + props.step) {
    localMax.value = localMin.value + props.step
  }
  emit('update:modelValue', [localMin.value, localMax.value])
}

watch(() => props.modelValue, ([min, max]) => {
  localMin.value = min
  localMax.value = max
})
</script>

<style scoped>
.multi-range-slider {
  position: relative;
  width: 100%;
  max-width: 500px;
  margin: 0 auto 24px auto;
}
.slider {
  position: relative;
  z-index: 1;
  height: 10px;
  margin: 0 15px;
}
.slider > .track {
  position: absolute;
  z-index: 1;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  border-radius: 5px;
  background-color: #e0e0e0;
}
.slider > .range {
  position: absolute;
  z-index: 2;
  top: 0;
  bottom: 0;
  border-radius: 5px;
  background-color: #edbcbc;
}
.slider > .thumb {
  position: absolute;
  z-index: 3;
  width: 20px;
  height: 20px;
  background-color: #ffffff;
  border-radius: 50%;
  top: 50%;
  transform: translateY(-50%);
}
.slider > .thumb.left {
  /* left는 leftPercent로 제어 */
}
.slider > .thumb.right {
  /* left는 rightPercent로 제어 */
}
input[type="range"] {
  position: absolute;
  pointer-events: none;
  -webkit-appearance: none;
  z-index: 2;
  height: 10px;
  width: 100%;
  opacity: 0;
}
input[type="range"]::-webkit-slider-thumb {
  pointer-events: all;
  width: 30px;
  height: 30px;
  border-radius: 0;
  border: 0 none;
  background-color: red;
  cursor: pointer;
  -webkit-appearance: none;
}
.label-group {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 1.1rem;
  color: #333;
}
</style>
