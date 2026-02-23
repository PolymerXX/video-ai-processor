"""
FastAPI Server for VideoAI Processor
"""

import os
import tempfile
import shutil
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import uvicorn

# 添加 src 到路径
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

from processor import VideoProcessor, ProcessResult

app = FastAPI(
    title="VideoAI Pro",
    description="多平台视频 AI 处理服务",
    version="0.1.0"
)

# 配置
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./output"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 存储处理任务
tasks = {}

class ProcessRequest(BaseModel):
    url: str
    summary: bool = True
    translate: bool = False
    format: str = "markdown"  # markdown, txt, json

class ProcessResponse(BaseModel):
    task_id: str
    status: str
    message: str

class TaskResult(BaseModel):
    task_id: str
    status: str
    summary: Optional[str] = None
    key_points: Optional[list] = None
    output_path: Optional[str] = None
    error: Optional[str] = None

@app.get("/")
async def root():
    return {
        "name": "VideoAI Pro",
        "version": "0.1.0",
        "description": "多平台视频 AI 处理服务",
        "endpoints": {
            "/process/url": "处理视频链接",
            "/process/upload": "上传视频文件处理",
            "/task/{task_id}": "查询任务状态",
            "/platforms": "支持的平台列表"
        }
    }

@app.get("/platforms")
async def get_platforms():
    return {
        "platforms": [
            {"name": "本地文件", "status": "supported", "formats": ["mp4", "webm", "mov", "avi", "mkv"]},
            {"name": "YouTube", "status": "supported", "domains": ["youtube.com", "youtu.be"]},
            {"name": "B站", "status": "supported", "domains": ["bilibili.com", "b23.tv"]},
            {"name": "抖音", "status": "developing", "domains": ["douyin.com", "v.douyin.com"]},
            {"name": "微信视频号", "status": "planned", "domains": ["channels.weixin.qq.com"]},
            {"name": "小红书", "status": "planned", "domains": ["xiaohongshu.com"]}
        ]
    }

@app.post("/process/url", response_model=ProcessResponse)
async def process_url(request: ProcessRequest, background_tasks: BackgroundTasks):
    """处理视频链接"""
    import uuid
    task_id = str(uuid.uuid4())
    
    tasks[task_id] = {
        "status": "processing",
        "url": request.url
    }
    
    # 后台处理
    background_tasks.add_task(
        process_url_task,
        task_id,
        request.url,
        request.summary,
        request.format
    )
    
    return ProcessResponse(
        task_id=task_id,
        status="processing",
        message=f"正在处理: {request.url}"
    )

async def process_url_task(task_id: str, url: str, summary: bool, format: str):
    """后台处理任务"""
    try:
        processor = VideoProcessor(output_dir=str(OUTPUT_DIR))
        result = processor.process_url(url)
        
        tasks[task_id] = {
            "status": "completed",
            "summary": result.summary,
            "key_points": result.key_points,
            "output_path": result.output_path,
            "transcript": result.transcript[:1000]  # 只存前1000字符
        }
    except Exception as e:
        tasks[task_id] = {
            "status": "failed",
            "error": str(e)
        }

@app.post("/process/upload")
async def process_upload(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    summary: bool = True
):
    """上传视频文件处理"""
    import uuid
    task_id = str(uuid.uuid4())
    
    tasks[task_id] = {
        "status": "processing",
        "filename": file.filename
    }
    
    # 保存临时文件
    suffix = Path(file.filename).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name
    
    # 后台处理
    background_tasks.add_task(
        process_file_task,
        task_id,
        tmp_path,
        summary
    )
    
    return ProcessResponse(
        task_id=task_id,
        status="processing",
        message=f"正在处理上传的文件: {file.filename}"
    )

async def process_file_task(task_id: str, file_path: str, summary: bool):
    """后台文件处理任务"""
    try:
        processor = VideoProcessor(output_dir=str(OUTPUT_DIR))
        result = processor.process_local_file(file_path)
        
        # 删除临时文件
        os.unlink(file_path)
        
        tasks[task_id] = {
            "status": "completed",
            "summary": result.summary,
            "key_points": result.key_points,
            "output_path": result.output_path
        }
    except Exception as e:
        # 删除临时文件
        if os.path.exists(file_path):
            os.unlink(file_path)
        
        tasks[task_id] = {
            "status": "failed",
            "error": str(e)
        }

@app.get("/task/{task_id}", response_model=TaskResult)
async def get_task(task_id: str):
    """查询任务状态"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    
    return TaskResult(
        task_id=task_id,
        status=task.get("status", "unknown"),
        summary=task.get("summary"),
        key_points=task.get("key_points"),
        output_path=task.get("output_path"),
        error=task.get("error")
    )

@app.get("/download/{task_id}")
async def download_result(task_id: str):
    """下载处理结果"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = tasks[task_id]
    
    if task.get("status") != "completed":
        raise HTTPException(status_code=400, detail="Task not completed")
    
    output_path = task.get("output_path")
    if not output_path or not os.path.exists(output_path):
        raise HTTPException(status_code=404, detail="Output file not found")
    
    return FileResponse(
        output_path,
        media_type="text/markdown",
        filename=Path(output_path).name
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
