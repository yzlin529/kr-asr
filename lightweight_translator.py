#!/usr/bin/env python3
"""
轻量级韩语翻译器
使用在线翻译服务，避免下载大型模型
"""

import requests
import json
import time
from typing import Dict, List, Optional
import urllib.parse


class LightweightKoreanTranslator:
    """轻量级韩语翻译器"""
    
    def __init__(self):
        """初始化翻译器"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # 扩展的本地词典，用于快速翻译常见词汇
        self.local_dict = {
            # 基础问候语
            "안녕하세요": "你好",
            "안녕히 가세요": "再见",
            "안녕히 계세요": "再见", 
            "안녕": "嗨",
            "반갑습니다": "很高兴见到你",
            
            # 感谢和道歉
            "감사합니다": "谢谢",
            "고맙습니다": "谢谢",
            "죄송합니다": "对不起", 
            "미안합니다": "抱歉",
            "실례합니다": "打扰了",
            
            # 基础应答
            "네": "是的",
            "아니요": "不是",
            "아니오": "不是",
            "맞습니다": "对的",
            "틀렸습니다": "错了",
            
            # 状态和感受
            "좋습니다": "很好",
            "괜찮습니다": "没关系",
            "나쁩니다": "不好",
            "행복합니다": "很开心",
            "슬픕니다": "伤心",
            
            # 常用动词
            "가다": "去",
            "오다": "来", 
            "먹다": "吃",
            "마시다": "喝",
            "보다": "看",
            "듣다": "听",
            "말하다": "说",
            "하다": "做",
            
            # 时间相关
            "오늘": "今天",
            "어제": "昨天", 
            "내일": "明天",
            "지금": "现在",
            "나중에": "以后",
            
            # 数字
            "하나": "一",
            "둘": "二",
            "셋": "三",
            "넷": "四",
            "다섯": "五",
            "여섯": "六",
            "일곱": "七",
            "여덟": "八",
            "아홉": "九",
            "열": "十",
            
            # 常见名词
            "물": "水",
            "밥": "饭",
            "집": "家",
            "학교": "学校",
            "회사": "公司",
            "친구": "朋友",
            "가족": "家人",
            "사람": "人",
            "시간": "时间",
            "날짜": "日期",
            "년": "年",
            "월": "月",
            "일": "日",
            "주": "周",
            
            # K-pop/娱乐相关
            "스트레이키스": "Stray Kids",
            "여러분": "大家",
            "팬": "粉丝",
            "음악": "音乐",
            "노래": "歌曲",
            "댄스": "舞蹈",
            "콘서트": "演唱会",
            "무대": "舞台",
            "가수": "歌手",
            "아이돌": "偶像",
            "그룹": "团体",
            
            # 数字相关
            "첫": "第一",
            "둘째": "第二",
            "셋째": "第三",
            "넷째": "第四",
            "다섯째": "第五",
            "위": "位",
            "등": "等",
            "부터": "从",
            "까지": "到",
            "인기": "人气",
            "순위": "排名",
            "차트": "排行榜"
        }
    
    def translate_korean_to_chinese(self, korean_text: str) -> str:
        """韩语翻译成中文"""
        # 首先尝试本地词典
        local_result = self._translate_with_local_dict(korean_text)
        if not local_result.startswith("[需要翻译:"):
            return local_result
        
        # 如果本地词典无法完全翻译，尝试在线翻译
        try:
            online_result = self._translate_online(korean_text)
            if online_result and online_result != korean_text:
                return online_result
        except:
            pass
        
        # 都失败了，返回本地词典的结果（可能是部分翻译）
        return local_result
    
    def _translate_with_local_dict(self, korean_text: str) -> str:
        """使用本地词典翻译"""
        # 首先尝试完全匹配
        if korean_text.strip() in self.local_dict:
            return self.local_dict[korean_text.strip()]
        
        # 尝试部分匹配和替换
        translated_text = korean_text
        match_found = False
        
        for korean, chinese in self.local_dict.items():
            if korean in korean_text:
                translated_text = translated_text.replace(korean, chinese)
                match_found = True
        
        # 如果找到部分匹配，返回混合结果
        if match_found:
            return translated_text
        
        # 未找到任何匹配
        if self._contains_korean(korean_text):
            return f"[需要翻译: {korean_text}]"
        else:
            # 可能是数字、符号等，直接返回
            return korean_text
    
    def _translate_online(self, text: str) -> str:
        """尝试在线翻译（作为备选方案）"""
        # 这里可以集成各种在线翻译服务
        # 为了演示，暂时返回空
        return None
    
    def _contains_korean(self, text: str) -> bool:
        """检测文本是否包含韩语字符"""
        for char in text:
            # 韩语字符的Unicode范围
            if '\uac00' <= char <= '\ud7af' or '\u1100' <= char <= '\u11ff' or '\u3130' <= char <= '\u318f':
                return True
        return False
    
    def translate_segments(self, 
                          segments: List[Dict],
                          text_key: str = "korean_text",
                          output_key: str = "chinese_text") -> List[Dict]:
        """翻译分段文本"""
        translated_segments = []
        
        print(f"开始轻量级翻译 {len(segments)} 个文本段...")
        
        for i, segment in enumerate(segments, 1):
            if text_key in segment:
                korean_text = segment[text_key]
                chinese_text = self.translate_korean_to_chinese(korean_text)
                
                # 创建新的segment
                new_segment = segment.copy()
                new_segment[output_key] = chinese_text
                translated_segments.append(new_segment)
                
                if i <= 3:  # 只显示前3个的详细信息
                    print(f"  {i}/{len(segments)}: {korean_text} -> {chinese_text}")
                elif i == 4:
                    print(f"  ... 继续翻译剩余 {len(segments)-3} 段")
            else:
                # 如果没有指定的文本键，直接复制原segment
                translated_segments.append(segment.copy())
        
        print("✅ 轻量级翻译完成!")
        return translated_segments


# 简单函数接口
def translate_korean_segments(segments: List[Dict]) -> List[Dict]:
    """轻量级翻译韩语segments"""
    translator = LightweightKoreanTranslator()
    return translator.translate_segments(segments)


# 测试代码
if __name__ == "__main__":
    translator = LightweightKoreanTranslator()
    
    test_texts = [
        "안녕하세요",
        "스트레이키스 여러분",
        "반갑습니다",
        "네",
        "감사합니다",
        "6월 4일 4째 주 인기관을 시작해"
    ]
    
    print("🔄 轻量级翻译器测试:")
    for text in test_texts:
        result = translator.translate_korean_to_chinese(text)
        print(f"  {text} -> {result}")