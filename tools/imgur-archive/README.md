# imgur-archive

Windows-only 桌面小工具：把公开可访问的 Imgur 图集（`https://imgur.com/a/…`）或
Artsee 设定集（`https://artsee.cc/collection/…`）归档到本地文件夹，按页/图片落盘，
用标记文件与文件锁避免重复归档和并发写入。

## 平台限制

仅支持 Windows：依赖 `msvcrt` 文件锁与 tkinter GUI（`start.cmd` 用 `py -3` 启动）。
在 macOS/Linux 上 `import msvcrt` 会失败，因此本工具的测试只在 Windows 运行
（见 `scripts/validate.ps1` 的条件块）。

## 运行

```cmd
start.cmd
```

需要安装带 Tcl/Tk 的 Python 3（python.org 发行版默认包含）。只读取公开 embed/页面
端点，不需要 Imgur client_id 或任何凭据。

## 测试

```bash
py -m unittest discover -s tools/imgur-archive -p "test_*.py"
```

测试用公开图集 URL 并 mock 网络请求，不产生真实下载。