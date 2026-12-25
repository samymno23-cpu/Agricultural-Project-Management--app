const cacheName='agro-account-v71-3'
const file=p=>new URL(p,self.registration.scope).href
const assets=['index.html','manifest.webmanifest','icon.svg','sle-192.png','sle-512.png'].map(file)
self.addEventListener('install',e=>e.waitUntil(caches.open(cacheName).then(c=>c.addAll(assets)).then(()=>self.skipWaiting())))
self.addEventListener('activate',e=>e.waitUntil((async()=>{
 for(const k of await caches.keys())if(k.startsWith('agro-account-v')&&k!==cacheName)await caches.delete(k)
 await self.clients.claim()
})()))
self.addEventListener('fetch',e=>{
 const url=new URL(e.request.url)
 if(e.request.method!=='GET'||url.origin!==location.origin||!url.href.startsWith(self.registration.scope))return
 const path=url.origin+url.pathname
 const key=path===self.registration.scope?assets[0]:path
 if(!assets.includes(key))return
 e.respondWith((async()=>{
  const cache=await caches.open(cacheName)
  try{
   const response=await fetch(e.request)
   if(response.ok&&!response.redirected)await cache.put(key,response.clone()).catch(()=>{})
   return response
  }catch{return (await cache.match(key))||Response.error()}
 })())
})
