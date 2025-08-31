#!/usr/bin/env python3
"""
翻译功能测试脚本
测试Korean Translation API的功能
"""

from korean_translation_api import KoreanTranslator, translate_korean_to_chinese

def test_basic_translation():
    """测试基本翻译功能"""
    print("=" * 50)
    print("🧪 测试基本翻译功能")
    print("=" * 50)
    
    # 测试数据
    test_cases = [
        "안녕하세요",           # 你好
        "감사합니다",           # 谢谢
        "죄송합니다",           # 对不起
        "안녕히 가세요",        # 再见
        "좋습니다",             # 很好
        "오늘 날씨가 좋습니다",  # 今天天气很好
        "한국어를 공부하고 있습니다", # 我在学习韩语
    ]
    
    try:
        translator = KoreanTranslator("418M")
        
        for i, korean_text in enumerate(test_cases, 1):
            print(f"\\n{i}. 测试翻译:")
            print(f"   韩语: {korean_text}")
            
            chinese_text = translator.translate_korean_to_chinese(korean_text)
            print(f"   中文: {chinese_text}")
            
        print("\\n✅ 基本翻译测试完成!")
        
    except Exception as e:
        print(f"❌ 翻译测试失败: {e}")

def test_segment_translation():
    """测试分段翻译功能，模拟ASR输出"""
    print("\\n" + "=" * 50)
    print("🧪 测试分段翻译功能")
    print("=" * 50)
    
    # 模拟ASR输出的segments格式
    test_segments = [
        {
            "id": 0,
            "start": 0.0,
            "end": 2.5,
            "korean_text": "안녕하세요",
            "confidence": 0.95
        },
        {
            "id": 1,
            "start": 2.5,
            "end": 5.0,
            "korean_text": "오늘 날씨가 좋습니다",
            "confidence": 0.92
        },
        {
            "id": 2,
            "start": 5.0,
            "end": 7.5,
            "korean_text": "감사합니다",
            "confidence": 0.98
        }
    ]
    
    try:
        translator = KoreanTranslator("418M")
        
        print("\\n📝 原始segments:")
        for segment in test_segments:
            print(f"   [{segment['start']:.1f}s-{segment['end']:.1f}s] {segment['korean_text']}")
        
        # 翻译segments
        translated_segments = translator.translate_segments(test_segments)
        
        print("\\n📄 翻译后segments:")
        for segment in translated_segments:
            print(f"   [{segment['start']:.1f}s-{segment['end']:.1f}s]")
            print(f"   🇰🇷 {segment['korean_text']}")
            print(f"   🇨🇳 {segment['chinese_text']}")
            print()
        
        print("✅ 分段翻译测试完成!")
        
    except Exception as e:
        print(f"❌ 分段翻译测试失败: {e}")

def test_batch_translation():
    """测试批量翻译功能"""
    print("\\n" + "=" * 50)
    print("🧪 测试批量翻译功能")
    print("=" * 50)
    
    korean_texts = [
        "안녕하세요",
        "감사합니다",
        "좋은 하루 되세요",
        "한국어 공부는 어려워요"
    ]
    
    try:
        translator = KoreanTranslator("418M")
        
        print("\\n📝 批量翻译输入:")
        for i, text in enumerate(korean_texts, 1):
            print(f"   {i}. {text}")
        
        # 批量翻译
        chinese_texts = translator.translate_batch(korean_texts)
        
        print("\\n📄 批量翻译结果:")
        for korean, chinese in zip(korean_texts, chinese_texts):
            print(f"   🇰🇷 {korean}")
            print(f"   🇨🇳 {chinese}")
            print()
        
        print("✅ 批量翻译测试完成!")
        
    except Exception as e:
        print(f"❌ 批量翻译测试失败: {e}")

def test_simple_function():
    """测试简单函数接口"""
    print("\\n" + "=" * 50)
    print("🧪 测试简单函数接口")
    print("=" * 50)
    
    try:
        korean_text = "안녕하세요, 반갑습니다"
        print(f"\\n📝 测试文本: {korean_text}")
        
        # 使用简单函数
        result = translate_korean_to_chinese(korean_text)
        print(f"📄 翻译结果: {result}")
        
        print("\\n✅ 简单函数接口测试完成!")
        
    except Exception as e:
        print(f"❌ 简单函数测试失败: {e}")

def main():
    """主测试函数"""
    print("🚀 开始翻译API测试...")
    
    try:
        # 测试各个功能
        test_basic_translation()
        test_segment_translation() 
        test_batch_translation()
        test_simple_function()
        
        print("\\n" + "=" * 60)
        print("🎉 所有翻译测试完成!")
        print("=" * 60)
        print("💡 提示: 如果遇到网络问题，模型下载可能需要一些时间")
        print("📚 如需更高质量翻译，可以使用1.2B模型:")
        print("   translator = KoreanTranslator('1.2B')")
        
    except Exception as e:
        print(f"\\n💥 测试过程中发生错误: {e}")

if __name__ == "__main__":
    main()