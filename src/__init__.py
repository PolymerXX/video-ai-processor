"""
VideoAI Processor
多平台视频 AI 处理服务
"""

__version__ = "0.1.0"
__author__ = "PolymerXX"

from .processor import VideoProcessor, Platform, VideoInfo, ProcessResult

__all__ = ["VideoProcessor", "Platform", "VideoInfo", "ProcessResult"]
