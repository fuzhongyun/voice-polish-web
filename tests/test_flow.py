import os
import sys
import pytest
from fastapi.testclient import TestClient
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 确保 app 模块可被导入
sys.path.append(os.getcwd())

from app.main import app

client = TestClient(app)

def test_api_upload_flow():
    """
    集成测试：上传 -> 转码 -> ASR -> LLM
    """
    file_path = "/mnt/d/code/IDE/test-resource/whisper.m4a"
    
    if not os.path.exists(file_path):
        pytest.skip(f"Test file not found: {file_path}")
        return

    print(f"\n[Test] Using audio file: {file_path}")
    
    # 模拟上传文件
    with open(file_path, "rb") as f:
        files = {"file": ("whisper.m4a", f, "audio/mp4")}
        data = {
            "style": "平和",
            "strength": 2
        }
        
        print("[Test] Sending POST request to /api/upload...")
        response = client.post("/api/upload", files=files, data=data)
        
    print(f"[Test] Response Status: {response.status_code}")
    
    # 验证响应状态码
    assert response.status_code == 200, f"API failed with {response.text}"
    
    result = response.json()
    print(f"[Test] Response Data: {result}")
    
    # 验证响应结构
    assert "asr_text" in result
    assert "optimized_text" in result
    assert "tip" in result
    
    # 验证内容非空 (假设 ASR 能识别出内容)
    # 注意：如果音频极短或无声，ASR 可能返回空，这里假设测试音频是正常的
    if result["asr_text"]:
        print(f"[Test] ASR Text: {result['asr_text']}")
        print(f"[Test] Optimized Text: {result['optimized_text']}")
        assert len(result["optimized_text"]) > 0
    else:
        print("[Test] Warning: ASR text is empty. Check audio content.")

if __name__ == "__main__":
    # 允许直接运行脚本
    test_api_upload_flow()
