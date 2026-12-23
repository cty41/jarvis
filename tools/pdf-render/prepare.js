async function preparePrint(images) {
  const book=document.body.classList.contains('booklet')
  const articles=[...document.querySelectorAll('article')]
  // :only-child ignores text nodes around inline emphasis.
  if (book) for (const p of document.querySelectorAll('article > h2 + p')) {
    if (p.childNodes.length===1 && p.firstChild?.nodeName==='STRONG') p.classList.add('caption')
  }
  for (const [i,{url,width,wide}] of images.entries()) {
    const figure=document.querySelector('figure[data-chart="'+i+'"]')
    if (wide && !book) figure.className='wide'
    const img=document.createElement('img')
    img.style.width=width+'px'
    img.src=url
    figure.append(img)
  }
  await Promise.all([...document.images].map(async img=>{
    const n=articles.indexOf(img.closest('article'))+1
    try { await img.decode() } catch { throw Error('Invalid image in section '+n) }
    if (book && img.closest('figure')) {
      // object-fit:contain can reduce a tall chart without changing its box width.
      const box=img.getBoundingClientRect()
      const drawnWidth=Math.min(box.width,box.height*img.naturalWidth/img.naturalHeight)
      if (drawnWidth < parseFloat(img.style.width)*.75)
        throw Error('Chart too large in section '+n)
    }
  }))
  await document.fonts.ready
  articles.forEach((a,i)=>{
    for (const el of a.children)
      if (!el.matches('.wide') && el.scrollWidth>a.clientWidth+1) throw Error('Width exceeded in section '+(i+1))
  })
}
