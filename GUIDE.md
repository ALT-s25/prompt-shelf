# 从一个按钮跟到数据库

## 实验一 · 保存一次模板

打开浏览器开发者工具的 Network（网络）面板。新建一个模板，标题填「复习」，分类填「课程」，正文填「用 {{语言}} 举例解释 {{概念}}，再用 {{语言}} 写一道练习题」。

1. 在 index.html 搜索 onsubmit。preventDefault() 阻止浏览器整页跳转。FormData 按表单控件的 name 收集字符串，Object.fromEntries 将它们转成对象。
2. request 用 JSON.stringify 把对象编码成文本，通过 fetch 发出 POST 请求。await 让当前异步函数等结果，页面仍能响应其他事件。
3. 在 app.py 搜索 do_POST。Python 读取请求体，json.loads 将文本转为字典。新建时没有 id，程序执行 INSERT。编辑时带有 id，程序执行 UPDATE。标题可能重复，主键 id 负责区分记录。
4. SQL 中的问号是参数占位符。试试标题 O'Brien，单引号会作为数据保存。不要用字符串拼接产生 SQL。
5. 观察网络面板，POST 返回编号后，load 再发 GET 获取完整列表。好处是界面跟数据库一致，代价是每次重新传输全部记录。规模增大时可考虑分页。

## 实验二 · 为什么三个占位符只生成两个输入框？

在 index.html 搜索 matchAll。正则表达式的捕获组提取双花括号中的名字。Map 用名字作键，第二次遇到「语言」时，has 返回真，循环跳过创建输入框。

输入 Python 和递归。每次输入触发 preview，它从原文出发，用 replace 回调查找对应的输入值。两个「语言」都会更新。结果写入 textContent，因此看起来像 HTML 的代码也按普通文字显示。

观察 Network，填写变量不会发请求。刷新后，模板保留，临时输入消失。试着解释哪部分数据存在浏览器内存中，哪部分写入了磁盘。

## 实验三 · Windows 为什么拒绝删除测试数据库？

运行 python -m unittest。test_app.py 会创建临时数据库，启动真实 HTTP 服务，测试增删改查、空白字段拒绝和重复初始化，然后清理文件。

开发时曾遇到 WinError 32。Python 的 sqlite3 连接作为上下文管理器只负责事务成功时提交、异常时回滚。它仍可能持有文件。代码中的 with closing(sqlite3.connect(DB)) as db, db 按逆序退出，先结束事务，再关闭连接，Windows 才能及时释放文件。

## 自己动手 · 增加收藏功能

先用一个 Set 记录收藏的 id，在列表加一个只看收藏的开关。刷新后会怎样？再给数据库加一个默认值为 0 的整数列，修改接口，并写一个测试验证重新打开数据库后收藏仍在。已有数据库需要 ALTER TABLE 迁移，可以利用 initialize 里的 user_version 区分版本。
