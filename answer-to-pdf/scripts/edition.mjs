import fs from 'node:fs'
import path from 'node:path'
import {pathToFileURL} from 'node:url'
import {fromStdin, markup, openBrowser} from '../../tools/pdf-render/render.mjs'
import {diagrams} from '../../tools/pdf-render/mermaid.mjs'

const css = fs.readFileSync(new URL('../references/edition.css',import.meta.url),'utf8')
const escape = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const filled = s => typeof s === 'string' && !!s.trim()
function fields(value, keys) {
  if (!value || typeof value !== 'object' || Array.isArray(value) ||
      Object.keys(value).some(k=>!keys.includes(k))) throw Error('对象或字段无效')
}

export function compose(input) {
  fields(input,['mode','layout','title','sections'])
  const {mode,layout,title,sections}=input
  const book=layout==='booklet'
  if (!['light','deep','verbatim'].includes(mode) || !['original','report','booklet'].includes(layout)
    || (mode==='verbatim') !== (layout==='original')) throw Error('编辑模式与版式不匹配')
  if ((book || title!==undefined) && !filled(title)) throw Error('缺少标题')
  if (!Array.isArray(sections) || !sections.length) throw Error('缺少章节')
  const ids=new Set(), blocks=[], owners=[], toc=[], styles=new Set()
  let shell, lastGroup
  const html=sections.map((s,i)=>{
    const n=i+1
    try {
      fields(s,['id','title','body','group','assets'])
      if (!filled(s.id) || ids.has(s.id)) throw Error('缺少或重复的 id')
      ids.add(s.id)
      if ((book || s.title!==undefined) && !filled(s.title)) throw Error('缺少章节标题')
      if (s.group!==undefined && !filled(s.group)) throw Error('分组无效')
      if (mode==='verbatim' && (s.group || s.title)) throw Error('原文不能添加标题或分组')
      if (s.assets!==undefined) {
        fields(s.assets,Object.keys(s.assets??{}))
        for (const file of Object.values(s.assets)) {
          if (!filled(file) || !path.isAbsolute(file) || /^[\\/]{2}/.test(file)) throw Error('仅接受本地绝对图片路径')
        }
      }
      // Keep the shared CSP and include formula fonts even if only a later chapter needs them.
      const doc=markup(s.body,s.assets,blocks)
      while (owners.length<blocks.length) owners.push(n)
      const parts=doc.match(/^([\s\S]*?<style>)([\s\S]*?)<\/style><body>([\s\S]*)<\/body><\/html>$/)
      if (!parts) throw Error('共享排版模板已变化')
      shell=parts[1]
      styles.add(parts[2])
      const body=parts[3].replace(/ (href="#|id=")(fn(?:ref)?\d+(?::\d+)?)"/g,(_,a,b)=>' '+a+n+'-'+b+'"')
      const start=i>0 && (mode==='verbatim' || (book && (!s.group || s.group!==lastGroup)))
      lastGroup=s.group
      let heading=''
      if (s.title) {
        const label=escape(s.title)
        const index=book?'<span>'+String(n).padStart(2,'0')+'</span>':''
        toc.push('<li>'+index+label+'</li>')
        heading='<h2>'+index+label+'</h2>'
      }
      return '<article class="'+(start?'start ':'')+(book && s.group?'grouped':'')+'">'+heading+body+'</article>'
    } catch(e) { throw Error('第 '+n+' 节：'+e.message,{cause:e}) }
  }).join('')
  const heading=title?'<h1>'+escape(title)+'</h1>':''
  const front=book?'<header><div class="hills"></div>'+heading+'<ol>'+toc.join('')+'</ol></header>':
    layout==='report'?heading:''
  const page=book?'@page {size:A5;margin:12mm 12mm 15mm; @bottom-center {content:counter(page);font:10pt Georgia;color:#906943}} @page:first {@bottom-center {content:none}}':''
  const head=title ? shell.replace('<style>',()=>'<title>'+escape(title)+'</title><style>') : shell
  return {html:head+[...styles].join('\n')+css+page+'</style><body class="'+layout+'">'+front+html+'</body></html>',blocks,owners}
}

function save(target, bytes) {
  for (let i=0;;i++) {
    const file=path.resolve(i?target.slice(0,-4)+' ('+i+').pdf':target)
    let fd
    try { fd=fs.openSync(file,'wx',0o600) }
    catch(e) { if (e.code==='EEXIST') continue; throw e }
    try {
      try { fs.writeFileSync(fd,bytes) } finally { fs.closeSync(fd) }
    } catch(e) { fs.unlinkSync(file); throw e }
    return file
  }
}

// Serialized into the offline print page. Keep this function self-contained.
export async function preparePrint(images) {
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
    try { await img.decode() } catch { throw Error('第 '+n+' 节图片损坏') }
    if (book && img.closest('figure')) {
      // object-fit:contain can reduce a tall chart without changing its box width.
      const box=img.getBoundingClientRect()
      const drawnWidth=Math.min(box.width,box.height*img.naturalWidth/img.naturalHeight)
      if (drawnWidth < parseFloat(img.style.width)*.75)
        throw Error('第 '+n+' 节图表过大，请拆分或换报告版')
    }
  }))
  await document.fonts.ready
  articles.forEach((a,i)=>{
    for (const el of a.children)
      if (!el.matches('.wide') && el.scrollWidth>a.clientWidth+1) throw Error('第 '+(i+1)+' 节超出纸面宽度')
  })
}

export async function edition(input,target) {
  if (!filled(target) || !/\.pdf$/i.test(target)) throw Error('指定输出 PDF 路径')
  const {html,blocks,owners}=compose(input)
  const browser=await openBrowser()
  let bytes
  try {
    const images=await diagrams(browser,blocks).catch(e=>{
      const number=e.message.match(/第 (\d+) 张图/)?.[1]
      if (!number) throw e
      throw Error('第 '+owners[number-1]+' 节：'+e.message,{cause:e})
    })
    const page=await browser.newPage({offline:true,javaScriptEnabled:false})
    await page.route('**/*',r=>r.abort())
    await page.emulateMedia({media:'print'})
    await page.setContent(html)
    await page.evaluate(preparePrint,images)
    bytes=await page.pdf({format:input.layout==='booklet'?'A5':'A4',preferCSSPageSize:true,printBackground:true})
  } finally { await browser.close() }
  return {file:save(target,bytes),sections:input.sections.length,warnings:[]}
}

if (process.argv[1] && pathToFileURL(fs.realpathSync(process.argv[1])).href===import.meta.url) {
  try { console.log(JSON.stringify(await edition(JSON.parse(fromStdin()),process.argv[2]))) }
  catch(e) { console.error(e.message); process.exitCode=1 }
}
