for(const r of document.querySelectorAll('.compare input')){
 const show=()=>{
  r.parentElement.style.setProperty('--split',r.value+'%')
  r.setAttribute('aria-valuetext',r.value+'% Saturn, '+(100-r.value)+'% Dreamcast')
 }
 r.addEventListener('input',show)
 show()
}
const screen=document.querySelector('.screen')
if(screen){
 const id=screen.dataset.video
 const play=(e,start)=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return
  e.preventDefault()
  const frame=document.createElement('iframe')
  frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen'
  frame.referrerPolicy='strict-origin-when-cross-origin'
  frame.title=document.querySelector('h1').textContent
  frame.src='https://www.youtube-nocookie.com/embed/'+id+'?rel=0&enablejsapi=1&origin=https%3A%2F%2Fsaga.prefect.ltd&autoplay=1&start='+start
  screen.replaceChildren(frame)
  screen.removeAttribute('href')
  screen.removeAttribute('aria-label')
  screen.onclick=null
  frame.focus({preventScroll:true})
  frame.scrollIntoView({block:'center'})
 }
 screen.onclick=e=>play(e,0)
 for(const link of document.querySelectorAll('[data-start]'))link.onclick=e=>play(e,link.dataset.start)
}
