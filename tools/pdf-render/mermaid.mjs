import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
const bundle=fileURLToPath(new URL('./node_modules/mermaid/dist/mermaid.min.js',import.meta.url))

// Only this isolated page runs the pinned local engine. The print page receives images.
export async function diagrams(browser,blocks) {
  if (!blocks.length) return []
  const page=await browser.newPage({offline:true,viewport:{width:760,height:800}})
  await page.route('**/*',r=>r.abort())
  const images=[]
  try {
    await page.setContent('<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'nonce-local\'"><body>')
    const code=fs.readFileSync(bundle,'utf8')
    await page.evaluate(code=>{
      const s=document.createElement('script')
      s.nonce='local'
      s.textContent=code
      document.head.append(s)
    },code)
    for (const [index,block] of blocks.entries()) {
      let timer
      try {
        if (/^\s*---|%%\s*\{|^\s*(click|linkStyle\s+.*url\()/im.test(block))
          throw Error('禁止图内配置或交互指令')
        const job=page.evaluate(async({block,index})=>{
          const engine=window.mermaid
          engine.initialize({startOnLoad:false,securityLevel:'strict',htmlLabels:false,
            fontFamily:'Arial, Microsoft YaHei, sans-serif',flowchart:{htmlLabels:false,padding:8,nodeSpacing:18,rankSpacing:28,wrappingWidth:260}})
          const result=await engine.render('diagram'+index,block)
          const svg=new DOMParser().parseFromString(result.svg,'image/svg+xml').documentElement
          if (svg.localName!=='svg'||svg.querySelector('script,image,iframe')) throw Error('无效或包含外部资源的 SVG')
          const box=svg.viewBox.baseVal
          const w=box.width,h=box.height
          if (!(w>0&&h>0)) throw Error('图表尺寸无效')
          svg.style.maxWidth='none'
          svg.setAttribute('width',w)
          svg.setAttribute('height',h)
          document.body.replaceChildren(svg)
          await document.fonts.ready
          const sizes=[...svg.querySelectorAll('text,tspan,foreignObject span')].filter(e=>e.textContent.trim()&&e.getBoundingClientRect().width)
            .map(e=>parseFloat(getComputedStyle(e).fontSize)*Math.hypot(e.getScreenCTM?.()?.a??1,e.getScreenCTM?.()?.b??0))
          return {w,h,font:Math.min(16,...sizes),data:new XMLSerializer().serializeToString(svg)}
        },{block,index})
        const {w,h,font,data}=await Promise.race([job,new Promise((_,reject)=>{
          timer=setTimeout(()=>reject(Error('渲染超时')),15000)
        })])
        const scale=(x,y)=>Math.min(Math.max(1,12.1/font),x*96/25.4/w,y*96/25.4/h)
        const wide=scale(174,254)*font<12
        const ratio=wide?scale(260,168):scale(174,254)
        if (ratio*font<12) throw Error('A4 打印小于 9 磅，请拆分原图 '+[w,h,font])
        images.push({wide,width:w*ratio,url:'data:image/svg+xml;base64,'+Buffer.from(data).toString('base64')})
      } catch(e) {
        throw Error('Mermaid 第 '+(index+1)+' 张图：'+e.message)
      } finally { clearTimeout(timer) }
    }
    return images
  } finally { await page.close() }
}
