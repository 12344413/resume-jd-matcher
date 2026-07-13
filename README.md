# 简历与招聘JD匹配分析工具

一个基于 DeepSeek / OpenAI API 的简历与职位描述匹配分析工具，带有简洁的 Web 界面。

## 功能

- 输入简历文本和招聘 JD 文本，AI 自动分析匹配度
- 输出 0-100 的匹配分数
- 展示匹配的技能、缺失的技能、求职改进建议三大板块
- 自动保存分析报告到本地 match_report.txt
- 支持 DeepSeek API（默认）和 OpenAI API 双模式

## 快速开始

### 1. 安装依赖

pip install flask openai python-dotenv

### 2. 配置 API Key

方式一（推荐）：在同级目录创建 .env 文件：

DEEPSEEK_API_KEY=sk-你的key

方式二：直接修改脚本中的 API_KEY 变量。

### 3. 运行

python resume_jd_matcher.py

浏览器访问 http://127.0.0.1:5000 即可使用。

## 切换回 OpenAI

修改 resume_jd_matcher.py 中的 base_url 和 model 参数即可：

将 base_url 改为 https://api.openai.com/v1，model 改为 gpt-4o。

## 依赖

- Python 3.8+
- Flask
- openai (OpenAI Python SDK)
- python-dotenv
