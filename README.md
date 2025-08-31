# 韩语翻译产品

## 产品概述

这是一个辅助韩语翻译人员进行视频翻译的产品，能够将韩语音频转换为韩语和中文的双语字幕。

### 核心功能

1. **ASR模块**: 通过ASR模型将韩语音频输出为韩文，并标注时间戳
2. **翻译模块**: 通过翻译模型将每一句韩语翻译成中文
3. **字幕生成**: 输出优美易读的双语SRT字幕文件

## 快速开始

### 安装依赖
```bash
pip install openai-whisper transformers sentencepiece torch
# 或者使用requirements.txt安装所有依赖
pip install -r requirements.txt
```

### 启动服务
```bash
python korean_translation_service.py
```

程序会引导您完成：
1. **选择模型大小** - tiny/base/small/medium/large/large-v3
2. **选择音频文件** - 自动扫描或手动输入路径  
3. **自动设置输出** - 基于音频文件名在output文件夹创建子目录
4. **确认配置** - 预览将生成的文件
5. **执行处理** - 自动完成ASR+翻译+字幕生成

## 文件说明

- `korean_translation_service.py` - 主程序（交互式服务）
- `korean_asr_api.py` - ASR API包装器
- `korean_translation_api.py` - 翻译API包装器（新增）
- `models/` - Whisper模型存储目录
- `product-file.txt` - 产品定义文档

## 翻译模型

该项目现在集成了 **Facebook M2M-100** 翻译模型：

- **模型来源**: Facebook AI Research
- **支持语言**: 100种语言，包括韩语(ko)和中文(zh)
- **模型大小**: 
  - 418M版本（推荐，速度较快）
  - 1.2B版本（质量更高，速度较慢）
- **特点**: 直接韩文-中文翻译，无需通过英文转换

## 输出格式

- **双语SRT字幕** (韩文+中文，优美格式，每句话分行展示)
- 输出位置：`./output/音频文件名_时间戳/` 子文件夹中

## 模型选择

| 模型 | 大小 | 速度 | 准确度 | 推荐用途 |
|------|------|------|--------|----------|
| tiny | 39M | 最快 | 低 | 快速测试 |
| base | 74M | 快 | 中等 | 开发调试 |
| small | 244M | 中等 | 高 | 平衡选择 |
| medium | 769M | 慢 | 高 | 高质量需求 |
| large-v3 | 1550M | 最慢 | 最高 | 生产环境 |

---

*基于OpenAI Whisper构建，本地部署，完全免费*