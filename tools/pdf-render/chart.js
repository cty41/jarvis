async({block,index})=>{
          const engine=window.mermaid
          engine.initialize({startOnLoad:false,securityLevel:'strict',htmlLabels:false,
            fontFamily:'Arial, Microsoft YaHei, sans-serif',flowchart:{htmlLabels:false,padding:8,nodeSpacing:18,rankSpacing:28,wrappingWidth:260}})
          const result=await engine.render('diagram'+index,block)
          const svg=new DOMParser().parseFromString(result.svg,'image/svg+xml').documentElement
          if (svg.localName!=='svg'||svg.querySelector('script,image,iframe')) throw Error('Invalid SVG or external resource')
          const box=svg.viewBox.baseVal
          const w=box.width,h=box.height
          if (!(w>0&&h>0)) throw Error('Invalid chart size')
          svg.style.maxWidth='none'
          svg.setAttribute('width',w)
          svg.setAttribute('height',h)
          document.body.replaceChildren(svg)
          await document.fonts.ready
          const sizes=[...svg.querySelectorAll('text,tspan,foreignObject span')].filter(e=>e.textContent.trim()&&e.getBoundingClientRect().width)
            .map(e=>parseFloat(getComputedStyle(e).fontSize)*Math.hypot(e.getScreenCTM?.()?.a??1,e.getScreenCTM?.()?.b??0))
          return {w,h,font:Math.min(16,...sizes),data:new XMLSerializer().serializeToString(svg)}
        }
