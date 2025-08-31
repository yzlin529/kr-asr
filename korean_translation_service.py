#!/usr/bin/env python3
"""
韩语翻译产品 - 交互式服务版本
启动服务后通过命令行交互选择配置
根据product-file.txt优化版本
"""

import whisper
import json
import os
import sys
import glob
from datetime import datetime
from typing import Dict, List, Optional

# 设置路径 - 根据product-file.txt要求
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(CURRENT_DIR, "models")
OUTPUT_BASE_DIR = os.path.join(CURRENT_DIR, "output")

# 确保目录存在
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(OUTPUT_BASE_DIR, exist_ok=True)

class KoreanTranslationService:
    """韩语翻译服务交互式版本"""
    
    def __init__(self):
        """初始化服务"""
        self.asr_model = None
        self.model_size = None
        self.audio_file = None
        self.output_dir = None  # 将根据音频文件名动态设置
        
        print("🎙️" + "=" * 60)
        print(" " * 15 + "韩语翻译产品交互式服务")
        print("=" * 64)
        print("✨ 功能：韩语音频 → 双语SRT字幕")
        print(f"📁 程序目录：{CURRENT_DIR}")
        print(f"📦 模型存储：{MODEL_DIR}")
        print(f"📂 输出目录：{OUTPUT_BASE_DIR}")
    
    def start_service(self):
        """启动交互式服务"""
        try:
            print("\\n🚀 启动韩语翻译服务...")
            
            # 步骤1：选择模型大小
            self.select_model_size()
            
            # 步骤2：选择音频文件
            self.select_audio_file()
            
            # 步骤3：自动设置输出目录（基于音频文件名）
            self.setup_output_directory()
            
            # 步骤4：确认配置
            self.confirm_configuration()
            
            # 步骤5：执行翻译
            self.execute_translation()
            
        except KeyboardInterrupt:
            print("\\n\\n❌ 用户取消操作")
            sys.exit(0)
        except Exception as e:
            print(f"\\n❌ 服务运行错误：{e}")
            sys.exit(1)
    
    def select_model_size(self):
        """交互式选择模型大小"""
        print("\\n" + "=" * 40)
        print("📦 步骤1：选择Whisper模型大小")
        print("=" * 40)
        
        models = {
            "1": {"name": "tiny", "size": "39MB", "speed": "最快", "accuracy": "低", "desc": "快速测试"},
            "2": {"name": "base", "size": "112MB", "speed": "快", "accuracy": "中等", "desc": "推荐开发"},
            "3": {"name": "small", "size": "244MB", "speed": "中等", "accuracy": "高", "desc": "平衡选择"},
            "4": {"name": "medium", "size": "769MB", "speed": "慢", "accuracy": "高", "desc": "高质量"},
            "5": {"name": "large", "size": "1.5GB", "speed": "很慢", "accuracy": "最高", "desc": "专业级"},
            "6": {"name": "large-v3", "size": "1.5GB", "speed": "很慢", "accuracy": "最高", "desc": "最新版本"}
        }
        
        print("可选模型列表：")
        print("-" * 70)
        print(f"{'编号':<4} {'模型':<10} {'大小':<8} {'速度':<6} {'准确度':<6} {'说明':<12}")
        print("-" * 70)
        
        for key, model in models.items():
            print(f"{key:<4} {model['name']:<10} {model['size']:<8} {model['speed']:<6} {model['accuracy']:<6} {model['desc']:<12}")
        
        print("-" * 70)
        print("💡 建议：初次使用选择 '2' (base)，追求质量选择 '6' (large-v3)")
        
        while True:
            try:
                choice = input("\\n请选择模型编号 [1-6] (默认：2): ").strip()
                
                if not choice:
                    choice = "2"  # 默认选择base
                
                if choice in models:
                    selected_model = models[choice]
                    self.model_size = selected_model["name"]
                    
                    print(f"\\n✅ 已选择模型：{selected_model['name']}")
                    print(f"   大小：{selected_model['size']}")
                    print(f"   特点：{selected_model['desc']}")
                    
                    # 检查模型是否存在
                    model_path = os.path.join(MODEL_DIR, f"{self.model_size}.pt")
                    if os.path.exists(model_path):
                        print(f"   📁 模型已存在：{model_path}")
                    else:
                        print(f"   ⬇️ 首次使用将下载到：{model_path}")
                    
                    break
                else:
                    print("❌ 无效选择，请输入1-6之间的数字")
                    
            except Exception as e:
                print(f"❌ 输入错误：{e}")
    
    def select_audio_file(self):
        """交互式选择音频文件"""
        print("\\n" + "=" * 40)
        print("🎵 步骤2：选择音频文件")
        print("=" * 40)
        
        # 扫描当前目录和子目录中的音频文件
        audio_extensions = ['*.wav', '*.mp3', '*.m4a', '*.flac', '*.aac', '*.ogg', '*.wma']
        audio_files = []
        
        print("🔍 扫描音频文件...")
        for ext in audio_extensions:
            # 扫描当前目录
            files = glob.glob(os.path.join(CURRENT_DIR, ext), recursive=False)
            audio_files.extend(files)
            
            # 扫描子目录
            files = glob.glob(os.path.join(CURRENT_DIR, "**", ext), recursive=True)
            audio_files.extend(files)
        
        # 去重并排序，排除output目录中的文件
        audio_files = [f for f in audio_files if not f.startswith(OUTPUT_BASE_DIR)]
        audio_files = sorted(list(set(audio_files)))
        
        if audio_files:
            print(f"\\n📁 找到 {len(audio_files)} 个音频文件：")
            print("-" * 80)
            print(f"{'编号':<4} {'文件名':<40} {'大小':<10} {'路径'}")
            print("-" * 80)
            
            for i, file_path in enumerate(audio_files, 1):
                file_name = os.path.basename(file_path)
                try:
                    file_size = os.path.getsize(file_path)
                    size_str = self._format_file_size(file_size)
                except:
                    size_str = "未知"
                
                # 截断显示长文件名
                display_name = file_name[:37] + "..." if len(file_name) > 40 else file_name
                relative_path = os.path.relpath(file_path, CURRENT_DIR)
                
                print(f"{i:<4} {display_name:<40} {size_str:<10} {relative_path}")
            
            print("-" * 80)
            print("💡 提示：选择编号或输入完整文件路径")
            
            while True:
                try:
                    choice = input(f"\\n请选择音频文件 [1-{len(audio_files)}] 或输入路径: ").strip()
                    
                    if not choice:
                        print("❌ 请输入选择")
                        continue
                    
                    # 尝试作为编号解析
                    try:
                        index = int(choice) - 1
                        if 0 <= index < len(audio_files):
                            self.audio_file = audio_files[index]
                            print(f"\\n✅ 已选择：{os.path.basename(self.audio_file)}")
                            print(f"   路径：{self.audio_file}")
                            break
                        else:
                            print(f"❌ 编号超出范围，请输入1-{len(audio_files)}")
                            continue
                    except ValueError:
                        # 作为文件路径处理
                        if os.path.isabs(choice):
                            file_path = choice
                        else:
                            file_path = os.path.join(CURRENT_DIR, choice)
                        
                        if os.path.exists(file_path):
                            self.audio_file = file_path
                            print(f"\\n✅ 已选择：{os.path.basename(self.audio_file)}")
                            print(f"   路径：{self.audio_file}")
                            break
                        else:
                            print(f"❌ 文件不存在：{file_path}")
                
                except Exception as e:
                    print(f"❌ 选择错误：{e}")
        
        else:
            print("\\n⚠️ 当前目录未找到音频文件")
            print("支持的格式：.wav .mp3 .m4a .flac .aac .ogg .wma")
            
            while True:
                file_path = input("\\n请输入音频文件完整路径: ").strip()
                
                if not file_path:
                    print("❌ 请输入文件路径")
                    continue
                
                if not os.path.isabs(file_path):
                    file_path = os.path.join(CURRENT_DIR, file_path)
                
                if os.path.exists(file_path):
                    self.audio_file = file_path
                    print(f"\\n✅ 已选择：{os.path.basename(self.audio_file)}")
                    break
                else:
                    print(f"❌ 文件不存在：{file_path}")
    
    def setup_output_directory(self):
        """自动设置输出目录 - 根据音频文件名创建子文件夹"""
        print("\\n" + "=" * 40)
        print("📁 步骤3：设置输出目录")
        print("=" * 40)
        
        # 获取音频文件名（不含扩展名）
        audio_basename = os.path.splitext(os.path.basename(self.audio_file))[0]
        
        # 添加时间戳后缀
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        folder_name = f"{audio_basename}_{timestamp}"
        
        # 设置输出目录
        self.output_dir = os.path.join(OUTPUT_BASE_DIR, folder_name)
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        print(f"✅ 输出目录已设置：")
        print(f"   基础目录：{OUTPUT_BASE_DIR}")
        print(f"   子文件夹：{folder_name}")
        print(f"   完整路径：{self.output_dir}")
    
    def confirm_configuration(self):
        """确认配置信息"""
        print("\\n" + "=" * 50)
        print("🔍 步骤4：确认配置")
        print("=" * 50)
        
        print("📋 当前配置信息：")
        print(f"   🎯 模型大小：{self.model_size}")
        print(f"   🎵 音频文件：{os.path.basename(self.audio_file)}")
        print(f"   📁 输出目录：{self.output_dir}")
        
        # 显示预计输出文件
        audio_basename = os.path.splitext(os.path.basename(self.audio_file))[0]
        
        print("\\n📄 将生成的文件：")
        print(f"   • {audio_basename}_bilingual.txt (韩语+中文双语文本)")
        
        print("\\n" + "-" * 50)
        
        while True:
            confirm = input("确认开始处理？[Y/n]: ").strip().lower()
            
            if confirm in ['', 'y', 'yes']:
                print("\\n🚀 开始处理...")
                break
            elif confirm in ['n', 'no']:
                print("\\n❌ 用户取消操作")
                sys.exit(0)
            else:
                print("❌ 请输入 Y 或 n")
    
    def execute_translation(self):
        """执行翻译流程"""
        try:
            print("\\n" + "=" * 60)
            print("⚡ 执行韩语翻译处理")
            print("=" * 60)
            
            # 加载模型
            self._load_model()
            
            # ASR处理
            korean_segments = self._process_asr()
            
            # 翻译处理
            translated_segments = self._process_translation(korean_segments)
            
            # 生成优美的TXT文本
            txt_file = self._generate_beautiful_txt(translated_segments)
            
            # 显示完成信息
            self._show_completion_summary(txt_file)
            
        except Exception as e:
            print(f"\\n❌ 处理失败：{e}")
            raise
    
    def _load_model(self):
        """加载Whisper模型"""
        print("\\n📦 加载Whisper模型...")
        
        try:
            # 设置模型下载路径
            os.environ['WHISPER_CACHE_DIR'] = MODEL_DIR
            
            print(f"   模型：{self.model_size}")
            print(f"   存储路径：{MODEL_DIR}")
            
            # 检查模型文件是否存在
            model_file = os.path.join(MODEL_DIR, f"{self.model_size}.pt")
            if not os.path.exists(model_file):
                print(f"   ⬇️ 首次使用，正在下载模型...")
                print(f"   💡 下载可能需要几分钟，请耐心等待...")
            
            self.asr_model = whisper.load_model(self.model_size, download_root=MODEL_DIR)
            print("   ✅ 模型加载成功！")
            
        except Exception as e:
            print(f"   ❌ 模型加载失败：{e}")
            raise
    
    def _process_asr(self):
        """处理ASR语音识别"""
        print("\\n🎙️ 执行韩语语音识别...")
        
        result = self.asr_model.transcribe(
            self.audio_file,
            language="korean",
            task="transcribe",
            word_timestamps=True,
            verbose=False
        )
        
        korean_segments = []
        for segment in result["segments"]:
            korean_segments.append({
                "id": segment["id"],
                "start": segment["start"],
                "end": segment["end"],
                "korean_text": segment["text"].strip(),
                "confidence": getattr(segment, 'avg_logprob', 0.0)
            })
        
        print(f"   ✅ 识别完成：{len(korean_segments)} 个语音段")
        print(f"   🗣️ 检测语言：{result['language']}")
        
        # 显示前几段预览
        if korean_segments:
            print("   📝 识别预览：")
            for i, seg in enumerate(korean_segments[:3], 1):
                print(f"      {i}. [{seg['start']:.1f}s-{seg['end']:.1f}s] {seg['korean_text']}")
            if len(korean_segments) > 3:
                print(f"      ... (还有 {len(korean_segments)-3} 段)")
        
        return korean_segments
    
    def _process_translation(self, korean_segments):
        """处理韩文翻译"""
        print("\\n🔄 执行韩文翻译...")
        
        # 方案1：尝试轻量级翻译器（推荐）
        try:
            from lightweight_translator import LightweightKoreanTranslator
            
            print("   🚀 使用轻量级翻译器（基于本地词典）...")
            translator = LightweightKoreanTranslator()
            
            # 使用轻量级翻译
            translated_segments = translator.translate_segments(korean_segments)
            
            print(f"   ✅ 轻量级翻译完成：{len(translated_segments)} 个文本段")
            print("   💡 使用扩展词典进行快速翻译，无需下载大型模型")
            
            return translated_segments
            
        except ImportError as e:
            print(f"   ⚠️ 轻量级翻译器导入失败: {e}")
        except Exception as e:
            print(f"   ⚠️ 轻量级翻译器执行失败: {e}")
        
        # 方案2：尝试完整的M2M-100模型翻译
        try:
            from korean_translation_api import KoreanTranslator
            
            print("   📦 尝试使用M2M-100模型...")
            print("   ⏳ 首次使用需要下载约1.5GB模型文件，请耐心等待...")
            
            # 初始化翻译器 - 使用418M模型以保持速度
            translator = KoreanTranslator("418M")
            
            # 使用真实翻译API
            translated_segments = translator.translate_segments(korean_segments)
            
            print(f"   ✅ M2M-100翻译完成：{len(translated_segments)} 个文本段")
            print("   🎯 使用Facebook M2M-100模型进行专业翻译")
            
            return translated_segments
            
        except ImportError as e:
            print(f"   ⚠️ M2M-100模块导入失败: {e}")
            print("   💡 请确保安装了transformers和torch库")
        except RuntimeError as e:
            print(f"   ⚠️ M2M-100模型加载失败: {e}")
            print("   💡 可能原因：网络问题、磁盘空间不足或模型下载失败")
        except Exception as e:
            print(f"   ⚠️ M2M-100翻译失败: {e}")
        
        # 方案3：使用内置的增强模拟翻译（最后备选）
        print("   🔄 切换到内置增强翻译模式...")
        return self._fallback_translation(korean_segments)
    
    def _fallback_translation(self, korean_segments):
        """备用模拟翻译"""
        translated_segments = []
        for segment in korean_segments:
            korean_text = segment["korean_text"]
            chinese_text = self._simulate_translation(korean_text)
            
            translated_segment = segment.copy()
            translated_segment["chinese_text"] = chinese_text
            translated_segments.append(translated_segment)
        
        print(f"   ✅ 模拟翻译完成：{len(translated_segments)} 个文本段")
        return translated_segments
    
    def _simulate_translation(self, korean_text):
        """增强的模拟翻译（实际产品中需要替换为真实翻译API）"""
        # 扩展的韩语翻译词典
        translations = {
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
            
            # 常见名词
            "물": "水",
            "밥": "饭",
            "집": "家",
            "학교": "学校",
            "회사": "公司",
            "친구": "朋友",
            "가족": "家人",
            
            # K-pop/娱乐相关
            "스트레이키스": "Stray Kids",
            "여러분": "大家",
            "팬": "粉丝",
            "음악": "音乐",
            "노래": "歌曲",
            "댄스": "舞蹈",
            "콘서트": "演唱会",
            "무대": "舞台"
        }
        
        # 首先尝试完全匹配
        if korean_text.strip() in translations:
            return translations[korean_text.strip()]
        
        # 尝试部分匹配和替换
        translated_text = korean_text
        match_found = False
        
        for korean, chinese in translations.items():
            if korean in korean_text:
                translated_text = translated_text.replace(korean, chinese)
                match_found = True
        
        # 如果找到部分匹配，返回混合结果
        if match_found:
            return translated_text
        
        # 未找到任何匹配，尝试简单的语言检测
        if self._contains_korean(korean_text):
            return f"[需要翻译: {korean_text}]"
        else:
            # 可能是数字、符号等，直接返回
            return korean_text
    
    def _contains_korean(self, text):
        """检测文本是否包含韩语字符"""
        for char in text:
            # 韩语字符的Unicode范围
            if '\uac00' <= char <= '\ud7af' or '\u1100' <= char <= '\u11ff' or '\u3130' <= char <= '\u318f':
                return True
        return False
    
    def _generate_beautiful_txt(self, segments):
        """生成优美易读的TXT双语文本文件"""
        print("\\n📄 生成优美双语文本...")
        
        audio_basename = os.path.splitext(os.path.basename(self.audio_file))[0]
        txt_file = os.path.join(self.output_dir, f"{audio_basename}_bilingual.txt")
        
        with open(txt_file, 'w', encoding='utf-8') as f:
            for i, segment in enumerate(segments, 1):
                start_time = self._seconds_to_srt_time(segment["start"])
                end_time = self._seconds_to_srt_time(segment["end"])
                korean_text = segment["korean_text"]
                chinese_text = segment["chinese_text"]
                
                # 写入序号和时间戳
                f.write(f"{i}. [{start_time} --> {end_time}]\n")
                
                # 写入韩语原文
                f.write(f"🇰🇷 {korean_text}\n")
                
                # 写入中文翻译
                f.write(f"🇨🇳 {chinese_text}\n")
                
                # 每句结束后空一行分隔
                f.write("\n")
        
        print(f"   ✅ 双语文本已生成：{os.path.basename(txt_file)}")
        print("   📝 格式：美观双语TXT - 序号+时间/韩语/中文，每句间空行分隔")
        
        return txt_file
    
    def _seconds_to_srt_time(self, seconds):
        """转换为SRT时间格式"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
    
    def _show_completion_summary(self, txt_file):
        """显示完成摘要"""
        print("\\n" + "=" * 60)
        print("🎉 韩语翻译处理完成！")
        print("=" * 60)
        
        file_size = self._format_file_size(os.path.getsize(txt_file))
        print("📁 输出文件：")
        print(f"   ✅ {os.path.basename(txt_file)} ({file_size})")
        
        print(f"\\n📂 文件位置：{txt_file}")
        
        print("\\n💡 下一步建议：")
        print("   • 使用文本编辑器查看双语翻译结果")
        print("   • 检查翻译质量，必要时手动调整")
        print("   • 生产环境请集成真实翻译API")
        
        print("\\n✨ 感谢使用韩语翻译产品！")
    
    def _format_file_size(self, size_bytes):
        """格式化文件大小"""
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes/1024:.1f}KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes/(1024*1024):.1f}MB"
        else:
            return f"{size_bytes/(1024*1024*1024):.1f}GB"

def main():
    """主函数"""
    try:
        service = KoreanTranslationService()
        service.start_service()
    except KeyboardInterrupt:
        print("\\n\\n👋 再见！")
    except Exception as e:
        print(f"\\n💥 程序异常：{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()