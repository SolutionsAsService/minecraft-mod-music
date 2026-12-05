<script setup>
import { computed } from 'vue'
import khemet from '../assets/banners/khemet.svg?raw'
import olympia from '../assets/banners/olympia.svg?raw'
import asgard from '../assets/banners/asgard.svg?raw'

// The three banners are flat shapes and gradients (see tools/build.py art()). Each use gets its own gradient ids,
// because the same banner can sit on the home card and on the mode page.
const props = defineProps({ game: String, uid: { type: String, default: 'a' } })
const src = { khemet, olympia, asgard }
const svg = computed(() => src[props.game]
  .replace(/^<svg[^>]*>/, `<svg class="art art-${props.game}" viewBox="0 0 1200 420" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">`)
  .split(`${props.game}a`).join(`${props.game}${props.uid}`))
</script>
<template><span class="banner" v-html="svg"></span></template>
