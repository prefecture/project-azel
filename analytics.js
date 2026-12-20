// Shared with prefect.ltd. Only send known UI choices, never sampler text.
(() => {
  if (location.hostname !== 'saga.prefect.ltd' || navigator.globalPrivacyControl ||
      navigator.doNotTrack === '1') return
  try { if (localStorage.getItem('prefect.internal') === '1') return } catch { return }
  const id = 'G-3FEXF947KL'
  window.dataLayer = window.dataLayer || []
  function gtag(){ window.dataLayer.push(arguments) }
  gtag('js', new Date())
  gtag('config', id, {allow_google_signals:false, allow_ad_personalization_signals:false})
  const tag = document.createElement('script')
  tag.async = true
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + id
  document.head.append(tag)

  const track = (name, params) => gtag('event', name, params)
  document.addEventListener('click', e => {
    const el = e.target.closest('button,a,summary')
    if (!el) return
    if (el.matches('.episodes a')) track('episode_select', {video_id:el.pathname.slice(1)})
    if (el.matches('#episode-short')) track('short_select', {video_id:el.pathname.split('/').pop()})
    if (el.matches('.buttons button')) track('roadmap_filter', {status:el.textContent})
    if (el.matches('summary') && !el.parentElement.open)
      track('milestone_open', {milestone:el.querySelector('strong').textContent.trim().slice(0,2)})
    if (el.matches('#picks button')) track('study_select', {character:el.textContent})
    if (el.matches('#mesh,#wire')) track('wireframe_toggle', {enabled:el.getAttribute('aria-pressed')})
    if (el.matches('a[download]')) track('asset_select', {asset:el.pathname.split('/').pop()})
  })
  document.querySelector('#face')?.addEventListener('change', e => track('font_preview', {face:e.target.value}))
  const canvas = document.querySelector('#fly,#view')
  if (canvas) {
    const once = new AbortController()
    const interact = e => {
      if (e.type === 'keydown' && !e.key.startsWith('Arrow')) return
      once.abort()
      track('model_interaction', {surface:canvas.id})
    }
    for (const type of ['pointerdown','keydown']) canvas.addEventListener(type, interact, {signal:once.signal})
  }
})()
