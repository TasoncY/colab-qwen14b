# 免费 Colab T4 跑 Qwen2.5:14b

> 配套博客文章：[免费 Colab T4 跑 Qwen2.5:14b 实测](https://1899981.xyz/colab-qwen14b.html)
> （Bailey 的 AI 折腾笔记，https://1899981.xyz）
>
> 这个仓库是博客文章的配套脚本，不是文章的替代品。完整过程、踩坑记录和截图都在文章里，请先读文章再跑脚本。

## 这个脚本做什么

在 Google Colab 的免费 T4（15GB 显存）会话里：

1. 装好 `zstd`（Ollama 官方安装脚本解压需要它，不装会报错）；
2. 装 Ollama，拉取 `qwen2.5:14b` 模型；
3. 起一个 Gradio 聊天界面，对外提供对话。

实测结果（以博客文章为准）：T4 能跑 14B 模型，回答质量比 1.5b 好一个档次。`nvidia-smi` 能看到 Tesla T4，`torch.cuda.is_available()` 返回 True。

## 先知道限制

- **会话最多活 12 小时**，到点就回收。
- **闲置 90 分钟就断**，断了模型要重下（模型不持久保存，除非你自己挂盘备份）。
- 所以它适合尝鲜和临时用，**不适合当长期服务**。

## 前置条件

- 一个 Google 账号，能开免费 Colab T4 会话。
- 文章里用的是 `google-colab-cli` 命令行工具开会话；你也可以直接在浏览器里开 Colab 笔记本，再把脚本内容按格子执行。

## 快速开始

```bash
# 1. 开一个 T4 会话（命令行方式，见博客文章）
colab new --gpu T4 --session ollama-big

# 2. 确认显卡在工作
nvidia-smi

# 3. 在会话里跑安装脚本（装 zstd + Ollama + 拉模型 + 测一遍）
python3 ollama-setup-14b.py

# 4. 再起 Gradio 聊天界面，对外提供对话
python3 gradio-chat-14b.py
```

第 4 步跑完会输出 Gradio 分享链接，打开就能聊天。

## 文件说明

| 文件 | 用途 |
|---|---|
| `ollama-setup-14b.py` | 安装脚本：装 zstd + Ollama + 拉 qwen2.5:14b + 测一遍 |
| `gradio-chat-14b.py` | Gradio 聊天界面：把 Ollama 包成网页，用分享链接对外发布 |
| `README.md` | 本文件 |

## 已知坑（文章里都写过）

- 直接跑 Ollama 安装脚本会报缺 `zstd`，先 `apt-get install -y zstd`。
- 文章记录了一个"第二条消息必报错"的 bug，原因是 Gradio 6 的历史记录是 dict 格式，原样传给 Ollama 它不认。`gradio-chat-14b.py` 里已做清洗（每次请求前把历史消息转成最简单的 `{role, content}` 纯文本格式），如果你也遇到，先看文章再提 issue。
- 隧道/分享链接有时会被墙，换个网络环境再试。

## 免责声明

- 个人折腾笔记，仅供学习参考。免费 Colab 的额度、时长与使用政策以 Google 官网为准，可能随时变化。
- 请遵守 Colab 的使用条款，不要用免费算力做违反条款的事。

## 相关链接

- 博客文章：https://1899981.xyz/colab-qwen14b.html
- 博客主页：https://1899981.xyz
- 作者 GitHub：https://github.com/TasoncY
