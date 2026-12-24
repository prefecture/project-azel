// The charge runs for 29 steps. Keep the flare separate from the flight controls.
(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  const toggle = document.querySelector('#spark-switch')
  const demo = document.querySelector('#spark-demo')
  const active = new Set()
  let enabled = true
  try { enabled = localStorage.getItem('azel-sparks') !== 'off' } catch {}
  function reset() {
    for (const c of active) c.remove()
    active.clear()
    if (toggle) {
      toggle.hidden = motion.matches
      toggle.setAttribute('aria-pressed',String(enabled))
      toggle.textContent = enabled ? 'Cursor effects on' : 'Cursor effects off'
    }
    if (demo) demo.hidden = motion.matches || !enabled
  }
  reset()
  motion.addEventListener('change', reset)
  window.addEventListener('pagehide',reset)
  if (toggle) toggle.onclick = () => {
    enabled = !enabled
    try { localStorage.setItem('azel-sparks',enabled ? 'on' : 'off') } catch {}
    reset()
  }
  function play(x,y,charge) {
    if (!enabled || motion.matches || document.hidden) return
    const canvas = document.createElement('canvas')
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    if (active.size >= 4) {
      const oldest = active.values().next().value
      active.delete(oldest)
      oldest.remove()
    }
    const r = charge ? 74 : 23
    canvas.width = canvas.height = r*2
    canvas.setAttribute('aria-hidden','true')
    canvas.style.cssText = 'position:fixed;pointer-events:none;image-rendering:pixelated;z-index:9999;'
    Object.assign(canvas.style,{width:r*4+'px',height:r*4+'px',left:x-2*r+'px',top:y-2*r+'px'})
    active.add(canvas)
    document.body.append(canvas)
    ctx.translate(r,r)
    const start = performance.now()
    const phase = Math.random()*Math.PI
    function star(x,y,size,color) {
      const s = Math.round(size)
      if (s<1) return
      x=Math.round(x); y=Math.round(y)
      ctx.fillStyle=color
      ctx.fillRect(x-s,y,2*s+1,1)
      ctx.fillRect(x,y-s,1,2*s+1)
      ctx.fillStyle='#fff8da'
      ctx.fillRect(x-1,y-1,3,3)
    }
    function paint(now) {
      if (!active.has(canvas)) return
      const t = Math.max(0,(now-start)/(charge ? 760 : 350))
      if (t>=1) {
        canvas.remove()
        active.delete(canvas)
        return
      }
      ctx.clearRect(-r,-r,2*r,2*r)
      if (charge) {
        const step = Math.floor(t*29)
        for (let i=0;i<19;i++) {
          const age = step-i
          if (age<0 || age>10) continue
          const a = phase + i*2.4
          const len = (1-age/11)*(50+15*Math.cos(i*7))
          ctx.fillStyle=age<3 ? '#1ab7ba' : '#4cfff1'
          for (let k=0;k<3;k++) {
            const angle=a+k*.052
            for (let d=Math.max(4,len*.38);d<len;d++) {
              if ((i+k*3+Math.floor(d))%9===0) continue
              ctx.fillRect(Math.round(Math.cos(angle)*d),Math.round(Math.sin(angle)*d),k===1?2:1,1)
            }
          }
        }
      }
      const fade = Math.min(1,(1-t)*3)
      ctx.globalAlpha=fade
      star(0,0,(charge?11:6)*Math.sin(t*Math.PI),charge?'#58ffef':'#ffe09b')
      for(let i=0;i<(charge?11:5);i++) {
        const a = phase+i*2.4, d=(charge?40:13)*Math.sqrt(t)*(1+.24*Math.sin(i))
        star(d*Math.cos(a),d*Math.sin(a)-t*4,(1-t)*(2+i%3),i%2?'#86e3cf':'#ffcb73')
      }
      ctx.globalAlpha=1
      requestAnimationFrame(paint)
    }
    requestAnimationFrame(paint)
  }
  let last=0
  document.addEventListener('pointerover',e=>{
    if (e.pointerType!=='mouse'||e.buttons||performance.now()-last<115) return
    const target=e.target.closest('nav a,summary,.buttons button')
    if (!target || target.contains(e.relatedTarget)) return
    last=performance.now()
    play(e.clientX,e.clientY,false)
  })
  document.addEventListener('click',e=>{
    if (e.defaultPrevented || e.button || e.target.closest('#spark-switch,input,select,textarea,canvas,video,[contenteditable],.controls')) return
    const control=e.target.closest('button,a,summary')
    if (!control && (!e.detail || !window.getSelection()?.isCollapsed)) return
    const rect=control?.getBoundingClientRect()
    const center=!e.detail || control===demo
    play(center ? rect.left+rect.width/2 : e.clientX,center ? rect.top+rect.height/2 : e.clientY,control===demo || !!control?.matches('summary'))
  })
})()
