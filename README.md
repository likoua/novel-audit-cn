# Novel Audit CN · 中文小说审计工具

A local, read-only chapter checker for Chinese manuscripts.

交稿前扫描章节目录，找出漏章、重复正文和篇幅异常。稿件只在本机读取。

![第 2 章缺失。第 3、4 章各有 4 个非空白字符，去掉标题后正文完全相同。](assets/novel-audit-cn.png)

第 2 章缺失。第 3、4 章各有 4 个非空白字符，去掉标题后正文完全相同。

## 快速体验

Python 3.10+，仅使用标准库。

~~~sh
python audit.py examples/chapters --outlines examples/outlines --min 10 --max 30
python -m unittest -v
~~~

## 检查自己的书

~~~sh
python audit.py "我的章节" --start 11 --end 20 --min 2500 --max 4000 --json
~~~

- 每章一个 UTF-8 文本，文件名如 001-雨夜.md 或 第12章.txt。只扫描目录第一层，未编号文件跳过。中文数字编号暂不识别。
- 去掉开头的一行 Markdown 标题或「第12章」式标题，再统计非空白字符，含标点。不会解析其他 Markdown 标记。重复检测基于去空白后的全文一致。
- start 和 end 指定检查缺号的区间，不过滤其他文件。默认从 1 到最大章号。
- 可选 --outlines 指向同样编号的大纲目录。识别「字数目标：2800」等文本，列出实际差值，以及大纲和稿件缺失情况。目标仅供参考，不评价情节一致性。
- --strict 在发现问题时以 1 退出。输入错误返回 2。JSON 含文件名，分享前请检查隐私。

## License · 许可

[MIT](LICENSE) © 2026 likoua. 可用于个人与商业项目，允许修改和再分发。复制或分发本软件或其实质性部分时，请保留版权及许可声明。
