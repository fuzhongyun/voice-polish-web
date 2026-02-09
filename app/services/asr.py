import os
import subprocess
import tempfile
import dashscope
from dashscope.audio.asr import Recognition

# 从环境变量加载 Key
dashscope.api_key = os.getenv("ALIYUN_ASR_API_KEY")

class AsrService:
    @staticmethod
    def transcribe(audio_file_path: str) -> str:
        """
        调用阿里云 FunASR 进行语音转文字
        """
        if not dashscope.api_key:
            raise ValueError("Missing ALIYUN_ASR_API_KEY")

        # 1. 确保音频格式兼容（FunASR 推荐 16k采样率）
        # 这里为了保险，统一转码为 16k wav
        converted_path = AsrService._convert_to_16k_wav(audio_file_path)
        
        try:
            # 2. 调用阿里云 SDK
            recognition = Recognition(
                model='paraformer-realtime-v1',
                format='wav',
                sample_rate=16000,
                callback=None
            )
            
            # 使用同步调用方式简化逻辑 (call_file)
            # 注意：Dashscope SDK 文档可能有变，这里使用通用的 call 方法
            result = recognition.call(converted_path)
            
            if result.status_code == 200:
                # 提取识别文本
                # 阿里云返回结构较为复杂，需根据实际响应提取
                # 通常在 result.output['sentence'] 或 result.output['text']
                # 这里做防御性提取
                text = ""
                if hasattr(result, 'output') and result.output:
                    # 尝试从 sentence 列表提取
                    if 'sentence' in result.output:
                         for sent in result.output['sentence']:
                             text += sent.get('text', '')
                    # 兜底
                    elif 'text' in result.output:
                         text = result.output['text']
                
                if not text:
                    # 有时候 text 可能是空的，但没有报错
                    print(f"ASR Warning: Empty text. Result: {result}")
                    return ""
                    
                return text
            else:
                raise Exception(f"ASR Failed: {result.code} - {result.message}")
        
        finally:
            # 清理转码后的临时文件
            if os.path.exists(converted_path) and converted_path != audio_file_path:
                os.remove(converted_path)

    @staticmethod
    def _convert_to_16k_wav(input_path: str) -> str:
        """
        使用 FFmpeg 将音频转码为 16k mono wav
        """
        output_path = input_path + ".16k.wav"
        try:
            # -y 覆盖输出, -ar 16000 采样率, -ac 1 单声道
            subprocess.run(
                ["ffmpeg", "-y", "-i", input_path, "-ar", "16000", "-ac", "1", output_path],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            return output_path
        except subprocess.CalledProcessError as e:
            print(f"FFmpeg conversion failed: {e}")
            raise Exception("Audio conversion failed")
