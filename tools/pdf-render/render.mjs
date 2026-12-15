import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath, pathToFileURL} from 'node:url'
import {diagrams} from './mermaid.mjs'
import hljs from 'highlight.js'
import footnote from 'markdown-it-footnote'
import MarkdownIt from 'markdown-it'
import {katex} from '@mdit/plugin-katex'
import {chromium} from 'playwright-core'

const root = path.dirname(fileURLToPath(import.meta.url))
const dist = path.dirname(fileURLToPath(import.meta.resolve('katex')))
const read = p => fs.readFileSync(p,'utf8')

export function markup(source, assets = {}, blocks=[]) {
  if (typeof source !== 'string' || !source.trim()) throw Error('缺少完整原文')
  if (/[\uE200-\uE202]|^::[a-z][\w-]*\{/m.test(source)) throw Error('无法呈现宿主专属组件')
  const md = new MarkdownIt({breaks:true,highlight:(code,language)=>
    language && hljs.getLanguage(language) ? hljs.highlight(code,{language,ignoreIllegals:true}).value : ''
  }).use(footnote).use(katex,{delimiters:'all',throwOnError:true,trust:false})
  const fence=md.renderer.rules.fence
  md.renderer.rules.fence=(tokens,i,...args)=>{
    if (tokens[i].info.trim().toLowerCase()!=='mermaid') return fence(tokens,i,...args)
    blocks.push(tokens[i].content)
    return '<figure data-chart="'+(blocks.length-1)+'"></figure>'
  }
  md.core.ruler.after('inline','print-extras',state=>{
    const ts=state.tokens
    for (let i=2;i<ts.length;i++) {
      if (ts[i].type!=='inline' || ts[i-1].type!=='paragraph_open') continue
      const first=ts[i].children[0]
      if (first?.type!=='text') continue
      const parent=ts[i-2]
      if (parent.type==='list_item_open' && /^\[[ xX]\] /.test(first.content))
        first.content=first.content.replace(/^\[([ xX])\]/,(_,v)=>v===' '?'☐':'☑')
      const alert=first.content.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]$/)
      if (parent.type==='blockquote_open' && alert) {
        parent.attrSet('class','alert '+alert[1])
        first.content=alert[1]
      }
    }
  })
  md.renderer.rules.image = (tokens,i) => {
    const key = decodeURI(tokens[i].attrGet('src'))
    if (!Object.hasOwn(assets,key)) throw Error('缺少授权图片映射 '+key)
    const file = assets[key]
    const mime = new Map([['.png','png'],['.jpg','jpeg'],['.jpeg','jpeg'],['.webp','webp']]).get(path.extname(file).toLowerCase())
    if (!mime || !fs.statSync(file).isFile()) throw Error('仅支持 PNG/JPEG/WebP 文件')
    return '<img src="data:image/'+mime+';base64,'+fs.readFileSync(file,'base64')+'">'
  }
  md.renderer.rules.link_open = (tokens,i) => {
    const href = tokens[i].attrGet('href')
    return /^https?:\/\//i.test(href) ? '<a href="'+md.utils.escapeHtml(href)+'">' : '<a>'
  }
  const body = md.render(source)
  let css = read(path.join(root,'node_modules/highlight.js/styles/github.css'))+read(path.join(root,'print.css'))
  if (body.includes('class="katex')) {
    css += read(path.join(dist,'katex.min.css')).replace(/url\(fonts\/([\w.-]+\.woff2)\)[^;}]+/g,
      (_,name) => 'url(data:font/woff2;base64,'+fs.readFileSync(path.join(dist,'fonts',name),'base64')+') format("woff2")')
  }
  return `<!doctype html><html lang="zh"><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:"><style>${css}</style><body>${body}</body></html>`
}

export async function openBrowser() {
  const candidates = [chromium.executablePath(),'/usr/bin/chromium','/usr/bin/google-chrome',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
  for (const base of [process.env['ProgramFiles(x86)'],process.env.ProgramFiles,process.env.LOCALAPPDATA].filter(Boolean))
    candidates.push(path.join(base,'Microsoft/Edge/Application/msedge.exe'),path.join(base,'Google/Chrome/Application/chrome.exe'))
  const executablePath = process.env.JARVIS_CHROMIUM || candidates.find(p=>fs.existsSync(p))
  if (!executablePath) throw Error('请用 JARVIS_CHROMIUM 指定本地 Chromium / Edge / Chrome')
  return chromium.launch({executablePath,headless:true})
}

export async function render(source, target='answer.pdf', assets={}) {
  if (!/\.pdf$/i.test(target)) throw Error('输出文件须以 .pdf 结尾')
  const blocks=[]
  const html = markup(source, assets,blocks)
  const browser=await openBrowser()
  let pdf
  try {
    const images=await diagrams(browser,blocks)
    const page = await browser.newPage({offline:true,javaScriptEnabled:false})
    await page.route('**/*',route=>route.abort())
    await page.emulateMedia({media:'print'})
    await page.setContent(html)
    await page.evaluate(async images=>{
      for(const [i,{wide,width,url}] of images.entries()) {
        const figure=document.querySelector('figure[data-chart="'+i+'"]')
        if (wide) figure.className='wide'
        const img=document.createElement('img')
        img.style.width=width+'px'
        img.src=url
        figure.append(img)
      }
      await Promise.all(Array.from(document.images,img=>img.decode()))
      await document.fonts.ready
      if ([...document.body.children].some(el=>!el.matches('.wide,style') && el.scrollWidth>document.body.clientWidth+1)) throw Error('内容超出纸面宽度')
    },images)
    pdf = await page.pdf({format:'A4',printBackground:true,preferCSSPageSize:true})
  } finally { await browser.close() }
  for (let n=0;;n++) {
    const file = path.resolve(n ? target.slice(0,-4)+' ('+n+').pdf' : target)
    let fd
    try { fd=fs.openSync(file,'wx',0o600) }
    catch(e) { if(e.code==='EEXIST') continue; throw e }
    try { fs.writeFileSync(fd,pdf) }
    catch(e) { fs.closeSync(fd); fs.unlinkSync(file); throw e }
    fs.closeSync(fd)
    return file
  }
}

export function fromStdin() {
  return new TextDecoder('utf-8',{fatal:true}).decode(fs.readFileSync(0))
}
if (process.argv[1] && pathToFileURL(fs.realpathSync(process.argv[1])).href===import.meta.url) {
  const [target,map] = process.argv.slice(2)
  console.log(await render(fromStdin(),target,map ? JSON.parse(read(map)) : {}))
}
