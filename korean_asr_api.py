#!/usr/bin/env python3
"""
韩语ASR API包装器
提供简单的函数接口
"""

import whisper
import json
from typing import Dict, List, Optional

class KoreanASR:
    """韩语自动语音识别类"""
    
    def __init__(self, model_size: str = "base"):
        """初始化ASR模型
        
        Args:
            model_size: 模型大小 (tiny/base/small/medium/large/large-v3)
        """
        self.model_size = model_size
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """加载Whisper模型"""
        try:
            print(f"加载Whisper模型: {self.model_size}")
            self.model = whisper.load_model(self.model_size)
            print("✅ 模型加载成功!")
        except Exception as e:
            raise RuntimeError(f"模型加载失败: {e}")
    
    def transcribe(self, 
                   audio_file: str, 
                   language: str = "korean",
                   task: str = "transcribe",
                   word_timestamps: bool = True) -> Dict:
        """转录音频文件
        
        Args:
            audio_file: 音频文件路径
            language: 语言代码 (korean/ko)
            task: 任务类型 (transcribe/translate)
            word_timestamps: 是否包含词级时间戳
            
        Returns:
            包含转录结果的字典
        """
        if self.model is None:
            self._load_model()
        
        result = self.model.transcribe(
            audio_file,
            language=language,
            task=task,
            word_timestamps=word_timestamps
        )
        
        return result
    
    def get_text(self, audio_file: str) -> str:
        """获取纯文本转录结果"""
        result = self.transcribe(audio_file)
        return result["text"].strip()
    
    def get_segments(self, audio_file: str) -> List[Dict]:
        """获取分段转录结果"""
        result = self.transcribe(audio_file)
        return result["segments"]
    
    def transcribe_to_srt(self, audio_file: str, output_file: str = None):
        """转录并生成SRT字幕文件"""
        result = self.transcribe(audio_file)
        
        if output_file is None:
            output_file = audio_file.rsplit('.', 1)[0] + '_korean.srt'
        
        # 生成SRT格式
        srt_content = []
        for i, segment in enumerate(result["segments"], 1):
            start_time = self._seconds_to_srt_time(segment["start"])
            end_time = self._seconds_to_srt_time(segment["end"])
            text = segment["text"].strip()
            
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(text)
            srt_content.append("")  # 空行
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(srt_content))
        
        print(f"💾 SRT字幕文件已保存: {output_file}")
        return output_file
    
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """将秒数转换为SRT时间格式"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"

# 简单的函数接口
def transcribe_korean(audio_file: str, model_size: str = "base") -> Dict:
    """简单的韩语转录函数"""
    asr = KoreanASR(model_size)
    return asr.transcribe(audio_file)

def korean_audio_to_text(audio_file: str, model_size: str = "base") -> str:
    """韩语音频转文本"""
    asr = KoreanASR(model_size)
    return asr.get_text(audio_file)

def korean_audio_to_srt(audio_file: str, model_size: str = "base") -> str:
    """韩语音频转SRT字幕"""
    asr = KoreanASR(model_size)
    return asr.transcribe_to_srt(audio_file)

# 使用示例
if __name__ == "__main__":
    # 创建ASR实例
    asr = KoreanASR("base")
    
    # 示例用法（需要实际的音频文件）
    # result = asr.transcribe("test_audio.wav")
    # text = asr.get_text("test_audio.wav")
    # srt_file = asr.transcribe_to_srt("test_audio.wav")
    
    print("韩语ASR API已准备就绪！")
    print("使用方法:")
    print("  asr = KoreanASR('base')")
    print("  text = asr.get_text('audio.wav')")
    print("  asr.transcribe_to_srt('audio.wav')")
