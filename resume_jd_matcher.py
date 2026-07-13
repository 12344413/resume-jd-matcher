# -*- coding: utf-8 -*-
"""
=============================================================================
  绠€鍘嗕笌鎷涜仒JD鍖归厤鍒嗘瀽宸ュ叿 (Resume JD Matcher)
  鍔熻兘:
    1. 缃戦〉鐣岄潰杈撳叆绠€鍘嗘枃鏈拰鎷涜仒JD鏂囨湰
    2. 璋冪敤 DeepSeek API 杩涜鍒嗘瀽
    3. AI 鑷姩鎻愬彇鏍稿績鎶€鑳姐€佷换鑱岃姹傦紝瀵规瘮缁欏嚭 0-100 鐨勫尮閰嶅垎
    4. 杈撳嚭涓夊潡鍐呭锛氬尮閰嶆妧鑳姐€佺己澶辨妧鑳姐€佹敼杩涘缓璁?
    5. 鑷姩淇濆瓨鍒嗘瀽缁撴灉鍒版湰鍦?match_report.txt
  浣跨敤鏂瑰紡:
    1. 鍦ㄤ笅鏂规浛鎹綘鐨?API_KEY
    2. 杩愯: python resume_jd_matcher.py
    3. 娴忚鍣ㄨ闂?http://127.0.0.1:5000
  渚濊禆: pip install flask openai python-dotenv
=============================================================================
"""
import sys
import sysconfig
# 纭繚 site-packages 浼樺厛浜庡綋鍓嶇洰褰曪紝閬垮厤鏈湴鍚屽悕鐨?idna 绛夌洰褰曞啿绐?
_site_packages = sysconfig.get_path('purelib')
if _site_packages in sys.path:
    sys.path.remove(_site_packages)
sys.path.insert(0, _site_packages)

import os
import datetime
from flask import Flask, request, render_template_string
from openai import OpenAI
from dotenv import load_dotenv


# ========================================
# 閰嶇疆浣犵殑 DeepSeek API Key
# ========================================
# 鏂瑰紡涓€: 鐩存帴鍦ㄨ繖閲屽～鍐欙紙绠€鍗曚絾娉ㄦ剰涓嶈涓婁紶鍒板叕寮€浠撳簱锛?
API_KEY = "sk-f9a15e2aefe0422ba2875f250b2f7361"

# 鍝ㄥ叺鍊? 鐢ㄤ簬鍒ゆ柇鐢ㄦ埛鏄惁鏇挎崲浜嗚嚜宸辩殑 Key
_API_KEY_SENTINEL = "PLACEHOLDER-DEEPSEEK-KEY"

# 鏂瑰紡浜? 浠?.env 鏂囦欢涓鍙栵紙鎺ㄨ崘锛?
# 鍦ㄨ剼鏈悓绾х洰褰曚笅鍒涘缓 .env 鏂囦欢锛屽啓鍏ヤ竴琛?
#   OPENAI_API_KEY=sk-浣犵殑key
# 鑴氭湰浼氳嚜鍔ㄨ鍙?
load_dotenv()

# 浼樺厛璇诲彇 DeepSeek API Key (涔熷吋瀹?OpenAI)
if os.getenv("DEEPSEEK_API_KEY"):
    API_KEY = os.getenv("DEEPSEEK_API_KEY")
elif os.getenv("OPENAI_API_KEY"):
    API_KEY = os.getenv("OPENAI_API_KEY")


# ========================================
# 鍒濆鍖?OpenAI 瀹㈡埛绔?
# ========================================
# 濡傛灉浣跨敤 OpenAI 瀹樻柟 API锛屼娇鐢ㄩ粯璁?base_url
# 濡傛灉浣跨敤绗笁鏂逛唬鐞嗭紝淇敼 base_url 鍗冲彲
client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com",
)


app = Flask(__name__)

# ========================================
# HTML 妯℃澘锛堝唴宓屽湪 Python 涓紝鍗曟枃浠惰繍琛岋級
# ========================================
HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>绠€鍘嗕笌JD鍖归厤鍒嗘瀽</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, "Microsoft YaHei", sans-serif;
            background: #f0f2f5;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            padding: 40px 20px;
        }
        .container {
            max-width: 1000px;
            width: 100%;
            background: #fff;
            border-radius: 12px;
            box-shadow: 0 4px 24px rgba(0,0,0,0.08);
            padding: 40px;
        }
        h1 {
            font-size: 24px;
            color: #1a1a2e;
            margin-bottom: 8px;
        }
        .subtitle {
            color: #666;
            font-size: 14px;
            margin-bottom: 28px;
        }
        .form-row {
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
        }
        .form-group {
            flex: 1;
            display: flex;
            flex-direction: column;
        }
        .form-group label {
            font-weight: 600;
            font-size: 14px;
            color: #333;
            margin-bottom: 6px;
        }
        .form-group textarea {
            height: 300px;
            padding: 12px;
            border: 1px solid #d9d9d9;
            border-radius: 8px;
            font-size: 14px;
            line-height: 1.6;
            resize: vertical;
            font-family: inherit;
            transition: border-color 0.2s;
        }
        .form-group textarea:focus {
            outline: none;
            border-color: #4f46e5;
            box-shadow: 0 0 0 3px rgba(79,70,229,0.1);
        }
        .btn-submit {
            background: #4f46e5;
            color: #fff;
            border: none;
            padding: 12px 36px;
            font-size: 16px;
            font-weight: 600;
            border-radius: 8px;
            cursor: pointer;
            transition: background 0.2s;
            width: 100%;
        }
        .btn-submit:hover { background: #4338ca; }
        .btn-submit:disabled {
            background: #a5b4fc;
            cursor: not-allowed;
        }
        .loading { display: none; text-align: center; margin-top: 20px; color: #666; }
        .loading .spinner {
            display: inline-block;
            width: 20px; height: 20px;
            border: 3px solid #e5e7eb;
            border-top: 3px solid #4f46e5;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
            vertical-align: middle;
            margin-right: 8px;
        }
        @keyframes spin { to { transform: rotate(360deg); } }
        .error {
            background: #fef2f2;
            color: #b91c1c;
            border: 1px solid #fecaca;
            border-radius: 8px;
            padding: 12px 16px;
            margin-top: 20px;
        }
        .result { margin-top: 28px; }
        .score-card {
            text-align: center;
            padding: 24px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            border-radius: 12px;
            color: #fff;
            margin-bottom: 24px;
        }
        .score-number {
            font-size: 56px;
            font-weight: 800;
            line-height: 1;
        }
        .score-label { font-size: 16px; opacity: 0.9; margin-top: 4px; }
        .section {
            background: #f8fafc;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 16px;
        }
        .section h3 {
            font-size: 16px;
            color: #1a1a2e;
            margin-bottom: 12px;
            padding-bottom: 8px;
            border-bottom: 2px solid #e5e7eb;
        }
        .section ul { padding-left: 20px; }
        .section li {
            margin-bottom: 6px;
            line-height: 1.6;
        }
        .matched li::marker { color: #16a34a; }
        .missing li::marker { color: #dc2626; }
        .suggestion li::marker { color: #2563eb; }
        .meta {
            text-align: center;
            margin-top: 24px;
            font-size: 12px;
            color: #999;
        }
        .back-link {
            display: inline-block;
            margin-top: 16px;
            color: #4f46e5;
            text-decoration: none;
            font-size: 14px;
        }
        .back-link:hover { text-decoration: underline; }
        @media (max-width: 640px) {
            .form-row { flex-direction: column; }
            .container { padding: 20px; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>绠€鍘嗕笌鎷涜仒JD鍖归厤鍒嗘瀽</h1>
        <p class="subtitle">杈撳叆绠€鍘嗗拰鑱屼綅鎻忚堪锛孉I 鑷姩鍒嗘瀽鍖归厤搴?/p>

        <form method="POST" action="/" onsubmit="this.querySelector('.loading').style.display='block'; this.querySelector('.btn-submit').disabled=true;">
            <div class="form-row">
                <div class="form-group">
                    <label for="resume">绠€鍘嗘枃鏈?/label>
                    <textarea name="resume" placeholder="璇风矘璐存垨杈撳叆鎮ㄧ殑绠€鍘嗗唴瀹光€︹€? required>{{ resume or '' }}</textarea>
                </div>
                <div class="form-group">
                    <label for="jd">鎷涜仒JD</label>
                    <textarea name="jd" placeholder="璇风矘璐存垨杈撳叆鎷涜仒鑱屼綅鎻忚堪鈥︹€? required>{{ jd or '' }}</textarea>
                </div>
            </div>
            <button type="submit" class="btn-submit">寮€濮嬪垎鏋愬尮閰?/button>
            <div class="loading">
                <span class="spinner"></span> AI 姝ｅ湪鍒嗘瀽涓紝璇风◢鍊欌€︹€?
            </div>
        </form>

        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}

        {% if result %}
        <div class="result">
            <div class="score-card">
                <div class="score-number">{{ result.score }}</div>
                <div class="score-label">鍖归厤寰楀垎锛堟弧鍒?100锛?/div>
            </div>

            <div class="section matched">
                <h3>鍖归厤鐨勬妧鑳?/h3>
                <ul>
                {% for item in result.matched_skills %}
                    <li>{{ item }}</li>
                {% endfor %}
                </ul>
            </div>

            <div class="section missing">
                <h3>缂哄け鐨勬妧鑳?/h3>
                <ul>
                {% for item in result.missing_skills %}
                    <li>{{ item }}</li>
                {% endfor %}
                </ul>
            </div>

            <div class="section suggestion">
                <h3>姹傝亴鏀硅繘寤鸿</h3>
                <ul>
                {% for item in result.suggestions %}
                    <li>{{ item }}</li>
                {% endfor %}
                </ul>
            </div>

            <div class="meta">
                鎶ュ憡宸蹭繚瀛樺埌 <code>match_report.txt</code>
                <br>
                <a href="/" class="back-link">閲嶆柊鍒嗘瀽</a>
            </div>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""


# ========================================
# 鏍稿績鍑芥暟: 璋冪敤 DeepSeek 鍒嗘瀽绠€鍘嗕笌 JD
# ========================================
def analyze_match(resume_text: str, jd_text: str) -> dict:
    """
    璋冪敤 DeepSeek 鐨?Chat Completions API锛?
    璁?AI 鍒嗘瀽绠€鍘嗗拰 JD锛岃繑鍥炵粨鏋勫寲鐨勫尮閰嶇粨鏋溿€?

    鍙傛暟:
        resume_text: 绠€鍘嗘枃鏈?
        jd_text:     鎷涜仒 JD 鏂囨湰

    杩斿洖:
        瀛楀吀锛屽寘鍚?score, matched_skills, missing_skills, suggestions
    """
    # 鏋勫缓 Prompt 鎻愮ず璇?鈥斺€?瑕佹眰 AI 鎸夊浐瀹?JSON 鏍煎紡杩斿洖
    system_prompt = """浣犳槸涓€涓笓涓氱殑绠€鍘嗗尮閰嶅垎鏋愪笓瀹躲€備綘鐨勪换鍔?

1. 浠旂粏闃呰銆愭嫑鑱楯D銆戝拰銆愮畝鍘嗐€戯紝鍒嗘瀽浜岃€呯殑鍖归厤绋嬪害銆?
2. 鎻愬彇 JD 涓殑宀椾綅鏍稿績鎶€鑳藉拰浠昏亴瑕佹眰銆?
3. 涓庣畝鍘嗕腑鐨勭粡鍘嗐€佹妧鑳借繘琛岄€愰」瀵规瘮銆?
4. 缁欏嚭 0-100 鐨勫尮閰嶅垎鏁帮紙鏁存暟锛夛紝骞朵弗鏍兼寜鐓т互涓?JSON 鏍煎紡杈撳嚭缁撴灉銆?

杈撳嚭鏍煎紡锛堝彧杈撳嚭 JSON锛屼笉瑕佸寘鍚叾浠栨枃瀛楁垨 markdown 浠ｇ爜鍧楁爣璁帮級:
{
    "score": 鏁存暟 0-100,
    "matched_skills": ["鎶€鑳?", "鎶€鑳?", ...],
    "missing_skills": ["鎶€鑳?", "鎶€鑳?", ...],
    "suggestions": ["寤鸿1", "寤鸿2", ...]
}

璇勫垎鏍囧噯鍙傝€?
- 90-100: 鏋佸害鍖归厤锛屽嚑涔庡叏绗﹀悎
- 70-89: 姣旇緝鍖归厤锛屽ぇ閮ㄥ垎绗﹀悎
- 50-69: 閮ㄥ垎鍖归厤锛屾湁鎻愬崌绌洪棿
- 30-49: 鍖归厤搴﹁緝浣庯紝澶氫釜鍏抽敭鎶€鑳界己澶?
- 0-29: 涓嶅尮閰嶏紝鏍稿績瑕佹眰鍑犱箮閮戒笉婊¤冻
"""

    user_prompt = f"""銆愭嫑鑱楯D銆?
{jd_text}

銆愮畝鍘嗐€?
{resume_text}

璇蜂弗鏍兼寜鐓?JSON 鏍煎紡杈撳嚭鍒嗘瀽缁撴灉銆?""

    # 璋冪敤 DeepSeek API
    response = client.chat.completions.create(
        model="deepseek-chat",              # 浣跨敤 DeepSeek Chat 妯″瀷
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,             # 杈冧綆娓╁害璁╄緭鍑烘洿绋冲畾鍜屽噯纭?
        max_tokens=2000,             # 鎺у埗杈撳嚭闀垮害
    )

    # 瑙ｆ瀽 AI 杩斿洖鐨?JSON 鍐呭
    import json
    content = response.choices[0].message.content.strip()

    # 灏濊瘯娓呯悊鍙兘鐨?markdown 浠ｇ爜鍧楁爣璁?
    if content.startswith("```"):
        lines = content.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines).strip()

    result = json.loads(content)

    # 纭繚鎵€鏈夊瓧娈甸兘瀛樺湪
    result.setdefault("score", 0)
    result.setdefault("matched_skills", [])
    result.setdefault("missing_skills", [])
    result.setdefault("suggestions", [])

    return result


def save_report(resume_text: str, jd_text: str, result: dict):
    """
    灏嗗垎鏋愮粨鏋滀繚瀛樺埌鏈湴 match_report.txt 鏂囦欢銆?

    鍙傛暟:
        resume_text: 鍘熷绠€鍘嗘枃鏈?
        jd_text:     鍘熷 JD 鏂囨湰
        result:      AI 鍒嗘瀽缁撴灉瀛楀吀
    """
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [
        "=" * 60,
        "     绠€鍘嗕笌鎷涜仒JD鍖归厤鍒嗘瀽鎶ュ憡",
        "=" * 60,
        f"鐢熸垚鏃堕棿: {now}",
        "",
        "-" * 60,
        "銆愭嫑鑱楯D鍐呭銆?,
        "-" * 60,
        jd_text,
        "",
        "-" * 60,
        "銆愮畝鍘嗗唴瀹广€?,
        "-" * 60,
        resume_text,
        "",
        "-" * 60,
        "銆愬尮閰嶅垎鏋愮粨鏋溿€?,
        "-" * 60,
        f"鍖归厤寰楀垎: {result['score']} / 100",
        "",
        "鍖归厤鐨勬妧鑳?",
    ]

    for skill in result["matched_skills"]:
        lines.append(f"   - {skill}")

    lines.extend(["", "缂哄け鐨勬妧鑳?"])
    for skill in result["missing_skills"]:
        lines.append(f"   - {skill}")

    lines.extend(["", "姹傝亴鏀硅繘寤鸿:"])
    for suggestion in result["suggestions"]:
        lines.append(f"   - {suggestion}")

    lines.extend(["", "=" * 60, "鎶ュ憡缁撴潫", "=" * 60])

    with open("match_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"鎶ュ憡宸蹭繚瀛樺埌: {os.path.abspath('match_report.txt')}")


# ========================================
# Flask 璺敱
# ========================================
@app.route("/", methods=["GET", "POST"])
def index():
    """涓婚〉璺敱: GET 鏄剧ず琛ㄥ崟锛孭OST 澶勭悊鍒嗘瀽璇锋眰"""
    if request.method == "GET":
        return render_template_string(HTML_TEMPLATE)

    # 鑾峰彇琛ㄥ崟鎻愪氦鐨勬枃鏈?
    resume_text = request.form.get("resume", "").strip()
    jd_text = request.form.get("jd", "").strip()

    # 绠€鍗曟牎楠?
    if not resume_text or not jd_text:
        return render_template_string(
            HTML_TEMPLATE,
            error="璇峰悓鏃跺～鍐欑畝鍘嗗拰 JD 鍐呭!",
            resume=resume_text,
            jd=jd_text,
        )

    try:
        # 璋冪敤 AI 鍒嗘瀽
        result = analyze_match(resume_text, jd_text)
        # 淇濆瓨鍒版枃浠?
        save_report(resume_text, jd_text, result)
        # 娓叉煋缁撴灉椤甸潰
        return render_template_string(
            HTML_TEMPLATE,
            result=result,
            resume=resume_text,
            jd=jd_text,
        )
    except Exception as e:
        error_msg = f"鍒嗘瀽杩囩▼涓嚭閿欎簡: {str(e)}"
        print(f"閿欒: {error_msg}")
        return render_template_string(
            HTML_TEMPLATE,
            error=error_msg,
            resume=resume_text,
            jd=jd_text,
        )


# ========================================
# 鍚姩鍏ュ彛
# ========================================
if __name__ == "__main__":
    print("=" * 50)
    print("  绠€鍘嗕笌JD鍖归厤鍒嗘瀽宸ュ叿")
    print("=" * 50)
    key_status = "宸查厤缃? if API_KEY != _API_KEY_SENTINEL else "鏈厤缃紙璇峰厛璁剧疆 API Key锛?
    print(f"  DeepSeek API Key 鐘舵€? {key_status}")
    print()
    print("  鍚姩娴忚鍣ㄨ闂? http://127.0.0.1:5000")
    print("  Ctrl+C 鍋滄鏈嶅姟")
    print("=" * 50)
    app.run(debug=True, host="127.0.0.1", port=5000)