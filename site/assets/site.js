/* Shared behaviour for every page: header state, mobile menu, gentle reveal, legacy anchors. */
(()=>{
 // Old single-page anchors that now live on their own pages.
 const moved={'#company':'/company/','#plans':'/service/#plans','#contact-form':'/contact/'};
 if((location.pathname==='/'||location.pathname.endsWith('/index.html'))&&moved[location.hash]){location.replace(moved[location.hash]);return;}

 document.documentElement.classList.add('js');
 const header=document.querySelector('.site-header');
 const button=document.getElementById('menu-toggle');
 const nav=document.getElementById('main-navigation');

 if(header){
  const onScroll=()=>header.classList.toggle('is-scrolled',window.scrollY>24);
  onScroll();window.addEventListener('scroll',onScroll,{passive:true});
 }

 if(header&&button&&nav){
  const setOpen=(open,restoreFocus=false)=>{
   header.classList.toggle('menu-is-open',open);
   button.setAttribute('aria-expanded',String(open));
   button.setAttribute('aria-label',open?'メニューを閉じる':'メニューを開く');
   document.body.style.overflow=open?'hidden':'';
   if(restoreFocus)button.focus();
  };
  button.addEventListener('click',()=>setOpen(button.getAttribute('aria-expanded')!=='true'));
  nav.addEventListener('click',event=>{if(event.target.closest('a'))setOpen(false);});
  document.addEventListener('keydown',event=>{if(event.key==='Escape'&&button.getAttribute('aria-expanded')==='true')setOpen(false,true);});
  window.matchMedia('(min-width:961px)').addEventListener('change',()=>setOpen(false));
 }

 const targets=document.querySelectorAll('.reveal');
 if('IntersectionObserver' in window&&!window.matchMedia('(prefers-reduced-motion:reduce)').matches){
  const observer=new IntersectionObserver(entries=>{
   for(const entry of entries){if(entry.isIntersecting){entry.target.classList.add('is-visible');observer.unobserve(entry.target);}}
  },{rootMargin:'0px 0px -8% 0px',threshold:.08});
  targets.forEach(el=>observer.observe(el));
 }else{targets.forEach(el=>el.classList.add('is-visible'));}
})();

/* GA4: count taps on email / phone links as enquiries. Sends only the method (email or phone), never the address or number. */
document.addEventListener('click',event=>{
 const link=event.target.closest&&event.target.closest('a[href^="mailto:"],a[href^="tel:"]');
 if(!link||typeof window.gtag!=='function')return;
 window.gtag('event','contact_click',{contact_method:link.protocol==='tel:'?'phone':'email',transport_type:'beacon'});
});
