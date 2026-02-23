# Test script for VideoAI Processor

import os
import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from processor import VideoProcessor, Platform

def test_detect_platform():
    """测试平台检测"""
    processor = VideoProcessor()
    
    test_cases = [
        ("https://www.youtube.com/watch?v=test", Platform.YOUTUBE),
        ("https://youtu.be/test", Platform.YOUTUBE),
        ("https://www.bilibili.com/video/BV1test", Platform.BILIBILI),
        ("https://b23.tv/test", Platform.BILIBILI),
        ("https://v.douyin.com/test", Platform.DOUYIN),
        ("/local/path/video.mp4", Platform.LOCAL),
    ]
    
    print("测试平台检测...")
    for url, expected in test_cases:
        result = processor.detect_platform(url)
        status = "✅" if result == expected else "❌"
        print(f"  {status} {url} -> {result.value} (预期: {expected.value})")

def test_local_file():
    """测试本地文件处理"""
    print("\n测试本地文件处理...")
    print("  (需要提供实际视频文件)")
    
    # processor = VideoProcessor()
    # result = processor.process_local_file("test.mp4")
    # print(f"  摘要: {result.summary[:100]}...")

def main():
    print("=" * 50)
    print("VideoAI Processor 测试")
    print("=" * 50)
    
    test_detect_platform()
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()
