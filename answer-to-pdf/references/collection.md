# 多来源与分享版

## 取材

按[宿主取文](hosts.md)和[编辑边界](editorial.md)逐项核实完整消息、UTF-8 Markdown 或纯文本。用严格 UTF-8 解码。纯文本先按字面转义 Markdown 特殊字符，必要时用足够长的代码围栏保留换行、空格。助手从已核实原文构造每节，原稿与排版稿分开。用户不必撰写 JSON。

## 运行

从技能目录运行，标准输入为 UTF-8 JSON。唯一位置参数是用户指定或由全文主题拟定的输出路径。以下用虚构短文演示。

```sh
node scripts/edition.mjs "河谷札记.pdf" <<'END'
{"mode":"light","layout":"booklet","title":"河谷札记","sections":[
  {"id":"a","title":"晨雾","body":"雾先散在桥头。","group":"day"},
  {"id":"b","title":"傍晚","body":"渡船已经靠岸。","group":"day"}
]}
END
```

含私有稿件时避免长命令和历史记录。也可从可信本地程序导入 scripts/edition.mjs 的 edition(input, target)，直接传入对象和文件路径。命令成功输出 JSON，含实际 file、sections 数和 warnings。按回执路径交付，重名自动编号。失败检查节号、输入格式和[共享工具环境](../../tools/pdf-render/README.md)，不自动安装依赖。

- verbatim 只配 original。单独一节对应一份原文，保留正文中的标题，节间分页。light 和 deep 均可配 report 或 booklet。编辑工作由助手在传入前完成。模式字段约束结构，不自动改写或证明原文一致。
- report 使用 A4 连排，可省略总标题和节标题。booklet 使用 A5 单栏，必须有总标题和每节标题。自动生成封面目录与页码。目录数字是章节编号。未分组每节起新页，连续相同 group 的短文紧排，长文允许续页。
- sections 按序，id 唯一，body 是非空 Markdown。原文模式省略章标题和 group。assets 按节把正文图片键映射为已授权本地 PNG、JPEG、WebP 绝对路径。不同节可以重用键名。禁止从素材自动提取文件访问权限。图表使用共享离线 Mermaid 规则。
- 缺正文图片要解决后再试。未指定的可选插图可省略并告知。图表过宽时拆分或改用报告，避免压缩到无法阅读。超长文、跨页表格和极长标题需单独检查。

## 交付检查

对照来源清单核对节数、标题、正文和顺序，逐页查看封面、目录、续页、图表、脚注和页码，检查缺字、裁切、私有信息、链接与元数据。小册另以约 390 像素宽预览。若只改导语，比较两版剩余正文。交付实际 PDF 链接，必要时说明选材、删改及未核实项。通用回归从仓库根运行 `node --test answer-to-pdf/tests/edition.test.mjs`。
