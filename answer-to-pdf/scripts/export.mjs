import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import {parseArgs} from 'node:util'
import {render,fromStdin} from '../../tools/pdf-render/render.mjs'

// Only completed tasks are eligible. Never use commentary or command output.
export function codexTurns(log,id) {
  const records = log.trimEnd().split(/\r?\n/).map(line=>JSON.parse(line))
  if (!id || records[0]?.type!=='session_meta' || records[0].payload.id!==id)
    throw Error('当前会话 ID 不匹配')
  const turns=[]
  let turn
  for (const {type,payload:p} of records) {
    if (type==='event_msg' && p.type==='thread_rolled_back') throw Error('会话已回退，请直接提供原文')
    if (type==='event_msg' && p.type==='task_started') turn={id:p.turn_id,prompt:''}
    if (!turn) continue
    if (type==='response_item' && p.type==='message' && p.role==='user') {
      for (const part of p.content) {
        if (part.type==='input_text' && !/^(# AGENTS\.md instructions for |<skill>|<environment_context>)/.test(part.text))
          turn.prompt+=part.text+'\n'
      }
    }
    if (type==='event_msg' && p.type==='task_complete') {
      if (!p.turn_id || turn.id!==p.turn_id) throw Error('轮次不完整')
      turns.push({...turn,text:p.last_agent_message})
      turn=null
    }
  }
  return turns
}

// Require a delivery-only message. A discussion containing a PDF remains content.
export function receipt({prompt='',text='',truncated}) {
  if (!text || truncated) return false
  const links=/\[([^\]\n]*)\]\([^\n]*?\.pdf(?:[?#][^)\n]*)?\)/gi
  const single=text.trim().match(/^\[([^\]\n]*)\]\([^\n]+\.pdf(?:[?#][^)\n]*)?\)$/i)
  const requested=/answer-to-pdf|(?:生成|导出|下载|转成|另存|重做).*pdf|重新导出/i.test(prompt)
  if (single && (/^(下载|查看|打开|领取|download)/i.test(single[1]) || requested)) return true
  if (!requested || !/(?:\.pdf\b|已(?:重新)?(?:生成|导出|更新|保存).*PDF)/i.test(text)) return false
  const rest=text.replace(links,'').replace(/(?:[A-Za-z]:[\\/]|\/)[^\n]*?\.pdf(?=\s|$)|^[\w\u4e00-\u9fff.-]+\.pdf$/gm,
    m=>m.includes('。') || m.includes('，') ? m : '')
  return !rest.replace(/PDF|已|成功|重新|再次|完成|生成|更新|导出|保存|下载|文件|链接|原文|共|页|大小|KB|MB|[\s\d，。：:,.()（）*]/gi,'')
}

export function filename(source,title='') {
  const headings=[...source.matchAll(/^#\s+(.+)$/gm)]
  const first=source.trimStart()
  const heading=headings.length===1 && !/^#\s+(?:[一二三四五六七八九十\d]+[、.．]|第.+[章节])/.test(first.split('\n')[0]) && first.startsWith('# ') ? headings[0][1] : ''
  const line=first.split(/\r?\n/).find(x=>/[\p{L}\p{N}]/u.test(x) && !/^```/.test(x)) || ''
  const raw=heading || title.trim() || line.split(/[。！？]/)[0]
  const clean=raw.replace(/\[([^\]]*)\]\([^)]*\)/g,'$1')
    .replace(/[<>:"/\\|?*\x00-\x1f#`]/g,' ').replace(/\s+/g,' ').trim()
    .replace(/\.pdf$/i,'').replace(/^[. ]+/,'')
  const name=Array.from(clean).slice(0,30).join('').replace(/[. ]+$/,'')
  if (!name) throw Error('请通过 --title 提供摘要标题')
  return (/^(con|prn|aux|nul|com\d|lpt\d)(\.|$)/i.test(name)?'_':'')+name+'.pdf'
}

export function select(turns,{match,turn}={}) {
  if (match!==undefined && turn!==undefined) throw Error('只指定一种定位方式')
  let choice
  if (match===undefined && turn===undefined) {
    choice=turns.findLast(t=>!receipt(t))
    if (!choice) throw Error('未找到正文，请提供完整回答或更早的已完成轮次')
  }
  if (match!==undefined) {
    if (!match.trim()) throw Error('空提示词')
    const hits=turns.filter(t=>t.prompt.includes(match))
    if (hits.length>1) throw Error('请指定轮次 '+hits.map(t=>'#'+(turns.indexOf(t)+1)+' '+t.prompt.trim().slice(0,48)).join(' / '))
    choice=hits[0]
  }
  if (turn!==undefined) choice=/^[1-9]\d*$/.test(turn) ? turns[Number(turn)-1] : null
  if (!choice?.text?.trim() || choice.truncated) throw Error('没有匹配的完整回答，请提供原文')
  return choice.text
}

if (process.argv[1] && pathToFileURL(fs.realpathSync(process.argv[1])).href===import.meta.url) {
  const {values:v}=parseArgs({options:{messages:{type:"boolean"},...Object.fromEntries(['log','id','match','turn','out','assets','title'].map(k=>[k,{type:'string'}]))}})
  if (v.messages && (v.log || v.id)) throw Error('不能混用消息与日志')
  if (!v.messages && !v.log && [v.id,v.match,v.turn].some(x=>x!==undefined)) throw Error('定位参数需要当前会话日志')
  const source=v.messages ? select(JSON.parse(fromStdin()),v) : v.log ? select(codexTurns(fs.readFileSync(v.log,'utf8'),v.id),v) : fromStdin()
  const assets=v.assets ? JSON.parse(fs.readFileSync(v.assets,'utf8')) : {}
  console.log(await render(source,v.out ?? filename(source,v.title),assets))
}
