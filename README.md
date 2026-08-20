# LibreOfficeTransfer

**Windows 桌面应用**（Python + tkinter 标准库，毛玻璃 Acrylic 界面），把 LibreOffice 文档（`.odt` / `.ods` / `.odp`）批量转换为 Office 格式（`.docx` / `.xlsx` / `.pptx`），**自动保存到原文件所在目录**，转换完直接就能发给别人。

> 为什么需要它：LibreOffice 默认保存成 ODF 格式（.odt），而 WPS（尤其是旧版本）对 ODF 支持很差，打开就是乱码。解决办法很简单 —— 交付前转成 .docx。这个工具就是帮你一键完成这件事。

## 界面

- 普通窗口（原生标题栏）+ 纯色深色主题（深蓝黑底 + 青色强调），圆角按钮
- **Acrylic 毛玻璃**效果：`SetWindowCompositionAttribute`（multi_timer 同款方案，已在 Win11 验证），窗口显示后自动应用，失败不影响使用
- 程序图标：`app/assets/LibreOfficeTransfer.ico`（用 `make_icon.py` 可重新生成）

## 项目结构（仿 Ghost Downloader 的插件式架构）

```
LibreOfficeTransfer/
├── main.py                  # 入口：启动 GUI
├── requirements.txt         # 运行时无第三方依赖（tkinter 为标准库）
├── app/                     # 应用框架（不依赖具体格式）
│   ├── config/cfg.py        #   全局配置（JSON 持久化到 %APPDATA%）
│   ├── models/pack.py       #   插件基类 FeaturePack + PackRegistry 动态加载
│   ├── platform/libreoffice.py  #   soffice 路径探测（注册表 + 常见位置）
│   ├── platform/windows_effects.py  # Acrylic 毛玻璃效果（tkinter 版，multi_timer 同款）
│   └── view/tk_gui.py       #   tkinter 主窗口
└── features/                # 功能插件（每个格式族一个 pack）
    └── odt_pack/            #   文档转换插件
        ├── manifest.toml    #     插件元信息（入口/类名/版本）
        ├── pack.py          #     OdtPack 类：声明转换矩阵
        ├── converter.py     #     命令行转换核心
        ├── config.py        #     出厂默认配置
        └── error_catalog.py #     错误码目录
```

设计思路和 Ghost Downloader 一样：**框架不认识具体格式，功能以插件形式放进 `features/`**。以后想支持新格式，只要复制一个 pack 目录改一改，不需要动 `app/`。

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
.venv\Scripts\pip install pyinstaller
.venv\Scripts\pyinstaller -F -w -n LibreOfficeTransfer --collect-submodules features --add-data "features;features" --version-file version_info.txt --icon app\assets\LibreOfficeTransfer.ico main.py
```

生成的可执行文件在 `dist/` 下，可以拷到任何装了 LibreOffice 的电脑上用。
