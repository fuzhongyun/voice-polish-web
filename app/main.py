from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import os
import tempfile
from dotenv import load_dotenv

# 加载环境变量 (必须在 import app.services 之前)
load_dotenv()

from app.services.asr import AsrService
from app.services.llm import llm_service

app = FastAPI(title="Voice Polish API")

# 配置 CORS，允许前端跨域调用
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境建议设置为特定域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件（前端页面）
# 注意：我们将当前目录挂载到 /，这样访问 http://localhost:8000/ 就能看到 index.html
# 确保 index.html 在根目录下
app.mount("/static", StaticFiles(directory="."), name="static")

@app.post("/api/upload")
async def upload_audio(
    file: UploadFile = File(...),
    style: str = Form("平和"),
    strength: int = Form(2)
):
    temp_file_path = ""
    try:
        # 1. 保存上传的音频文件到临时目录
        # 获取文件扩展名，默认为 .webm
        ext = os.path.splitext(file.filename)[1] if file.filename else ".webm"
        if not ext:
            ext = ".webm"
            
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_file_path = temp_file.name
        
        print(f"Received file: {temp_file_path}, style={style}, strength={strength}")

        # 2. 调用 ASR 服务 (阿里云)
        asr_text = AsrService.transcribe(temp_file_path)
        print(f"ASR Result: {asr_text}")
        
        if not asr_text:
            # 如果识别结果为空，直接返回错误，不扣减 LLM Token
            return {
                "asr_text": "",
                "optimized_text": "",
                "tip": "未识别到有效语音，请重试",
                "error": "ASR_EMPTY"
            }

        # 3. 调用 LLM 服务 (豆包)
        result = llm_service.optimize(asr_text, style, strength)
        
        # 4. 返回组合结果
        return {
            "asr_text": asr_text,
            "optimized_text": result["optimized_text"],
            "tip": result["tip"]
        }

    except Exception as e:
        print(f"Error processing request: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # 5. 清理临时文件
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except:
                pass

@app.get("/")
async def read_root():
    # 为了方便，直接读取 index.html 内容返回
    # 或者重定向到 /static/index.html
    from fastapi.responses import FileResponse
    return FileResponse("index.html")

if __name__ == "__main__":
    import uvicorn
    # 监听 0.0.0.0 以便局域网访问
    uvicorn.run(app, host="0.0.0.0", port=8000)
