# LibreOfficeTransfer

> [English](README.en.md) | 中文

**Windows 桌面应用**（Python + tkinter 标准库，毛玻璃 Acrylic 界面），把 LibreOffice 文档（`.odt` / `.ods` / `.odp`）批量转换为 Office 格式（`.docx` / `.xlsx` / `.pptx`），**自动保存到原文件所在目录**，转换完直接就能发给别人。

> 为什么需要它：LibreOffice 默认保存成 ODF 格式（.odt），而 WPS（尤其是旧版本）对 ODF 支持很差，打开就是乱码。解决办法很简单 —— 交付前转成 .docx。这个工具就是帮你一键完成这件事。

## 界面

- 普通窗口（原生标题栏）+ 纯黑主题、全圆角控件、界面零彩色
- **Acrylic 毛玻璃**效果：`SetWindowCompositionAttribute`（multi_timer 同款方案，已在 Win11 验证），窗口显示后自动应用，失败不影响使用
- **中英文双语**：首次启动选择语言并记住，设置里可随时切换（即时生效）
- 程序图标：`app/assets/LibreOfficeTransfer.ico`（用 `make_icon.py` 可重新生成）

## 依赖

运行时只需要 **LibreOffice**（`soffice.exe` 命令行），必须先装：

- 到 <https://www.libreoffice.org/download> 下载安装
- 程序会自动探测（注册表 / Program Files / PATH）；装在奇怪的位置就点「设置」手动指定 `soffice.exe` 路径

## 运行

```bat
cd /d D:\MyProjects\LibreOfficeTransfer
.venv\Scripts\python.exe main.py
```

（依赖已装入项目 `.venv`，无需再 pip install。如果换电脑或删了 `.venv`，重新执行：

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

）

## 使用

1. 点「选择文件…」选一个或多个 `.odt/.ods/.odp`（也可以直接拖进窗口）
2. 点「开始转换」
3. 转换结果生成在**原文件旁边**（如 `作业.odt` → `作业.docx`），日志里能看到每个文件的结果

转换规则：`.odt → .docx`、`.ods → .xlsx`、`.odp → .pptx`。

## 常见问题

- **提示找不到 LibreOffice？** 先确认已安装；装了还提示，点「设置」手动选 soffice.exe 路径。
- **转换时卡住很久？** 首次转换 LibreOffice 要初始化，慢是正常的；超过 120 秒会报超时，可在设置里调大。
- **转换时开着 LibreOffice 会不会冲突？** 不会，程序每次都用一个独立用户配置目录运行 headless 转换，不干扰你正在编辑的文档。
- **复杂排版会不会变形？** `.odt → .docx` 是 LibreOffice 官方导出，大部分情况正常；特别复杂的排版建议转换后打开检查一眼再交。

## 以后想打包成 exe（可选）

```bat
.venv\Scripts\python.exe -m pip install pyinstaller
.venv\Scripts\python.exe -m PyInstaller -F -w -n LibreOfficeTransfer --collect-submodules features --add-data "features;features" --add-data "app/assets;app/assets" --version-file version_info.txt --icon app\assets\LibreOfficeTransfer.ico main.py
```

生成的可执行文件在 `dist/` 下，可以拷到任何装了 LibreOffice 的电脑上用。

## 致谢

本项目的分层 + 功能插件（`features/` packs）架构，灵感来自 **Ghost Downloader** 的设计。

## 作者的话

这是我的第二个开源项目，同样是用 AI 帮我调试程序和修 bug 做出来的。就像我在第一个项目里说过的，我只是一个中国初中生，所以请不要抱太高期待。如果你指望我及时修 bug，恐怕我真的没有时间。不好意思啦！！！🙏

> Author's words: This is my second open-source project, also built with AI helping me debug programs and fix bugs. As I said in my first project, I'm just a Chinese middle-school student, so please don't hold high expectations. If you expect me to fix these bugs in time, I'm afraid I probably have no time to fix them. Excuse me!!! 🙏
