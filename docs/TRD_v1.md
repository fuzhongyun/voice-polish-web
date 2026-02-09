[范围]
本技术文档覆盖方案B：端侧语音转写 + 服务端文本优化 + 前端复制输出。

[目标]
- 移动端Web完成语音输入到优化文本的闭环
- 默认一键复制，最少交互步骤
- 不引入账号与持久化存储

[系统边界]
前端：录音(MediaRecorder)、压缩与上传、样式选择、展示优化结果。
后端：接收音频流，调用ASR(Whisper/云服务)转写，调用LLM优化，返回JSON。

[技术栈约束]
- 前端：MediaRecorder API (生成 WebM/Opus 或 WAV)
- 后端：Python (FastAPI) + FFmpeg (音频转码)
- ASR服务：阿里云 FunASR (API)
- LLM服务：字节跳动豆包 (Doubao-1.5-pro-256k)
- 协议：HTTP Multipart/Form-Data 上传

[开发环境配置]
- 访问方案：优先使用局域网 IP 访问 (方案A)，若遇麦克风权限问题则切换至 localhost 或内网穿透 (方案C)
- 密钥管理：所有 API Key 必须存储于 .env 文件，禁止提交至版本库

[核心流程]
1. 用户长按录音 (MediaRecorder.start)
2. 松开结束录音 (MediaRecorder.stop -> Blob)
3. 前端上传 Blob 至 /api/upload
4. 后端编排处理（指挥官模式）：
   a. 【接收】解析 Multipart 表单，暂存音频文件，读取 style/strength 参数
   b. 【转码】调用 FFmpeg 将 WebM/MP4 音频转为 16k WAV
   c. 【ASR】调用阿里云 FunASR SDK，上传 WAV 获取识别文本 (Text)
   d. 【LLM】组装 Prompt (包含 Text + Style)，调用豆包 API 获取优化文本 (Optimized Text)
5. 后端返回：JSON { asrText, optimizedText, tip }
6. 前端展示并支持复制

[前端状态机]
Session: Idle -> Recording -> Transcribing -> Optimizing -> Ready -> Copied

[数据模型]
Session: { sessionId: string, state: string, createdAt: number }
Utterance: { sessionId: string, asrText: string, optimizedText: string, style: string, strength: number, errorCode: string }

[接口定义]
POST /api/optimize
Request: { text: string, style: string, strength: number }
Response: { optimizedText: string, errorCode: string }

[错误码]
- OK
- ASR_EMPTY
- OPTIMIZE_FAILED
- RATE_LIMITED

[前端交互]
- 主按钮：录音（长按）
- 风格选择：单选
- 强度选择：三档
- 复制按钮：一键复制并提示成功
- 历史区：最近3条，可切换查看

[性能与体验]
- 端侧ASR结果返回后立即触发优化
- 优化接口超时提示并允许重试

[安全与合规]
- 不在前端保存密钥
- 不落库存储用户语音与文本

[测试范围]
- 语音录制与ASR结果正常回调
- 优化接口成功与失败处理
- 复制成功提示与内容一致性
- 最近3条结果覆盖逻辑
