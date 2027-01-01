import os
import shutil
import glob
import json
import requests
import re
import sys
import html
from datetime import datetime
from playwright.sync_api import sync_playwright

# 💡 --dry-run: 生成結果をoutput/dry_run/に隔離し、note_status.jsonや
# 本番のoutput/・アーカイブ移動に一切影響させない検証モード
DRY_RUN = "--dry-run" in sys.argv

OLLAMA_URL = "http://localhost:11434/api/generate"

# --- Robust Agent Placement ---
TOC_MODEL = "qwen2.5-coder:14b"
WRITER_MODEL = "gemma4:12b"
REVIEWER_MODEL = "qwen2.5-coder:14b"
HOOK_MODEL = "qwen2.5-coder:14b"
INSIGHT_MODEL = "qwen2.5-coder:14b"
LINK_MODEL = "qwen2.5-coder:14b"

# 💡 モデルが「データが空/不十分」として本来の出力ではなく拒否・確認の
# 返答をしてきた場合に検出するためのマーカー。英語("Please provide...")
# だけでなく日本語での丁寧な拒否("申し訳ございません...")も実例を確認済み
REFUSAL_MARKERS = [
    "Please provide",
    "please provide",
    "申し訳ございません",
    "申し訳ありません",
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_SUBDIR = "output/dry_run" if DRY_RUN else "output"
STATUS_FILE = (
    os.path.join(BASE_DIR, "output/dry_run/note_status.json")
    if DRY_RUN
    else os.path.join(BASE_DIR, "note_status.json")
)
PAYWALL_MARKER = "<!-- PAYWALL -->"

def call_llm(model_name: str, prompt: str, num_predict: int = 4000, num_ctx: int = 8192, num_gpu: int = None) -> str:
    payload = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "think": False,  # 💡 思考トレースがnum_predictを食い尽くすのを防ぐ
        "options": {
            "temperature": 0.6,
            "num_predict": num_predict,
            "num_ctx": num_ctx
        }
    }
    # 💡 重いモデル（27Bなど）でOOMを防ぐため、num_gpuが指定されている場合はオプションに含める
    if num_gpu is not None:
        payload["options"]["num_gpu"] = num_gpu

    try:
        res = requests.post(OLLAMA_URL, json=payload, timeout=600)
        res.raise_for_status()
        response_text = res.json().get("response", "").strip()
        if any(marker in response_text for marker in REFUSAL_MARKERS):
            return ""
        return response_text
    except Exception as e:
        print(f"❌ LLM Error ({model_name}): {e}")
        return ""

def load_status():
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, "r", encoding="utf-8") as f:
            try: return json.load(f)
            except json.JSONDecodeError: return {}
    return {}

def save_status(data):
    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def split_raw_items(raw_content: str) -> list:
    """Stage1の生データを個別の要約に分割する。新形式は専用の境界トークン
    <<<CURATOR_ITEM_BOUNDARY>>>で区切られているが、2026-10-04より前に
    生成された既存ファイルは旧形式("---"区切り)のままなので両対応する。
    旧形式のまま新トークンだけで分割すると、1ファイル全体が1件の要約と
    誤認識され、無関係な複数記事の内容が1つの記事に混入する事故につながる。"""
    if "<<<CURATOR_ITEM_BOUNDARY>>>" in raw_content:
        parts = raw_content.split("<<<CURATOR_ITEM_BOUNDARY>>>")
    else:
        parts = re.split(r"\n+\s*---\s*\n+", raw_content)
    return [s.strip() for s in parts if s.strip()]

def get_active_raw_file():
    raw_dir = os.path.join(BASE_DIR, "../output/raw")
    status = load_status()
    raw_files = sorted(
        glob.glob(os.path.join(raw_dir, "output_prex_posts_*.md")),
        key=os.path.getmtime,
        reverse=True
    )
    for latest_file in raw_files:
        basename = os.path.basename(latest_file)
        with open(latest_file, "r", encoding="utf-8") as f:
            items = split_raw_items(f.read())
        if basename not in status:
            status[basename] = {}
        if any(not status[basename].get(str(i), {}).get("note_used", False) for i in range(len(items))):
            return latest_file, items, status
    return None, [], status

# 💡 簡体字中国語でしか使われない(日本語の漢字としては存在しない)文字の一部。
# 網羅的ではなく、実際に生成記事で混入が確認された文字を中心にした経験的リスト。
# 新しい混入パターンが見つかったら追加すること(QUBO記事で"扩散"を確認、2026-10-05。
# "渗"をARTEXX記事で確認、2026-10-14。"总"をMLExpert記事で確認、2026-10-17。
# "编"をREA-Prompts記事で確認、2026-10-24)。
# ⚠️ "没"は誤検知だったため2026-11-09に削除: 日本語でも常用漢字として
# 「没入」「没頭」「水没」等で日常的に使われるため、簡体字専用ではない
# (LiveFoley記事で「没入型アプリケーション」が3回連続で誤って不合格に
# なり、本文全体が生成失敗フォールバック文に置き換わる事故の原因だった)
# "构"をLiveFoley記事(再生成分)の目次「架构要素」で確認、2026-11-09。
# "态"をプラトン的表現仮説記事の「多模态」(正: マルチモーダル)で確認、2026-11-13。
# "场"をVibe-Trading記事の「市场」(正: 市場)で確認、2026-11-20。
# "耦"は厳密には簡体字専用ではないが、現代日本語では実質的に使われない字で、
# PGX記事の「解耦」(中国語の「デカップリング」、正: デカップリング)で確認、2026-11-21
SIMPLIFIED_CHINESE_ONLY_CHARS = "扩这们还很什传审渗总编视为创构态场耦"

# 💡 2026-11-21導入: 文脈を問わず常に誤りである(他の正当な意味を持たない)
# 既知の誤変換・誤字のみを登録する。文脈依存の誤用(同じ語が別の文脈では正しい、
# 例: "インジェクション"はSQLインジェクション等では正しい単語だが"Ingestion"の
# 訳語としては誤り)はここに含めないこと — 固定辞書による置換はそうした
# ケースを安全に扱えないため、Agentツールによる監査に残す(2026-11-20の
# linter導入検討時にユーザーと合意した方針)
KNOWN_BAD_TERMS = {
    "カレキュレーション": "キュレーション",  # AI供給チェーン記事, 2026-11-20
    "インフェリエンス": "インファレンス(または推論)",  # yogurt記事2026-11-14、CADMAGEDDON/LuthorSQL記事2026-11-19
    "フルダブルクセス": "フルデュプレックス",  # Kezek記事, 2026-11-20
    "強化学慮学習過程": "強化学習過程",  # MRPD記事, 2026-11-20
    "トークン接頭辞言": "トークン接頭辞",  # MRPD記事, 2026-11-20
    "インパリケーション": "インプリケーション",  # 2026-11-29/30 誤変換, 3件
    "浮角": "浮上",  # 2026-11-29 誤変換
    "基理": "基盤",  # 2026-11-29 誤変換
    "サプライズ拡張技術": "ImageAct技術(または画像アクション拡張)",  # 2026-12-01, 複数件
    "監督モジュール": "ImageAct(画像ベース監督技術)",  # 2026-12-01, 同一概念の訳語分裂
    "ハネス": "ハーネス",  # 2026-12-01 長音符脱落誤変換
    "ダイレクトパリティ": "ダイレクトプリファレンス",  # 2026-12-01 訳語誤り
    "主な得点": "主要なポイント",  # 2026-12-01 誤訳
    "ドリブト": "ドリフト",  # 2026-12-02 誤変換
    "多モータル": "多モーダル",  # 2026-12-02 表記ゆれ
    "アテンション重数": "アテンション重み",  # 2026-12-02 誤変換
    "マチアベリアヌ": "マキャベリアン",  # 2026-12-03 誤変換
    "メソッドology": "メソドロジー",  # 2026-12-04 破損混成語
    "スペクキュレーション": "スペクュレーション",  # 2026-12-04 表記ゆれ
    "启示": "啓示",  # 2026-12-02 簡体字中国語混入
    "改进": "改善",  # 2026-12-03 簡体字中国語混入
    "リンforcement": "Reinforcement",  # 2026-12-02 破損日英混成語
    "グrounded": "Grounded",  # 2026-12-04 破損カタカナ混成語
    "インフェンス": "インファレンス",  # 2026-12-05 片仮名誤変換
    "知感": "知覚",  # 2026-12-05 漢字誤変換
    "MiniX-M4": "MiniMax-M4",  # 2026-12-05 固有名詞誤変換
    "アーチテクチャ": "アーキテクチャ",  # 2026-12-12 長音符脱落誤変換
    "应用": "応用",  # 2026-12-12 簡体字中国語混入
    "チェーン・オブ・サスペンション": "チェーン・オブ・ソート",  # 2027-01-02 誤訳
    "チェーンオブサス": "チェーン・オブ・ソート",  # 2027-01-02 破損誤訳
    "飽重点": "飽和点",  # 2027-01-02 漢字誤変換
    "見落れる": "見落とされる",  # 2027-01-02 活用形誤り
    "逆工": "リバースエンジニアリング",  # 2027-01-02 片仮名誤訳
}

def has_known_bad_term(text: str) -> list:
    """KNOWN_BAD_TERMSに登録された既知の誤変換が含まれていないか確認する
    (フラグのみ、ここでは置換しない)。"""
    return [bad for bad in KNOWN_BAD_TERMS if bad in text]

def has_foreign_script_mixed(text: str) -> bool:
    """日本語の文章に韓国語(ハングル)・簡体字中国語・キリル文字の単語が
    混入していないか検出する。実例: Gemmaが「にもかかわらず」の代わりに
    韓国語"불구하고"を、「拡散」の代わりに簡体字"扩散"を出力した事故、
    および「アダプティビティ」の代わりにキリル文字混じりの
    "アドапティビティ"を出力した事故(UNITAS記事、2026-10-14)が確認されている。"""
    if re.search(r"[가-힣]", text):  # ハングル
        return True
    if re.search(r"[а-яА-ЯёЁ]", text):  # キリル文字
        return True
    if any(ch in text for ch in SIMPLIFIED_CHINESE_ONLY_CHARS):
        return True
    return False

def is_japanese_text(text: str, min_ratio: float = 0.3) -> bool:
    """モデルが日本語化の指示を無視し、英語のまま(または丸ごと英訳して)
    返すケースを検出する。韓国語・簡体字中国語の単語混入も不合格にする。"""
    if not text:
        return False
    if has_foreign_script_mixed(text):
        return False
    if has_known_bad_term(text):
        return False
    japanese_chars = re.findall(r"[぀-ヿ一-鿿]", text)
    return (len(japanese_chars) / len(text)) >= min_ratio

def strip_duplicate_intro(draft_body: str) -> str:
    """Gemmaが「タイトル/目次を繰り返すな」という指示を無視し、本文冒頭に
    TOCと同じタイトル・目次・得られることリストを再掲することがある。
    見出し記号(#)が無い箇条書きだけのケース(feder-cr/dots記事、2026-10-05)、
    見出し付きのタイトル+目次を丸ごと2回繰り返すケース(SkyCraft記事、
    2026-10-06)の両方に対応する汎用的な重複検出。

    Step A: 1行目とまったく同じ行が先頭60行以内に再度現れる限り、そこまでを
    繰り返し取り除く(タイトルが2回・3回と連続して繰り返されるケースに対応)。
    Step B: 残った1コピー分の「タイトル+目次」ブロックも、本当の最初の
    本文セクション見出しまでスキップする("目次"という文字列を手がかりに、
    その後に続く番号付きリストの終わりまでをイントロとみなす)。
    Step C: 上記どちらにも引っかからないケース(タイトルの2回出現も"目次"
    という文字列も無く、「この記事で得られること」相当の箇条書きだけが
    本文冒頭に漏れて残るケース、Backburner/POLAR記事、2026-10-07)への
    フォールバック。本文の正しい開始位置は必ず番号付きセクション見出しで
    ある不変条件を使い、それより前の行を種類を問わず(タイトル/目次/
    箇条書き)すべて切り落とす。この関数はlint_markdown()より前(見出しが
    まだ"#"/"##"のMarkdown形式のまま、"■"に変換される前)に呼ばれるため、
    検出パターンは"#+"と"■"の両方を許容する(2026-10-07、初版は"■"のみを
    見ていたため常に素通りしていた)。
    💡 2026-11-16: 見出し検出パターンは当初"見出し記号+番号"(例: "■ 1. ...")
    必須だったが、現行のStep2プロンプトは実際のセクション見出しに番号を
    付けない(番号付きリストは「目次」内の案内文だけ)ため、本文中のどの
    見出しにも一度もマッチせずsection_idxが常にNoneになり、このフォール
    バックが実質的に死んでいた(EgoX/Unbundling Multimodal Vision Encoding
    /FFmpeg-GUI-Editor-Windows記事で確認)。番号必須条件を外し、見出し記号の
    直後に何らかの文字がある行全般にマッチするよう一般化した。"""
    stripped = draft_body.strip()
    if not stripped:
        return stripped

    while True:
        lines = stripped.splitlines()
        if not lines:
            break
        first_line = lines[0].strip()
        if not first_line:
            break
        dup_idx = None
        for i in range(1, min(len(lines), 60)):
            if lines[i].strip() == first_line:
                dup_idx = i
                break
        if dup_idx is None:
            break
        stripped = "\n".join(lines[dup_idx:]).strip()

    lines = stripped.splitlines()
    toc_idx = None
    for i, line in enumerate(lines[:15]):
        if "目次" in line:
            toc_idx = i
            break
    if toc_idx is not None:
        j = toc_idx + 1
        while j < len(lines):
            s = lines[j].strip()
            if not s or s.startswith('・') or re.match(r'^\d+[\.\、]', s):
                j += 1
                continue
            break
        if 0 < j < len(lines):
            stripped = "\n".join(lines[j:]).strip()

    lines = stripped.splitlines()
    section_idx = None
    for i, line in enumerate(lines[:30]):
        s = line.strip()
        if re.match(r'^(?:#+|■)\s*\S', s):
            # 💡 2026-11-19: 見出し検出を2026-11-16に一般化した副作用で、
            # draft_body自身が「■ この記事で得られること」や「■ 目次」の
            # 見出しテキストまで(箇条書きだけでなく)丸ごと繰り返すケース
            # (LLaM/ViRA/ATI/CADMAGEDDON記事等で確認、2026-11-19)で、その
            # 重複見出し自体がsection_idx=0としてマッチしてしまい、
            # 「すでに正しい位置から始まっている」と誤判定して本来の
            # 重複除去が素通りしていた。イントロ由来の見出しは本当の
            # 最初の本文セクションとして採用せず、次の見出しを探し続ける
            if '得られること' in s or re.match(r'^(?:#+|■)\s*目次\s*$', s):
                continue
            section_idx = i
            break
    if section_idx is not None and section_idx > 0:
        stripped = "\n".join(lines[section_idx:]).strip()

    return stripped

def strip_duplicate_heading(text: str, keywords: list) -> str:
    """モデルが、テンプレート側で既に挿入済みの見出しをもう一度自分で
    書いてしまうことがある(「現場での具体的インパクトと適用場面」が
    2回連続で出る事故を実例で確認)。先頭行がkeywordsのいずれかを含む
    短い行(見出しらしきもの)なら取り除く。"""
    stripped = text.strip()
    first_line, sep, rest = stripped.partition("\n")
    if sep and len(first_line) <= 40 and any(k in first_line for k in keywords):
        return rest.strip()
    return stripped

def insert_paywall_smartly(text: str) -> str:
    if PAYWALL_MARKER in text:
        return text
    
    lines = text.split('\n')
    h2_indices = [i for i, line in enumerate(lines) if line.startswith('## ') or line.startswith('■ ')]
    
    if len(h2_indices) >= 3:
        target_idx = int(len(h2_indices) * 0.7)
        if target_idx == 0: target_idx = 1
        insert_line_idx = h2_indices[target_idx]
        lines.insert(insert_line_idx, f"\n{PAYWALL_MARKER}\n")
        return "\n".join(lines)
    else:
        paragraphs = text.split('\n\n')
        if len(paragraphs) > 3:
            insert_idx = int(len(paragraphs) * 0.7)
            paragraphs.insert(insert_idx, f"\n{PAYWALL_MARKER}\n")
            return "\n\n".join(paragraphs)
        else:
            paragraphs.append(f"\n{PAYWALL_MARKER}\n")
            return "\n\n".join(paragraphs)

def lint_markdown(text: str) -> str:
    if not text:
        return ""

    parts = text.split(PAYWALL_MARKER)
    sanitized_parts = []

    for part in parts:
        t = part
        
        # 1. Fix duplicated numbering (e.g., "2. 2. " or "3.3. ")
        t = re.sub(r'(?m)^\s*(\d+)[\.\s]+\1\.\s+', r'\1. ', t)
        
        # 2. Convert Markdown headers to ■
        # 💡 "#"の直後にスペースが無い行("#LLM #Python"等のハッシュタグ行)は
        # 見出しではないので変換しない。\s*だと0文字にもマッチしてしまい、
        # ハッシュタグ1つ目の"#"まで誤って消してしまう事故があったため\s+に変更
        # 💡 さらに、```で囲まれたコードブロック内は変換対象から除外する。
        # モデルがPythonの"# コメント"を含むコード例をコードフェンス無しで
        # 出力した場合、この除外がないとコメント行が全部■に変換され、
        # コード例が壊れる事故が実際に発生した(QUBO記事で確認)
        # 💡 2026-10-11: 閉じられていない(奇数個の)```が1つでもあると、旧来の
        # 真偽値トグル方式ではそれ以降の行が全部「コードフェンス内」と誤認され、
        # 残り全ての見出しが■に変換されない事故が発生した(idx3記事で確認)。
        # マーカー行をペアで数え、閉じていない末尾のマーカーは除外対象にしない
        # (正しく閉じたペアの内側だけをコードブロックとみなす)方式に変更した
        lines = t.splitlines()
        fence_line_indices = [i for i, line in enumerate(lines) if line.strip().startswith('```')]
        if len(fence_line_indices) % 2 == 1:
            fence_line_indices = fence_line_indices[:-1]
        in_fence = [False] * len(lines)
        for i in range(0, len(fence_line_indices), 2):
            for j in range(fence_line_indices[i], fence_line_indices[i + 1] + 1):
                in_fence[j] = True
        processed_lines = []
        for i, line in enumerate(lines):
            if not in_fence[i] and re.match(r'^#+\s+', line):
                processed_lines.append(re.sub(r'^#+\s+', '■ ', line))
            else:
                processed_lines.append(line)
        t = "\n".join(processed_lines)
        
        # --- 🛡️ 追加: LaTeXの数式（$R_{AI}$など）のアンダースコア崩れを防ぐ置換 ---
        t = re.sub(r'\$([A-Za-z0-9]+)_([A-Za-z0-9]+)\$', r'\1_\2', t)
        # 💡 2026-11-12: 上の置換はアンダースコア付き（$X_Y$）専用で、$t$・$N$・
        # $t+1$・$O(N^2)$のような単純な変数/式は素通りしていた(Contrastive
        # Discovery記事・B3記事で確認、$O(N^2)$は2026-11-01にも既出)。残った
        # $...$ペアを汎用的に剥がす(ドル記号のみ除去し中身は保持)。1行につき
        # 短い式のみを対象にし、"$5,000の予算"のような閉じ$が無い通貨表記は
        # マッチしないため誤爆しない
        t = re.sub(r'\$([^\$\n]{1,40})\$', r'\1', t)
        # -----------------------------------------------------------------

        # 3. Remove bold formatting syntax
        t = t.replace('**', '')

        # 💡 2026-10-18: 太字(**)は除去していたが、単一アスタリスクのイタリック
        # 記法(*text*)は一度も除去対象になっておらず、note.comのプレーンテキスト
        # 編集ではイタリックとして解釈されず"*"がそのまま表示される事故が実際に
        # 発生した(Uncharted PCポート記事のタイトル・本文・免責事項で確認)。
        # **の除去が先に完了しているため、ここで安全に単一*ペアだけを剥がせる
        t = re.sub(r'\*([^*\n]+)\*', r'\1', t)

        # 💡 2026-10-12: モデルが本文中でリポジトリ名やAPI名等をインラインコード
        # 記法(`name`)で装飾することがあり、除去しないとnote.com公開後も
        # バッククォートがそのまま表示される(GridCraft記事で`Vec`/`Send`/`Sync`が
        # 残る事故を確認)。タイトル行は既にpublish_to_note*.py側で別途除去済みだが、
        # 本文側はここで除去する。コードフェンス内の装飾は既にstep5で
        # フェンス自体が丸ごと除去されるため、ここは本文全体に対して行ってよい
        t = re.sub(r'`([^`\n]+)`', r'\1', t)

        # 💡 2026-10-12: 「参考リンク」セクション(part_links)にはMarkdownリンク
        # 構文"[text](url)"を素のURLへ変換する処理(re.sub(r'\[([^\]]*)\]\((https?://[^\s)]+)\)', r'\2', part_links))
        # が既にあったが、本文中(例: 「リポジトリとアクセス方法」のような
        # セクション)にモデルが同じ構文で書いたリンクはここでは対象外だった。
        # relink_urls_in_editor()は本文中に素のURL文字列が存在することを前提に
        # exact=Trueでテキスト検索するため、"[url](url)"のまま残ると検索が
        # 一致せずリンク化に失敗する(Operaフレームワーク記事で確認、
        # 本文に"[https://...](https://...)"が残ったまま公開される事故が発生した)。
        # 本文全体に対しても同じ変換を適用する
        t = re.sub(r'\[([^\]]*)\]\((https?://[^\s)]+)\)', r'\2', t)

        # 4. Convert bullet points to ・
        t = re.sub(r'(?m)^\s*[\*\-]\s+', '・ ', t)
        
        # 5. Remove code block fences
        t = re.sub(r'```[a-zA-Z]*\n?', '', t)
        
        sanitized_parts.append(t.strip())

    result = f"\n\n{PAYWALL_MARKER}\n\n".join(sanitized_parts)
    result = re.sub(r'\n{3,}', '\n\n', result)
    result = dedupe_repeated_headings(result)
    return result.strip()

def dedupe_repeated_headings(text: str) -> str:
    """同じ見出し行(■ ...)が記事内に2回以上出現したら、2回目以降の見出し行だけを
    削除する(見出しの下の本文はそのまま残す)。strip_duplicate_heading()は
    「セクション先頭行」だけを対象にしているため、モデルが見出しの前に
    導入文を書いてから同じ見出しを繰り返すケース(先頭行ではない)を
    検出できない事故が実際に発生した(anything2explainer記事で確認、2026-10-05)。"""
    seen = set()
    out_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith('■ ') and len(stripped) <= 60:
            if stripped in seen:
                continue
            seen.add(stripped)
        out_lines.append(line)
    return "\n".join(out_lines)

def generate_eyecatch(title: str, output_image_path: str):
    html_content = f"""
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                margin: 0;
                width: 1920px;
                height: 1006px;
                background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                padding: 120px 140px;
                box-sizing: border-box;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                color: #f8fafc;
            }}
            .badge {{
                background: #3b82f6;
                color: white;
                font-size: 28px;
                font-weight: 600;
                padding: 12px 28px;
                border-radius: 10px;
                width: fit-content;
                letter-spacing: 0.05em;
            }}
            .title {{
                font-size: 72px;
                font-weight: 800;
                line-height: 1.35;
                color: #ffffff;
                margin: 0;
                display: -webkit-box;
                -webkit-line-clamp: 3;
                -webkit-box-orient: vertical;
                overflow: hidden;
            }}
            .footer {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                border-top: 1px solid rgba(255, 255, 255, 0.15);
                padding-top: 36px;
            }}
            .brand {{
                font-size: 32px;
                font-weight: 700;
                color: #94a3b8;
                letter-spacing: 0.05em;
            }}
        </style>
    </head>
    <body>
        <div class="badge">TECHNICAL INSIGHT</div>
        <div class="title">{html.escape(title)}</div>
        <div class="footer">
            <div class="brand">Local LLM & MLOps Pipeline</div>
        </div>
    </body>
    </html>
    """
    
    temp_html = os.path.join(BASE_DIR, "output", "temp_eyecatch.html")
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1006})
        page.goto(f"file://{os.path.abspath(temp_html)}")
        page.screenshot(path=output_image_path)
        browser.close()
        
    if os.path.exists(temp_html):
        os.remove(temp_html)
    print(f"🖼️ Eyecatch image generated: {output_image_path}")

def main():
    print("=== Note Article Generator v2.6 (Auto Batch Mode) ===")
    if DRY_RUN:
        print(
            "🧪 DRY RUN MODE: output goes to `output/dry_run/`, and "
            "`note_status.json` / the real raw-file archive are NOT "
            "touched. Only ONE item will be processed, then the script stops."
        )

    while True:
        latest_file, items, status = get_active_raw_file()
        if not items:
            print("ℹ️ No active raw files found. All items processed!")
            break

        basename = os.path.basename(latest_file)
        available = [(i, t) for i, t in enumerate(items) if not status[basename].get(str(i), {}).get("note_used", False)]

        if not available:
            if DRY_RUN:
                print("🧪 DRY RUN: would archive a fully-consumed raw file here. Skipping.")
                break
            archive_dir = os.path.join(BASE_DIR, "../output/raw/archive_note_used")
            os.makedirs(archive_dir, exist_ok=True)
            archive_path = os.path.join(archive_dir, basename)
            if os.path.exists(latest_file):
                shutil.move(latest_file, archive_path)
                print(f"📦 Fully consumed. Moved {basename} to archive.")
            continue

        orig_idx, selected_text = available[0]
        preview = selected_text.split('\n')[0][:70]
        print(f"\n🚀 Auto Processing: (Item #{orig_idx + 1}) {preview}...")

        # --- Step 1: Specific Title & TOC (qwen2.5-coder:14b -> num_gpu=22でCPUオフロード併用) ---
        intro_prompt = f"""
Generate a catchy, specific Japanese technical article title containing proper nouns (tool names, repositories, or frameworks) from the raw data, followed by takeaways and a table of contents.
[Strict Rules]
1. Do NOT use generic titles like "自動プロンプトコーディングエージェントスキル". Include specific names (e.g., repository or framework names).
2. Translate everything into natural Japanese.
3. Output ONLY the Markdown format below, with no extra conversational text or labels.

# [Specific Catchy Title with Proper Nouns]

## この記事で得られること
- [Takeaway 1]
- [Takeaway 2]
- [Takeaway 3]

## 目次
1. [Section 1 Name]
2. [Section 2 Name]
3. [Section 3 Name]

Raw Data:
{selected_text}
"""
        print(f"💡 Step 1: Generating specific title and TOC with {TOC_MODEL}...")
        part_intro = call_llm(TOC_MODEL, intro_prompt, num_gpu=22)
        # 💡 コーダー系モデル(qwen2.5-coder)が、コード例ではないTOCブロック全体を
        # ```markdownフェンスで丸ごと囲んで返すことがある(2026-10-16確認、同じ
        # raw dataで再現テストしたところ2/2回再現)。この場合、lint_markdown()の
        # フェンス保護ロジックが(コード保護としては正しい動作のまま)TOC内の
        # タイトル・見出しの■変換まで止めてしまい、"#"/"##"が未変換のまま
        # note.comに公開される事故が実際に発生した。TOCは見出し変換が必須の
        # プレーンテキストなので、ここで囲みフェンスだけを剥がす
        if part_intro:
            part_intro = re.sub(r'^```[a-zA-Z]*\n?', '', part_intro.strip())
            part_intro = re.sub(r'\n?```$', '', part_intro).strip()
        if not part_intro or not is_japanese_text(part_intro):
            part_intro = "# 技術解説記事\n\n## この記事で得られること\n- 最新ツールの解説\n- アーキテクチャの理解\n- 実装への応用\n\n## 目次\n1. 概要\n2. 仕組み\n3. まとめ"

        # --- Step 2: Body Generation (gemma4:12b はVRAMに余裕で入るのでnum_gpu指定なし) ---
        body_writer_prompt = f"""
Write a comprehensive, deep-dive Japanese technical article based on the raw data.
[Strict Rules]
1. Professional engineering Japanese only. No English sentences. Do NOT mix in Korean, Chinese, or any other non-Japanese language words or characters, even for a single word.
2. CRITICAL: You MUST use the exact section headings defined in the [Target Table of Contents] below, and you MUST prefix EVERY section heading with "### " (three hash symbols followed by a space) — never output a heading as plain text without this prefix. Do NOT invent your own headings.
3. Do NOT repeat the Title or Table of Contents. Output ONLY the body sections starting directly from the first heading.
4. Provide deep explanations for every section. Ensure high volume and detail.
5. If you include any code, command, or config snippet, wrap it in a triple-backtick fenced code block (e.g. ```python ... ```). Never start a line inside such a snippet with "# " as a section heading — that line-start pattern is reserved for real Markdown headings elsewhere in the article.
6. CRITICAL: If the raw data hedges a claim (words like "likely", "probably", "appears to", "suggests", "may"), you MUST preserve that uncertainty in Japanese (e.g. "〜と考えられる", "〜と推測される", "〜とみられる"). Do NOT state a hedged claim as a flat, definitive fact. This applies to every section, not just the author's-perspective one.
7. CRITICAL: The title (the first line of [Target Table of Contents] below) already contains a Japanese translation of this article's key technical term(s)/concept name(s). Whenever you refer to that same concept anywhere in the body (including section headings, prose, and the 筆者の視点 section), you MUST reuse that exact same Japanese wording. Do NOT invent or switch to a different translation for a concept that the title has already named in Japanese.

[Self-Check Before Output]
Before finalizing your response, re-read your own draft and verify both of the following, revising if either fails:
- Every section heading is prefixed with "### " (no heading was written as plain text without it).
- No hedged claim from the raw data (words like "likely", "probably", "appears to", "suggests", "may", "expected to") has been flattened into a definitive, unhedged statement anywhere in the body.

[Target Table of Contents]
{part_intro}

Raw Data:
{selected_text}
"""
        print(f"🤖 Step 2: Generating deep-dive body matching TOC with {WRITER_MODEL}...")
        draft_body = call_llm(WRITER_MODEL, body_writer_prompt, num_predict=3000)
        if not draft_body or not is_japanese_text(draft_body):
            # 💡 以前はここで生の英語ソース(selected_text)にフォールバックして
            # いたため、記事本文の半分が未翻訳の英語のまま公開される事故が
            # 実際に発生した(2026-10-05、Answer Me with HTML記事)。
            # 「とりあえず何か返す」ではなく、まず専用の翻訳プロンプトで
            # 救済を試み、それも失敗した場合のみ安全な日本語の定型文に
            # フォールバックする(生英語を返す経路を完全に廃止)
            print("⚠️ Step 2 output failed Japanese check. Retrying with a dedicated translation fallback...")
            translate_prompt = f"""
Translate the following English technical text into natural, professional Japanese.
[Strict Rules]
1. Output ONLY the Japanese translation. No English sentences.
2. Do not summarize or omit content; translate the full text.

Text:
{selected_text}
"""
            draft_body = call_llm(REVIEWER_MODEL, translate_prompt, num_predict=3000)
            if not draft_body or not is_japanese_text(draft_body):
                draft_body = "この記事の自動生成に失敗しました。元データを日本語化できなかったため、本文は省略しています。"
        draft_body = strip_duplicate_intro(draft_body)

        # --- Step 3: Review (qwen2.5-coder:14b -> num_gpu=22) ---
        reviewer_prompt = f"""
Refine the following Japanese technical article draft for professional tone and grammar.
[Strict Rules]
1. Fix literal translations. Ensure smooth engineering phrasing.
2. Do NOT truncate or summarize. Output the full text.
3. Output ONLY the refined Markdown.

Draft:
{draft_body}
"""
        print(f"🧐 Step 3: Reviewing with {REVIEWER_MODEL}...")
        part_body = call_llm(REVIEWER_MODEL, reviewer_prompt, num_predict=3000, num_gpu=22)
        if not part_body or not is_japanese_text(part_body):
            part_body = draft_body
        
        part_body = insert_paywall_smartly(part_body)

        # --- Step 4: Hook Optimizer (qwen2.5-coder:14b -> num_gpu=22) ---
        print(f"🪝 Step 4: Optimizing Paywall Cliffhanger with {HOOK_MODEL}...")
        parts = part_body.split(PAYWALL_MARKER)
        free_text = parts[0].strip()
        paid_text = parts[1].strip() if len(parts) > 1 else ""

        free_paragraphs = free_text.split("\n\n")
        if len(free_paragraphs) > 0:
            target_paragraph = free_paragraphs[-1]
            # 💡 以前は「重大な技術的ボトルネックや未解決の謎を強調しろ」と
            # 指示していたが、元のパラグラフにそのような記述が無い場合、
            # モデルが「クリティカルなボトルネックが発見されました」等を
            # 断定的に創作する事故が実データで確認された(2026-10-05)。
            # 新規の主張を作らせず、既存の内容を言い切らずに終わらせる
            # (サスペンス)だけに絞ることでハルシネーションを防ぐ
            hook_prompt = f"""
Rewrite the following paragraph to end on a suspenseful, unfinished note right before a paywall in a technical article, so the reader wants to keep reading.
[Strict Rules]
- Do NOT invent any new fact, problem, "bottleneck", or "discovery" that is not already stated in the original paragraph below. Only rephrase or trim the EXISTING content.
- End with a dramatic but factually-empty transition like "なぜなら——" or "そのアーキテクチャの全貌は──", cutting off right after restating something already true in the paragraph (never introducing anything new).
- Output ONLY the rewritten Japanese paragraph.

Original paragraph:
{target_paragraph}
"""
            optimized_hook = call_llm(HOOK_MODEL, hook_prompt, num_predict=1000, num_gpu=22)
            if optimized_hook and is_japanese_text(optimized_hook):
                free_paragraphs[-1] = optimized_hook
                free_text = "\n\n".join(free_paragraphs)

        # --- Step 5: Field Impact (qwen2.5-coder:14b -> num_gpu=22) ---
        # 💡 本文(part_body)を渡さず生データだけから生成していたため、本文と
        # ほぼ同じ内容を焼き直すだけの重複セクションになっていた(実例で確認)。
        # 本文を踏まえた上で「本文にはない新しい切り口」を明示的に要求する
        # 💡 以前は「コスト・工数・競合比較」という4カテゴリの箇条書きを
        # 明示的に要求していたが、本文に存在しない具体的な数値や架空の
        # 利用事例(例:「医療現場での会話で実際に使われている」)を
        # 自信満々に創作する事故が実データで多発した(2026-10-05、監査
        # Workflowで6記事中5記事がこのパターンで不合格になった実例)。
        # 「深掘り自体をやめる」のではなく、断定を避けた推測・類推・
        # 問いかけのトーンに変えることで、創作のリスクを抑えつつ
        # 読み応えのある考察を残す設計にした
        insight_prompt = f"""
以下は、ある技術記事の本文です。この本文の内容を踏まえ、読者が「自分の仕事や興味にどう関係しそうか」を考えるきっかけになる、筆者自身の視点からのひとことコメントを書いてください。

[厳守事項]
1. 本文で既に説明されている内容をそのまま言い換えたり要約したりしないでください。
2. ここは断定的な分析ではなく「推測・考察」の欄です。具体的な数値(コスト、工数、導入期間、売上効果など)や、実在しない具体的な利用事例(例:「〜という医療現場での会話で実際に使われている」)を創作しないでください。
3. 代わりに、「〜かもしれない」「〜という問いが残る」「似た発想は〇〇にも見られる」のような、断定を避けた推測・類推・問いかけの形で書いてください。
4. 2〜3段落程度の自然な分量にしてください。メリット・コスト・競合比較などのカテゴリ別の箇条書きは不要です。
5. 出力は日本語の本文段落のみとし、Markdown見出しは使わないでください。

[本文]
{part_body}

[元データ(参考)]
{selected_text}
"""
        print(f"💡 Step 5: Generating author's perspective with {INSIGHT_MODEL}...")
        # 💡 本文全体をプロンプトに含めるため、デフォルトのnum_ctx(8192)では
        # 本文が長い記事だと収まらない恐れがあるので拡張しておく
        part_insight = call_llm(INSIGHT_MODEL, insight_prompt, num_ctx=16384, num_gpu=22)
        if not part_insight or not is_japanese_text(part_insight):
            part_insight = "この技術が既存の取り組みとどう関係しうるか、まだ見えていない部分も多いかもしれない。"
        else:
            part_insight = strip_duplicate_heading(part_insight, ["筆者の視点", "現場", "インパクト", "適用場面"])

        # --- Step 6: Link Extraction ---
        link_prompt = f"""
Extract the exact official URLs (Hugging Face, ArXiv, GitHub) from the raw data.
[Strict Rules]
1. Output ONLY the raw URLs, one URL per line.
2. Do NOT include any site names, bullet points, or markdown link syntax. Just the pure URL strings.

Raw Data:
{selected_text}
"""
        print(f"🔗 Step 6: Extracting links with {LINK_MODEL}...")
        part_links = call_llm(LINK_MODEL, link_prompt, num_predict=1000)
        # 💡 「素のURLのみ」と指示しても、モデルがMarkdownリンク構文
        # [text](url) で返すことがある(リンクテキストが空だと note.com上で
        # "[]()" という壊れた表示になる実例を確認)。素のURLに変換しておく
        part_links = re.sub(r'\[([^\]]*)\]\((https?://[^\s)]+)\)', r'\2', part_links)

        # --- Step 6.5: Hashtag Generation ---
        hashtag_prompt = f"""
Generate 3 relevant technical hashtags in Japanese or English (e.g., #Python #LLM #AI) based on the raw data.
[Strict Rules]
1. Output ONLY the hashtags separated by spaces (e.g., "#LLM #Python #MCP").
2. No extra text or explanations.

Raw Data:
{selected_text}
"""
        print(f"🏷️ Step 6.5: Generating hashtags with {LINK_MODEL}...")
        part_hashtags = call_llm(LINK_MODEL, hashtag_prompt, num_predict=200).strip()
        if not part_hashtags:
            part_hashtags = "#LLM #Python #AI"

        # --- Step 7: Linting & Assembly ---
        print(f"🧹 Step 7: Linting and assembling final article...")
        
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")

        final_raw = (
            f"{part_intro}\n\n"
            f"{free_text}\n\n"
            f"{PAYWALL_MARKER}\n\n"
            f"{paid_text}\n\n"
            f"### 筆者の視点\n\n"
            f"{part_insight}\n\n"
            f"### 参考リンク\n\n"
            f"{part_links}\n\n"
            f"{part_hashtags}"
        )
        final_article = lint_markdown(final_raw)

        os.makedirs(os.path.join(BASE_DIR, OUTPUT_SUBDIR), exist_ok=True)
        out_path = os.path.join(BASE_DIR, f"{OUTPUT_SUBDIR}/note_article_{ts}.md")

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(final_article)

        status[basename][str(orig_idx)] = {
            "note_used": True,
            "generated_at": ts,
            "generated_file": out_path
        }
        save_status(status)
        print(f"💾 Saved Final Article: {out_path}")

        if DRY_RUN:
            print(
                "🧪 Dry run complete. Review the output above/in "
                f"`{OUTPUT_SUBDIR}/`, then delete that folder when done - "
                "it's gitignored and never touched by production runs."
            )
            break

    print("✅ All batch generation tasks completed successfully!")

if __name__ == "__main__":
    main()
