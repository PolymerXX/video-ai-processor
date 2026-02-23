"""
VideoAI Processor - Main module
多平台视频 AI 处理服务
"""

import os
import subprocess
import tempfile
import base64
import json
import urllib.request
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

class Platform(Enum):
    YOUTUBE = "youtube"
    BILIBILI = "bilibili"
    DOUYIN = "douyin"
    WEIXIN = "weixin"
    XIAOHONGSHU = "xiaohongshu"
    LOCAL = "local"

@dataclass
class VideoInfo:
    platform: Platform
    url: str
    title: str
    duration: int  # seconds
    author: str

@dataclass
class ProcessResult:
    transcript: str
    summary: str
    key_points: list
    markdown: str
    output_path: str

class VideoProcessor:
    """视频处理器主类"""
    
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "")
    
    def detect_platform(self, url: str) -> Platform:
        """检测视频平台"""
        if "youtube.com" in url or "youtu.be" in url:
            return Platform.YOUTUBE
        elif "bilibili.com" in url or "b23.tv" in url:
            return Platform.BILIBILI
        elif "douyin.com" in url or "v.douyin.com" in url:
            return Platform.DOUYIN
        elif "weixin.qq.com" in url or "channels.weixin" in url:
            return Platform.WEIXIN
        elif "xiaohongshu.com" in url or "xhslink.com" in url:
            return Platform.XIAOHONGSHU
        else:
            return Platform.LOCAL
    
    def download_video(self, url: str, output_path: str) -> str:
        """下载视频（支持多平台）"""
        platform = self.detect_platform(url)
        
        cmd = [
            "yt-dlp",
            "-f", "bestaudio/best",
            "-o", output_path,
            "--no-playlist",
            url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"Download failed: {result.stderr}")
        
        return output_path
    
    def extract_audio(self, video_path: str, audio_path: str) -> str:
        """从视频提取音频"""
        cmd = [
            "ffmpeg", "-i", video_path,
            "-vn", "-acodec", "libmp3lame",
            "-q:a", "2", audio_path, "-y"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"Audio extraction failed: {result.stderr}")
        
        return audio_path
    
    def transcribe_audio(self, audio_path: str) -> str:
        """语音转文字"""
        # 读取音频文件并编码
        with open(audio_path, "rb") as f:
            audio_data = base64.b64encode(f.read()).decode()
        
        # 调用 OpenRouter API
        payload = {
            "model": "google/gemini-3-flash-preview",
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": "请完整转写这段中文音频，保留所有内容，按段落组织，不要总结。"},
                    {"type": "input_audio", "input_audio": {"data": audio_data, "format": "mp3"}}
                ]
            }]
        }
        
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.openrouter_api_key}",
                "Content-Type": "application/json"
            }
        )
        
        resp = urllib.request.urlopen(req, timeout=300)
        data = json.loads(resp.read().decode())
        
        return data["choices"][0]["message"]["content"]
    
    def summarize(self, transcript: str) -> Dict[str, Any]:
        """生成摘要和关键点"""
        prompt = f"""请分析以下转录文本，生成：

1. **摘要**（100-200字）
2. **关键要点**（5-10个要点）
3. **标签**（3-5个）

转录文本：
{transcript}

请以 JSON 格式返回：
{{
  "summary": "...",
  "key_points": ["...", "..."],
  "tags": ["...", "..."]
}}
"""
        
        payload = {
            "model": "google/gemini-3-flash-preview",
            "messages": [{"role": "user", "content": prompt}]
        }
        
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.openrouter_api_key}",
                "Content-Type": "application/json"
            }
        )
        
        resp = urllib.request.urlopen(req, timeout=120)
        data = json.loads(resp.read().decode())
        
        content = data["choices"][0]["message"]["content"]
        
        # 尝试解析 JSON
        try:
            # 提取 JSON 部分
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            return json.loads(content.strip())
        except:
            return {
                "summary": content[:500],
                "key_points": [],
                "tags": []
            }
    
    def generate_markdown(self, video_info: VideoInfo, transcript: str, 
                          summary_data: Dict[str, Any]) -> str:
        """生成 Markdown 输出"""
        md = f"""# {video_info.title}

> **来源**: {video_info.platform.value}  
> **作者**: {video_info.author}  
> **时长**: {video_info.duration // 60}分{video_info.duration % 60}秒  
> **链接**: {video_info.url}

---

## 摘要

{summary_data.get('summary', '')}

## 关键要点

"""
        for point in summary_data.get('key_points', []):
            md += f"- {point}\n"
        
        md += f"""
## 标签

{', '.join(summary_data.get('tags', []))}

---

## 完整转录

{transcript}

---

*由 VideoAI Pro 自动生成*
"""
        return md
    
    def process_url(self, url: str) -> ProcessResult:
        """处理视频 URL"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # 下载视频
            video_path = os.path.join(tmpdir, "video.mp4")
            audio_path = os.path.join(tmpdir, "audio.mp3")
            
            self.download_video(url, video_path)
            self.extract_audio(video_path, audio_path)
            
            # 获取视频信息
            # TODO: 使用 yt-dlp 获取更多信息
            
            # 转录
            transcript = self.transcribe_audio(audio_path)
            
            # 摘要
            summary_data = self.summarize(transcript)
            
            # 生成 Markdown
            video_info = VideoInfo(
                platform=self.detect_platform(url),
                url=url,
                title=summary_data.get('summary', 'Untitled')[:50],
                duration=0,
                author="Unknown"
            )
            
            markdown = self.generate_markdown(video_info, transcript, summary_data)
            
            # 保存输出
            output_path = self.output_dir / f"{video_info.title}.md"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(markdown)
            
            return ProcessResult(
                transcript=transcript,
                summary=summary_data.get('summary', ''),
                key_points=summary_data.get('key_points', []),
                markdown=markdown,
                output_path=str(output_path)
            )
    
    def process_local_file(self, file_path: str) -> ProcessResult:
        """处理本地视频文件"""
        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = os.path.join(tmpdir, "audio.mp3")
            
            self.extract_audio(file_path, audio_path)
            
            # 转录
            transcript = self.transcribe_audio(audio_path)
            
            # 摘要
            summary_data = self.summarize(transcript)
            
            # 生成 Markdown
            video_info = VideoInfo(
                platform=Platform.LOCAL,
                url=file_path,
                title=Path(file_path).stem,
                duration=0,
                author="Local"
            )
            
            markdown = self.generate_markdown(video_info, transcript, summary_data)
            
            # 保存输出
            output_path = self.output_dir / f"{video_info.title}.md"
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(markdown)
            
            return ProcessResult(
                transcript=transcript,
                summary=summary_data.get('summary', ''),
                key_points=summary_data.get('key_points', []),
                markdown=markdown,
                output_path=str(output_path)
            )


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python processor.py <url_or_file>")
        sys.exit(1)
    
    processor = VideoProcessor()
    input_path = sys.argv[1]
    
    if input_path.startswith("http"):
        result = processor.process_url(input_path)
    else:
        result = processor.process_local_file(input_path)
    
    print(f"处理完成！输出文件: {result.output_path}")
    print(f"\n摘要:\n{result.summary}")
