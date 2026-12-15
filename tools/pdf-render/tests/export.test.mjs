import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import {markup,render} from '../render.mjs'
import {select,codexTurns} from '../../../answer-to-pdf/scripts/export.mjs'

test('scope, final messages, duplicates, truncation and pending task',()=>{
  const event=(type,extra={})=>({type:'event_msg',payload:{type,turn_id:'a',...extra}})
  const task=(prompt,text)=>[event('task_started'),
    {type:'response_item',payload:{type:'message',role:'user',content:[{type:'input_text',text:prompt}]}},
    event('agent_message',{message:'progress'}), event('task_complete',{last_agent_message:text})]
  const raw='  > 原话\n\n**第一版**\n'
  const log=[{type:'session_meta',payload:{id:'current'}},...task('重复 A',raw),...task('重复 B','修正'),event('task_started')].map(x=>JSON.stringify(x)).join('\n')
  assert.throws(()=>codexTurns(log,'other'))
  const turns=codexTurns(log,'current')
  assert.equal(select(turns),'修正')
  assert.equal(select(turns,{match:'A'}),raw)
  assert.equal(select(turns,{turn:'1'}),raw)
  for(const q of [{match:'重复'},{match:'无'},{turn:'3'}]) assert.throws(()=>select(turns,q))
  assert.throws(()=>select([{text:'half',truncated:true}]))
  assert.throws(()=>codexTurns(log.slice(0,-2),'current'))
})
test('no implicit files, remote requests, active HTML or unsupported components',()=>{
  for(const src of ['','![x](https://example.org/x)','![x](../local.png)','::widget{}']) assert.throws(()=>markup(src))
  const html=markup('<script>alert(1)</script>\n\n[site](https://example.org) [local](D:/x)')
  assert.ok(!html.includes('<script>') && !html.includes('href="D:') && html.includes('href="https://example.org"'))
})
test('print, embedded math, mapped image and collision',async t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'jarvis-pdf-'))
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}))
  const target=path.join(dir,'测试.pdf')
  const image=path.join(dir,'img.png')
  fs.writeFileSync(image,'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=','base64')
  fs.writeFileSync(target,'original')
  const source='# 中文 ✅\n\n- **重点**\n  - 子项\n\n> 引用\n\n```\n  indented\n```\n\n$x^2$ ![img](key)\n\n|列|值|\n|---|---|\n'+'|文字|123|\n'.repeat(70)
  assert.match(markup(source,{key:image}),/data:font\/woff2/)
  const file=await render(source,target,{key:image})
  assert.equal(fs.readFileSync(target,'utf8'),'original')
  assert.equal(fs.readFileSync(file).subarray(0,5).toString(),'%PDF-')
  assert.equal(fs.readdirSync(dir).length,3)
})

import {filename} from '../../../answer-to-pdf/scripts/export.mjs'
import {diagrams} from '../mermaid.mjs'
import {openBrowser} from '../render.mjs'

test('repeat export skips only delivery receipts',()=>{
  const turns=[{prompt:'原问题',text:'正文'}]
  for(const text of ['[下载上一条回答的 PDF 原文（共10页）](D:/a.pdf)','已重新导出 PDF，共 10 页。\n[打开文件](a.pdf)','[下载](a.pdf)']) {
    turns.push({prompt:'重新导出',text})
    assert.equal(select(turns),'正文')
  }
  assert.equal(select(turns,{turn:'2'}),turns[1].text)
  assert.throws(()=>select(turns.slice(1)))
  assert.throws(()=>select([...turns,{text:'[下载](a.pdf)',truncated:true}]))
  for (const text of ['PDF 的特点','[下载](a.pdf)\n还有独立建议','正文 [附件](a.pdf)'])
    assert.equal(select([...turns,{text,prompt:'导出PDF'}]),text)
})
test('safe topic names',()=>{
  assert.equal(filename('# 标题\n内容'),'标题.pdf')
  assert.equal(filename('# 总标题\n正文','候选'),'总标题.pdf')
  assert.equal(filename('# 一、部分','候选'),'候选.pdf')
  assert.equal(filename('# 一\n# 二','故事与地图'),'故事与地图.pdf')
  assert.equal(filename('内容','CON'),'_CON.pdf')
  assert.doesNotMatch(filename('内容','../a:*?<>|b'),/[/:?*<>|]/)
})
test('extended markdown',()=>{
  const html=markup('- [x] 完成\n- [ ] 待办\n\n> [!NOTE]\n> 注意\n\n正文[^1]\n\n[^1]: 说明\n\n```js\nconst x=1\n```\n\n```otherlang\n  <test>\n```')
  for (const word of ['☑','☐','alert NOTE','footnote-ref','hljs-keyword','  &lt;test&gt;']) assert.ok(html.includes(word),word)
})
test('offline chart types and failure handling',async t=>{
  const browser=await openBrowser()
  t.after(()=>browser.close())
  for(const block of ['flowchart TD\nA[中文]-->B','graph LR\nA-->B','sequenceDiagram\nA->>B: hello',
    'mindmap\n  root\n    branch','gantt\n  Task :a, 2026-01-01, 2d','classDiagram\nA <|-- B',
    'stateDiagram-v2\n[*] --> Active','erDiagram\nA ||--o{ B : has','pie\n "Yes" : 42','timeline\n 2020 : Event']) {
    await t.test(block.split('\n')[0],async()=>{
      const [img]=await diagrams(browser,[block])
      assert.ok(img.url.startsWith('data:image/svg+xml'))
    })
  }
  await assert.rejects(diagrams(browser,['invalid diagram']),/第 1 张图/)
  await assert.rejects(diagrams(browser,['%%{init: {}}%%\ngraph TD\nA-->B']),/禁止/)
})
