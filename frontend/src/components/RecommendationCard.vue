<script setup>
defineProps({
  investigation: { type: Object, default: null }
})
</script>

<template>
  <section class="panel p-5">
    <h3 class="mb-4 font-semibold text-slate-950">Recommended Corrective Action</h3>
    <p v-if="!investigation" class="text-sm text-slate-500">
      Recommendations appear after the agent crew completes its review.
    </p>
    <p v-else class="rounded-lg border border-cyan-100 bg-cyan-50 p-4 text-sm leading-6 text-cyan-950">
      {{ investigation.recommended_action }}
    </p>
  </section>
</template>

