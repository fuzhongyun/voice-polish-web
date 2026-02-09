[Project DNA]
将语音输入转为可直接复制的优化文本。

[First Action Path]
用户长按录音 -> 松开生成优化文本 -> 一键复制。

[Technical Constraints]
- Data Model: { Session, Utterance, ASRText, OptimizedText, Style, Strength, ErrorCode }
- State Machine: Session[Idle -> Recording -> Transcribing -> Optimizing -> Ready -> Copied]

[Feature Spec]
1. 语音采集：支持长按录音与松开结束，录音完成即触发转写。
2. 端侧录音：使用浏览器标准 MediaRecorder API 录制音频（兼容主流移动端浏览器）。
3. 云端转写与优化：上传音频至后端，由后端调用 ASR 和 LLM 服务，返回优化后文本。
4. 一键复制：展示优化文本并提供单次点击复制。
5. 结果回溯：保留最近3次结果的文本快照（仅供查看，不恢复设置状态）。

[Not-To-Do List]
- ❌ 账户体系与登录
- ❌ 多设备同步
- ❌ 永久存储用户音频（处理完即焚）
- ❌ AI 推荐与社交分享
- ❌ 个性化模型训练
