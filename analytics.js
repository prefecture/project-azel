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
  // Attribute playback to the most recent deliberate action in this tab.
  let source='direct'
  try { source=sessionStorage.getItem('azel.source')||source } catch {}
  function remember(value){
    source=value
    try { sessionStorage.setItem('azel.source',value) } catch {}
  }
  const episode=location.pathname.match(/^\/episodes\/(\d+)$/)
  if(episode) track('episode_open',{episode:episode[1],entry_point:source})
  for(const control of document.querySelectorAll('[data-study]')){
    control.addEventListener('input',()=>{
      remember('comparison')
      track('comparison_drag',{study:control.dataset.study})
    },{once:true})
  }
  document.addEventListener('click', e => {
    const a=e.target.closest('a')
    if(!a)return
    if(a.pathname.startsWith('/episodes/') && !['comparison','model','roadmap'].includes(source))
      remember(location.pathname.split('/')[1]||'home')
    if(a.hasAttribute('data-start'))track('chapter_select',{episode:episode?.[1],seconds:Number(a.dataset.start)})
    if(['youtu.be','www.youtube.com'].includes(a.hostname)&&!a.matches('.episodes a,[data-episode],.screen,[data-start]'))
      track('youtube_outbound',{video_id:a.pathname.split('/').pop(),entry_point:source})
  },true)
  // Load YouTube's player API only after a visitor starts an embed.
  const players=new WeakSet()
  let apiRequested=false
  function observePlayer(){
    const frame=document.querySelector('iframe[src^="https://www.youtube-nocookie.com/embed/"]')
    if(!frame||players.has(frame))return
    if(!window.YT?.Player){
      if(apiRequested)return
      apiRequested=true
      window.onYouTubeIframeAPIReady=observePlayer
      const api=document.createElement('script')
      api.src='https://www.youtube.com/iframe_api'
      document.head.append(api)
      return
    }
    players.add(frame)
    const params={video_id:new URL(frame.src).pathname.split('/').pop(),entry_point:source}
    let started=false,ended=false
    function state(value){
      if(value===1&&!started){started=true;track('episode_play',params)}
      if(value===0&&started&&!ended){ended=true;track('episode_end',params)}
    }
    new window.YT.Player(frame,{events:{
      onReady:e=>state(e.target.getPlayerState()),onStateChange:e=>state(e.data)
    }})
  }
  if(document.querySelector('.screen,#player')){
    new MutationObserver(observePlayer).observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['src']})
    observePlayer()
  }
  document.addEventListener('click', e => {
    const el = e.target.closest('button,a,summary')
    if (!el) return
    if (el.matches('summary,.buttons button')) remember('roadmap')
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
      remember('model')
      track('model_interaction', {surface:canvas.id})
    }
    for (const type of ['pointerdown','keydown']) canvas.addEventListener(type, interact, {signal:once.signal})
  }
})()
