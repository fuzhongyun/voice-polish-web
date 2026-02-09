import os
# 注意：volcengine-python-sdk 5.x 版本中，Ark 位于 volcenginesdkarkruntime
try:
    from volcenginesdkarkruntime import Ark
except ImportError:
    # 尝试兼容旧版本或不同安装方式
    try:
        from volcengine.ark import Ark
    except ImportError:
        print("Warning: Could not import Ark from volcengine. Please check installation.")
        Ark = None

class LlmService:
    def __init__(self):
        self.api_key = os.getenv("DOUBAO_API_KEY")
        self.model_id = os.getenv("DOUBAO_MODEL_ID")
        
        if not self.api_key or not self.model_id:
            print("Warning: Missing DOUBAO_API_KEY or DOUBAO_MODEL_ID")
            self.client = None
            return

        try:
            self.client = Ark(api_key=self.api_key)
        except Exception as e:
            print(f"Warning: Failed to initialize Ark client: {e}")
            self.client = None

    def optimize(self, text: str, style: str, strength: int) -> dict:
        """
        调用豆包大模型进行文本润色
        """
        if not text:
            return {"optimized_text": "", "tip": "未检测到输入内容"}

        prompt = self._build_prompt(text, style, strength)
        
        try:
            # 增加 Mock 模式兜底
            if not self.client or not self.api_key or self.api_key == "mock":
                 print("Warning: Using Mock LLM Service")
                 return {
                     "optimized_text": f"【Mock优化】{text}",
                     "tip": f"Mock模式：已按【{style}】风格优化"
                 }

            completion = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {"role": "system", "content": "你是一个专业的语音润色助手。你的任务是将用户的口语转换为书面语，并按指定风格优化。请直接输出优化后的文本，不要包含任何解释或前缀。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3, # 降低随机性，保持稳定
            )
            
            optimized_text = completion.choices[0].message.content.strip()
            
            # 简单生成 tip (实际项目中也可以让 LLM 生成)
            tip = f"已按【{style}】风格优化，强度 Lv.{strength}"
            
            return {
                "optimized_text": optimized_text,
                "tip": tip
            }
            
        except Exception as e:
            print(f"LLM Error: {e}")
            # 发生错误时降级为返回原文，而不是 500
            print("Downgrading to Echo mode due to LLM error.")
            return {
                "optimized_text": text,
                "tip": f"优化服务暂不可用 ({str(e)[:50]}...)"
            }

    def _build_prompt(self, text: str, style: str, strength: int) -> str:
        strength_desc = {1: "轻微修饰", 2: "适度优化", 3: "深度重写"}.get(strength, "适度优化")
        
        style_guide = {
            "平和": "语气柔和，避免冲突，多用'建议'、'可能'等缓冲词。",
            "简洁": "极度精简，删除所有废话，只保留核心信息，短句为主。",
            "不拖沓": "结论先行，行动导向，去除'嗯/啊/那个'等口语词。",
            "礼貌": "增加敬语，表达委婉，体现高情商。",
            "强势": "立场坚定，不卑不亢，使用祈使句，减少解释。",
            "可执行": "将内容转化为To-Do List形式，明确时间、责任人、动作。"
        }.get(style, "使其通顺流畅")

        return f"""
请将以下口语文本进行润色：
【原文】：{text}
【目标风格】：{style} ({style_guide})
【修改强度】：{strength_desc}

要求：
1. 保持原意不变，但修正语病和口语冗余。
2. 直接输出润色后的结果，不要加引号，不要加"优化后："等前缀。
"""

llm_service = LlmService()
