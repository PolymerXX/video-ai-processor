"""
Discord Bot for VideoAI Processor
"""

import os
import discord
from discord.ext import commands
import tempfile
import asyncio

# 添加 src 到路径
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from processor import VideoProcessor

# Discord Bot 配置
intents = discord.Intents.default()
intents.message_content = True
intents.attachments = True

bot = commands.Bot(command_prefix='/', intents=intents)

# 初始化处理器
output_dir = os.getenv("OUTPUT_DIR", "/root/obsidian-vault/视频笔记")
processor = VideoProcessor(output_dir=output_dir)

@bot.event
async def on_ready():
    print(f'{bot.user} 已上线！')
    print(f'支持的平台: YouTube, B站, 本地视频')

@bot.command(name='video')
async def process_video(ctx, url: str = None):
    """
    处理视频链接
    用法: /video <链接>
    """
    if not url and not ctx.message.attachments:
        await ctx.send("❌ 请提供视频链接或上传视频文件")
        return
    
    await ctx.send("🎬 正在处理视频，请稍候...")
    
    try:
        if url:
            # 处理链接
            result = processor.process_url(url)
        else:
            # 处理上传的文件
            attachment = ctx.message.attachments[0]
            
            # 下载文件
            with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
                await attachment.save(tmp.name)
                result = processor.process_local_file(tmp.name)
                os.unlink(tmp.name)
        
        # 发送结果
        embed = discord.Embed(
            title="✅ 处理完成",
            description=f"**摘要:**\n{result.summary[:500]}...",
            color=discord.Color.green()
        )
        
        if result.key_points:
            points = "\n".join([f"• {p}" for p in result.key_points[:5]])
            embed.add_field(name="关键要点", value=points, inline=False)
        
        embed.add_field(name="输出文件", value=result.output_path, inline=False)
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send(f"❌ 处理失败: {str(e)}")

@bot.command(name='local')
async def process_local(ctx):
    """
    处理上传的视频文件
    用法: 上传视频文件 + /local
    """
    if not ctx.message.attachments:
        await ctx.send("❌ 请上传视频文件")
        return
    
    await ctx.send("🎬 正在处理上传的视频...")
    
    try:
        attachment = ctx.message.attachments[0]
        
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            await attachment.save(tmp.name)
            result = processor.process_local_file(tmp.name)
            os.unlink(tmp.name)
        
        embed = discord.Embed(
            title="✅ 处理完成",
            description=f"**摘要:**\n{result.summary[:500]}...",
            color=discord.Color.green()
        )
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send(f"❌ 处理失败: {str(e)}")

@bot.command(name='platforms')
async def show_platforms(ctx):
    """显示支持的平台"""
    embed = discord.Embed(
        title="📺 支持的平台",
        color=discord.Color.blue()
    )
    
    embed.add_field(name="✅ 已支持", value="本地文件、YouTube、B站", inline=False)
    embed.add_field(name="🔧 开发中", value="抖音、微信视频号、小红书", inline=False)
    
    await ctx.send(embed=embed)

def run_bot():
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        print("错误: 请设置 DISCORD_BOT_TOKEN 环境变量")
        return
    
    bot.run(token)

if __name__ == "__main__":
    run_bot()
