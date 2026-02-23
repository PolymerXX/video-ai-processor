#!/usr/bin/env python3
"""
VideoAI CLI - 命令行工具
"""

import os
import sys
import click
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from processor import VideoProcessor, Platform

@click.group()
def cli():
    """VideoAI Pro - 多平台视频 AI 处理服务"""
    pass

@cli.command()
@click.argument('input_path')
@click.option('--output', '-o', default='./output', help='输出目录')
@click.option('--format', '-f', default='markdown', type=click.Choice(['markdown', 'txt', 'json']), help='输出格式')
@click.option('--summary/--no-summary', default=True, help='是否生成摘要')
def process(input_path: str, output: str, format: str, summary: bool):
    """处理视频文件或链接
    
    INPUT_PATH: 本地视频文件路径或视频链接
    """
    processor = VideoProcessor(output_dir=output)
    
    click.echo(f"🎬 正在处理: {input_path}")
    
    try:
        if input_path.startswith('http'):
            result = processor.process_url(input_path)
        else:
            result = processor.process_local_file(input_path)
        
        click.echo(f"\n✅ 处理完成！")
        click.echo(f"📄 输出文件: {result.output_path}")
        click.echo(f"\n📝 摘要:\n{result.summary}")
        
        if result.key_points:
            click.echo(f"\n🔑 关键要点:")
            for point in result.key_points:
                click.echo(f"  • {point}")
        
    except Exception as e:
        click.echo(f"❌ 处理失败: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('url')
@click.option('--output', '-o', default='./output', help='输出目录')
def youtube(url: str, output: str):
    """处理 YouTube 视频"""
    processor = VideoProcessor(output_dir=output)
    
    click.echo(f"🎬 正在下载 YouTube 视频...")
    
    try:
        result = processor.process_url(url)
        click.echo(f"\n✅ 处理完成！")
        click.echo(f"📄 输出文件: {result.output_path}")
        click.echo(f"\n📝 摘要:\n{result.summary}")
    except Exception as e:
        click.echo(f"❌ 处理失败: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('url')
@click.option('--output', '-o', default='./output', help='输出目录')
def bilibili(url: str, output: str):
    """处理 B站视频"""
    processor = VideoProcessor(output_dir=output)
    
    click.echo(f"🎬 正在下载 B站视频...")
    
    try:
        result = processor.process_url(url)
        click.echo(f"\n✅ 处理完成！")
        click.echo(f"📄 输出文件: {result.output_path}")
        click.echo(f"\n📝 摘要:\n{result.summary}")
    except Exception as e:
        click.echo(f"❌ 处理失败: {e}", err=True)
        sys.exit(1)

@cli.command()
def platforms():
    """显示支持的平台列表"""
    click.echo("📺 支持的平台:")
    click.echo("")
    click.echo("  ✅ 本地文件 (MP4, WebM, MOV, AVI, MKV)")
    click.echo("  ✅ YouTube (youtube.com, youtu.be)")
    click.echo("  ✅ B站 (bilibili.com, b23.tv)")
    click.echo("  🔧 抖音 (douyin.com)")
    click.echo("  🔧 微信视频号")
    click.echo("  🔧 小红书 (xiaohongshu.com)")

@cli.command()
def version():
    """显示版本信息"""
    click.echo("VideoAI Pro v0.1.0")
    click.echo("多平台视频 AI 处理服务")

if __name__ == '__main__':
    cli()
