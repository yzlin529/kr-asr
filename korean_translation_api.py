#!/usr/bin/env python3
"""
韩语翻译API包装器
提供简单的函数接口，参考ASR模型实现方式
使用Facebook M2M-100模型进行韩语-中文翻译
"""

from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer
import torch
from typing import Dict, List, Optional
import os

class KoreanTranslator:
    """韩语翻译类，参考KoreanASR的实现方式"""
    
    def __init__(self, model_size: str = "418M"):
        """初始化翻译模型
        
        Args:
            model_size: 模型大小 (418M/1.2B)
        """
        self.model_size = model_size
        self.model = None
        self.tokenizer = None
        self._model_name = f"facebook/m2m100_{model_size}"
        self._load_model()
    
    def _load_model(self):
        """加载M2M-100模型"""
        try:
            print(f"加载M2M-100翻译模型: {self.model_size}")
            print(f"模型路径: {self._model_name}")
            print("⏳ 首次使用需要下载模型，请耐心等待...")
            
            # 设置超时和重试机制
            import socket
            socket.setdefaulttimeout(300)  # 5分钟超时
            
            # 加载tokenizer和model
            self.tokenizer = M2M100Tokenizer.from_pretrained(
                self._model_name,
                local_files_only=False,
                timeout=300
            )
            self.model = M2M100ForConditionalGeneration.from_pretrained(
                self._model_name,
                local_files_only=False,
                timeout=300
            )
            
            # 设置设备
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            self.model.to(self.device)
            
            print("✅ 翻译模型加载成功!")
            print(f"使用设备: {self.device}")
            
        except Exception as e:
            print(f"❌ 翻译模型加载失败: {e}")
            print("💡 可能的原因：")
            print("   - 网络连接问题导致模型下载失败")
            print("   - 磁盘空间不足") 
            print("   - 模型文件损坏")
            print("   - transformers版本不兼容")
            print("🔄 将使用备用翻译方案...")
            raise RuntimeError(f"翻译模型加载失败: {e}")
    
    def translate(self, 
                 text: str, 
                 source_lang: str = "ko", 
                 target_lang: str = "zh",
                 max_length: int = 128) -> str:
        """翻译文本
        
        Args:
            text: 需要翻译的文本
            source_lang: 源语言代码 (ko=韩语, zh=中文, en=英语等)
            target_lang: 目标语言代码 (zh=中文, ko=韩语, en=英语等)
            max_length: 最大生成长度
            
        Returns:
            翻译后的文本
        """
        if self.model is None or self.tokenizer is None:
            self._load_model()
        
        try:
            # 设置源语言
            self.tokenizer.src_lang = source_lang
            
            # 编码输入文本
            encoded = self.tokenizer(text, return_tensors="pt").to(self.device)
            
            # 获取目标语言的token id
            forced_bos_token_id = self.tokenizer.get_lang_id(target_lang)
            
            # 生成翻译
            with torch.no_grad():
                generated_tokens = self.model.generate(
                    **encoded,
                    forced_bos_token_id=forced_bos_token_id,
                    max_length=max_length,
                    num_beams=5,
                    no_repeat_ngram_size=2,
                    do_sample=True,
                    temperature=0.7
                )
            
            # 解码翻译结果
            translated_text = self.tokenizer.batch_decode(
                generated_tokens, skip_special_tokens=True
            )[0]
            
            return translated_text.strip()
            
        except Exception as e:
            print(f"翻译失败: {e}")
            return f"[翻译错误: {text}]"
    
    def translate_korean_to_chinese(self, korean_text: str) -> str:
        """韩语翻译成中文的便捷方法"""
        return self.translate(korean_text, "ko", "zh")
    
    def translate_chinese_to_korean(self, chinese_text: str) -> str:
        """中文翻译成韩语的便捷方法"""
        return self.translate(chinese_text, "zh", "ko")
    
    def translate_batch(self, 
                       texts: List[str], 
                       source_lang: str = "ko", 
                       target_lang: str = "zh") -> List[str]:
        """批量翻译文本"""
        translated_texts = []
        
        for text in texts:
            translated = self.translate(text, source_lang, target_lang)
            translated_texts.append(translated)
        
        return translated_texts
    
    def translate_segments(self, 
                          segments: List[Dict],
                          text_key: str = "korean_text",
                          output_key: str = "chinese_text") -> List[Dict]:
        """翻译分段文本，参考ASR的segments格式"""
        translated_segments = []
        
        print(f"开始翻译 {len(segments)} 个文本段...")
        
        for i, segment in enumerate(segments, 1):
            if text_key in segment:
                korean_text = segment[text_key]
                chinese_text = self.translate_korean_to_chinese(korean_text)
                
                # 创建新的segment
                new_segment = segment.copy()
                new_segment[output_key] = chinese_text
                translated_segments.append(new_segment)
                
                print(f"完成 {i}/{len(segments)}: {korean_text} -> {chinese_text}")
            else:
                # 如果没有指定的文本键，直接复制原segment
                translated_segments.append(segment.copy())
        
        print("✅ 批量翻译完成!")
        return translated_segments
    
    def get_supported_languages(self) -> List[str]:
        """获取支持的语言列表"""
        if self.tokenizer is None:
            self._load_model()
        
        # M2M-100支持的语言代码（部分）
        supported_langs = [
            "ko",  # 韩语
            "zh",  # 中文
            "en",  # 英语
            "ja",  # 日语
            "ar",  # 阿拉伯语
            "de",  # 德语
            "fr",  # 法语
            "es",  # 西班牙语
            "it",  # 意大利语
            "pt",  # 葡萄牙语
            "ru",  # 俄语
            "hi",  # 印地语
            "th",  # 泰语
            "vi",  # 越南语
            "id",  # 印度尼西亚语
            "ms",  # 马来语
            "tl",  # 菲律宾语
            "sw",  # 斯瓦希里语
        ]
        
        return supported_langs

# 简单的函数接口，参考ASR模块的设计
def translate_korean_to_chinese(text: str, model_size: str = "418M") -> str:
    """简单的韩文翻译中文函数"""
    translator = KoreanTranslator(model_size)
    return translator.translate_korean_to_chinese(text)

def translate_chinese_to_korean(text: str, model_size: str = "418M") -> str:
    """简单的中文翻译韩文函数"""
    translator = KoreanTranslator(model_size)
    return translator.translate_chinese_to_korean(text)

def translate_korean_segments(segments: List[Dict], model_size: str = "418M") -> List[Dict]:
    """翻译韩语segments，与ASR输出格式兼容"""
    translator = KoreanTranslator(model_size)
    return translator.translate_segments(segments)

# 使用示例
if __name__ == "__main__":
    # 创建翻译实例
    translator = KoreanTranslator("418M")
    
    # 测试翻译功能
    test_korean = "안녕하세요"
    test_chinese = "你好"
    
    print("🔄 测试韩语翻译...")
    print(f"原文 (韩语): {test_korean}")
    result1 = translator.translate_korean_to_chinese(test_korean)
    print(f"译文 (中文): {result1}")
    
    print("\n🔄 测试中文翻译...")
    print(f"原文 (中文): {test_chinese}")
    result2 = translator.translate_chinese_to_korean(test_chinese)
    print(f"译文 (韩语): {result2}")
    
    print("\n✅ 韩语翻译API已准备就绪!")
    print("使用方法:")
    print("  translator = KoreanTranslator('418M')")
    print("  chinese = translator.translate_korean_to_chinese('안녕하세요')")
    print("  korean = translator.translate_chinese_to_korean('你好')")
    
    # 显示支持的语言
    langs = translator.get_supported_languages()
    print(f"\n🌍 支持的语言代码: {', '.join(langs[:10])}...")