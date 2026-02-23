# VideoAI Pro - 多平台视频 AI 处理服务

> 一站式视频内容处理：本地视频 / 抖音 / 微信视频号 / B站 / YouTube → 文字 + 摘要 + 结构化

## 功能特性

### 支持的平台

| 平台 | 输入方式 | 状态 |
|------|----------|------|
| 本地文件 | 上传 MP4/WebM/MOV 等 | ✅ 已支持 |
| YouTube | 链接 | 🔧 开发中 |
| B站 | BV号/链接 | 🔧 开发中 |
| 抖音 | 分享链接 | 📋 计划中 |
| 微信视频号 | 分享链接 | 📋 计划中 |
| 小红书 | 链接 | 📋 计划中 |

### 输出格式

- Markdown（Obsidian 友好）
- Word
- PDF
- TXT
- SRT/VTT 字幕

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
# 或
pnpm install
```

### 使用

```bash
# 处理本地视频
python src/process.py --input video.mp4 --output ./output

# 处理 YouTube 链接
python src/process.py --url "https://youtube.com/watch?v=xxx"

# 处理 B站视频
python src/process.py --url "https://bilibili.com/video/BVxxx"
```

## API 使用

```bash
# 处理视频
POST /api/process
{
  "url": "https://youtube.com/watch?v=xxx",
  "options": {
    "summary": true,
    "translate": false,
    "format": "markdown"
  }
}
```

## Discord Bot 集成

在 Discord 中发送：
```
/video https://youtube.com/watch?v=xxx
```

自动返回处理结果。

## 项目结构

```
video-ai-processor/
├── src/
│   ├── downloaders/      # 各平台下载器
│   │   ├── youtube.py
│   │   ├── bilibili.py
│   │   ├── douyin.py
│   │   └── weixin.py
│   ├── processors/       # 处理器
│   │   ├── audio_extractor.py
│   │   ├── transcriber.py
│   │   └── summarizer.py
│   ├── outputs/          # 输出格式化
│   │   ├── markdown.py
│   │   ├── word.py
│   │   └── subtitle.py
│   └── api/              # API 服务
│       └── server.py
├── tests/
├── docs/
├── requirements.txt
└── README.md
```

## 技术栈

- **视频下载**: yt-dlp, you-get
- **音频处理**: ffmpeg
- **语音转写**: OpenRouter API (Gemini), Whisper
- **内容处理**: LLM (GLM-5, Claude, GPT)
- **Web 框架**: FastAPI
- **Discord Bot**: discord.py

## 许可证

MIT License

## 联系方式

- Discord: @polymerx.
- GitHub: https://github.com/PolymerXX/video-ai-processor
