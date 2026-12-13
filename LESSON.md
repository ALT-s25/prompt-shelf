# PromptShelf 源码实验课

## 先做一次预测

在网络面板记录一次新建和一次修改。新建时没有编号，修改时会带上相同的 id。关闭服务再启动，检查模板仍然存在。

## 沿着代码找答案

打开 **index.html → request → app.py → do_POST**，先找到处理输入的函数，再观察返回值。

模板存入 SQLite，临时填写的值保留在浏览器。可执行版通过 sys.executable 找到程序目录保存数据库，通过 __file__ 找到随包解开的网页，这两个目录用途不同。

## 动手验证

复制模板得到同名记录，再只编辑一条。解释为什么数据库用 id 区分它们。继续阅读 [事务和变量实验](GUIDE.md)。

## 检查改动

在项目根目录运行 `python -m unittest`。写下预期结果、实际结果和能解释差异的那一行代码。

## 从源码自行打包

在 Windows 项目目录运行以下命令。

```powershell
python -m pip install pyinstaller==6.22.3
python -m PyInstaller --onefile --name PromptShelf --add-data "index.html;." app.py
```

发布文件的 SHA-256 为 `f56f00ad26c021aba516d6ed1372fd212cb900d4a7ed5c0c8e2485269765fa81`。本地重建的二进制哈希可能不同。
