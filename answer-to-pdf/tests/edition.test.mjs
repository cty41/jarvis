import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import {openBrowser} from '../../tools/pdf-render/render.mjs'
import {compose,edition,preparePrint} from '../scripts/edition.mjs'
import {select} from '../scripts/export.mjs'

const book={layout:'booklet',mode:'light',title:'<script>图集</script>',
  sections:['甲','乙','丙'].map((id,i)=>({id,title:'同题',body:id+'[^1]\n\n[^1]: 注释',group:i?'pair':'single'}))}
const report={layout:'report',mode:'deep',sections:[{id:'r',body:'未必如此。'}]}
function temp(t){
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'edition-'))
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}))
  return dir
}

test('original ordered messages keep exact text without extra headings',()=>{
  const turns=[{prompt:'a',text:'不得改写。'},{prompt:'b',text:'另一个文件'}]
  const sections=['2','1'].map(id=>({id,body:select(turns,{turn:id})}))
  const {html}=compose({mode:'verbatim',layout:'original',sections})
  assert.match(html,/另一个文件[^]*class="start "[^]*不得改写。/)
  assert.doesNotMatch(html,/<h[12]>|<header>/)
  assert.throws(()=>select([{...turns[0],truncated:true}]))
})

test('cover escaping, groups and independent footnotes and charts',()=>{
  const {html}=compose(book)
  assert.match(html,/&lt;script&gt;/)
  assert.doesNotMatch(html,/<script>/)
  assert.ok(html.includes('<title>&lt;script&gt;图集&lt;/script&gt;</title>'))
  assert.equal(html.match(/class="start grouped"/g).length,1)
  for (const n of [1,2,3]) {
    assert.ok(html.includes('href="#'+n+'-fn1"'))
    assert.ok(html.includes('id="'+n+'-fn1"'))
  }
  assert.doesNotMatch(compose(report).html,/<header>/)
  const charts=compose({...book,sections:book.sections.map(s=>({...s,body:'```mermaid\ngraph LR\nA-->B\n```'}))})
  assert.deepEqual(charts.owners,[1,2,3])
  assert.match(charts.html,/data-chart="2"/)
})

test('invalid inputs fail with context',()=>{
  for (const change of [{mode:'unknown'},{layout:'original'},{sections:[]},{customCss:'a'}])
    assert.throws(()=>compose({...book,...change}))
  for (const change of [{body:' '},{id:'甲'},{body:'![alt](https://invalid.org/i)'},{body:'![alt](key)',assets:{key:'../x.png'}},{style:'bad'}])
    assert.throws(()=>compose({...book,sections:[book.sections[0],{...book.sections[1],...change}]}),/第 2 节/)
})

test('same asset name in two chapters is local to each',t=>{
  const dir=temp(t)
  const sections=['one','two'].map(id=>{
    const file=path.join(dir,id+'.png')
    fs.writeFileSync(file,id)
    return {id,assets:{key:file},body:'![](key)'}
  })
  const {html}=compose({...report,sections})
  assert.match(html,/base64,b25l[^]*base64,dHdv/)
})

test('offline booklet, continuation, table, math, chart, exclusive output and failure cleanup',async t=>{
  const dir=temp(t)
  const target=path.join(dir,'读本.pdf')
  fs.writeFileSync(target,'prior')
  const sample=structuredClone(book)
  sample.sections[0].title='长标题'.repeat(9)
  sample.sections[0].body='小段落\n\n'.repeat(45)
  sample.sections[1].body='|甲|乙|\n|---|---|\n|一|二|\n\n$x^2$'
  sample.sections[2].body='```mermaid\ngraph LR\nA-->B\n```'
  const result=await edition(sample,target)
  assert.equal(result.sections,3)
  assert.equal(fs.readFileSync(target,'utf8'),'prior')
  assert.equal(fs.readFileSync(result.file).subarray(0,5).toString(),'%PDF-')
  sample.sections[2].body='```mermaid\nclick A\n```'
  await assert.rejects(edition(sample,target),/第 3 节/)
  assert.equal(fs.readdirSync(dir).length,2)
})

test('inline emphasis keeps body size and tall charts cannot silently shrink',async t=>{
  const browser=await openBrowser()
  t.after(()=>browser.close())
  const page=await browser.newPage({offline:true,javaScriptEnabled:false})
  const sample=structuredClone(book)
  sample.sections[0].body='我有**一个**想法。\n\n正文。'
  sample.sections[1].body='**题注**'
  sample.sections[2].body='```mermaid\ngraph TD\nA-->B\n```'
  await page.setContent(compose(sample).html)
  await page.evaluate(preparePrint,[])
  const sizes=await page.evaluate(()=>[...document.querySelectorAll('article p')].map(p=>parseFloat(getComputedStyle(p).fontSize)))
  assert.equal(sizes[0],sizes[1])
  assert.ok(sizes[2]<sizes[1])
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="100" height="950"></svg>'
  const url='data:image/svg+xml;base64,'+Buffer.from(svg).toString('base64')
  await assert.rejects(page.evaluate(preparePrint,[{width:100,url}]),/第 3 节图表过大/)
})
