"""Claude API service for AI analysis and reply generation."""

import json
from dataclasses import dataclass
from enum import Enum

import anthropic

from app.core.config import settings


class Sentiment(str, Enum):
    """Sentiment classification."""

    ANGRY = "angry"
    DISSATISFIED = "dissatisfied"
    REQUEST = "request"
    NORMAL = "normal"


class Urgency(str, Enum):
    """Urgency level."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Category(str, Enum):
    """Review category."""

    SERVICE = "service"
    PRODUCT = "product"
    DELIVERY = "delivery"
    PRICE = "price"
    OTHER = "other"


@dataclass
class AnalysisResult:
    """Result of review analysis."""

    sentiment: Sentiment
    urgency: Urgency
    risk_flag: bool
    category: Category
    tokens_used: int


@dataclass
class GeneratedReplies:
    """Generated replies result."""

    replies: list[str]
    tokens_used: int
    model: str
    prompt: str


# Analysis prompt template
ANALYSIS_PROMPT = """あなたは口コミ・コメント分析の専門家です。以下の口コミを分析してください。

口コミ内容:
{content}

プラットフォーム: {platform}
投稿者: {author_name}
{star_rating_info}

以下のJSON形式で回答してください:
{{
    "sentiment": "angry" | "dissatisfied" | "request" | "normal",
    "urgency": "high" | "medium" | "low",
    "risk_flag": true | false,
    "category": "service" | "product" | "delivery" | "price" | "other"
}}

分析基準:
- sentiment:
  - angry: 強い怒りや不満を表現している
  - dissatisfied: 不満はあるが怒りほど強くない
  - request: 質問や要望、改善提案
  - normal: 肯定的または中立的なコメント

- urgency:
  - high: 即座の対応が必要（クレーム、返品要求など）
  - medium: 数日以内の対応が望ましい
  - low: 通常の返信ペースで問題ない

- risk_flag: SNS炎上リスクがある場合はtrue

- category: コメントの主な内容カテゴリ

JSONのみを回答してください。"""

# Reply generation prompt template
REPLY_PROMPT = """あなたは店舗の口コミ返信担当です。以下の口コミに対する返信案を3つ生成してください。

口コミ内容:
{content}

プラットフォーム: {platform}
投稿者: {author_name}
感情分析: {sentiment}
緊急度: {urgency}
炎上リスク: {risk_flag}

返信トーン: {tone}
絵文字使用: {emoji_enabled}

トーン説明:
- soft: 柔らかく親しみやすい表現
- casual: カジュアルでフレンドリーな表現
- polite: 丁寧で礼儀正しい表現
- formal: フォーマルでビジネスライクな表現

以下のJSON形式で3つの返信案を生成してください:
{{
    "replies": [
        "返信案1",
        "返信案2",
        "返信案3"
    ]
}}

注意事項:
- 各返信は100〜200文字程度
- 誠意を持った対応を心がける
- 炎上リスクがある場合は特に慎重な表現を使用
- 絵文字使用がtrueの場合は適切な絵文字を含める
- JSONのみを回答してください"""


def _get_client() -> anthropic.Anthropic:
    """Get Anthropic client."""
    if not settings.CLAUDE_API_KEY:
        raise ValueError("CLAUDE_API_KEY is not configured")
    return anthropic.Anthropic(api_key=settings.CLAUDE_API_KEY)


async def analyze_review(
    content: str,
    platform: str,
    author_name: str,
    star_rating: int | None = None,
) -> AnalysisResult:
    """Analyze a review using Claude API.

    Falls back to mock analysis if API key is not configured.
    """
    if not settings.CLAUDE_API_KEY:
        # Return mock analysis for development
        return _mock_analyze(content)

    client = _get_client()

    star_rating_info = f"星評価: {star_rating}/5" if star_rating else ""

    prompt = ANALYSIS_PROMPT.format(
        content=content,
        platform=platform,
        author_name=author_name,
        star_rating_info=star_rating_info,
    )

    message = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )

    # Parse response
    response_text = message.content[0].text
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        # Fallback to mock if parsing fails
        return _mock_analyze(content)

    return AnalysisResult(
        sentiment=Sentiment(result.get("sentiment", "normal")),
        urgency=Urgency(result.get("urgency", "low")),
        risk_flag=result.get("risk_flag", False),
        category=Category(result.get("category", "other")),
        tokens_used=message.usage.input_tokens + message.usage.output_tokens,
    )


async def generate_replies(
    content: str,
    platform: str,
    author_name: str,
    sentiment: str,
    urgency: str,
    risk_flag: bool,
    tone: str,
    emoji_enabled: bool,
) -> GeneratedReplies:
    """Generate reply suggestions using Claude API.

    Falls back to mock generation if API key is not configured.
    """
    if not settings.CLAUDE_API_KEY:
        # Return mock replies for development
        return _mock_generate_replies(sentiment, tone, emoji_enabled)

    client = _get_client()

    prompt = REPLY_PROMPT.format(
        content=content,
        platform=platform,
        author_name=author_name,
        sentiment=sentiment,
        urgency=urgency,
        risk_flag="あり" if risk_flag else "なし",
        tone=tone,
        emoji_enabled="true" if emoji_enabled else "false",
    )

    message = client.messages.create(
        model="claude-3-haiku-20240307",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    # Parse response
    response_text = message.content[0].text
    try:
        result = json.loads(response_text)
        replies = result.get("replies", [])
    except json.JSONDecodeError:
        # Fallback to mock if parsing fails
        return _mock_generate_replies(sentiment, tone, emoji_enabled)

    return GeneratedReplies(
        replies=replies,
        tokens_used=message.usage.input_tokens + message.usage.output_tokens,
        model="claude-3-haiku-20240307",
        prompt=prompt,
    )


def _mock_analyze(content: str) -> AnalysisResult:
    """Mock analysis for development."""
    # Simple heuristic-based analysis
    negative_keywords = ["困", "遅", "悪", "最悪", "ひどい", "返品", "クレーム"]
    positive_keywords = ["良", "素晴", "ありがとう", "最高", "満足"]
    request_keywords = ["質問", "教えて", "問い合わせ", "？", "?"]

    sentiment = Sentiment.NORMAL
    urgency = Urgency.LOW
    risk_flag = False

    for kw in negative_keywords:
        if kw in content:
            sentiment = Sentiment.DISSATISFIED
            urgency = Urgency.MEDIUM
            break

    for kw in ["最悪", "ひどい", "許せない", "詐欺"]:
        if kw in content:
            sentiment = Sentiment.ANGRY
            urgency = Urgency.HIGH
            risk_flag = True
            break

    for kw in request_keywords:
        if kw in content:
            sentiment = Sentiment.REQUEST
            break

    for kw in positive_keywords:
        if kw in content:
            sentiment = Sentiment.NORMAL
            urgency = Urgency.LOW
            break

    return AnalysisResult(
        sentiment=sentiment,
        urgency=urgency,
        risk_flag=risk_flag,
        category=Category.SERVICE,
        tokens_used=0,
    )


def _mock_generate_replies(sentiment: str, tone: str, emoji_enabled: bool) -> GeneratedReplies:
    """Mock reply generation for development."""
    # Tone templates
    tone_templates = {
        "soft": {
            "prefix": "この度は貴重なご意見をいただき、",
            "suffix": "今後ともどうぞよろしくお願いいたします。",
        },
        "casual": {
            "prefix": "コメントありがとうございます！",
            "suffix": "またのご来店お待ちしています！",
        },
        "polite": {
            "prefix": "この度はお忙しい中、ご投稿いただきまして誠にありがとうございます。",
            "suffix": "引き続きご愛顧賜りますようお願い申し上げます。",
        },
        "formal": {
            "prefix": "平素より格別のご高配を賜り、厚く御礼申し上げます。",
            "suffix": "今後とも変わらぬご支援を賜りますようお願い申し上げます。",
        },
    }

    sentiment_responses = {
        "angry": [
            "ご不快な思いをおかけし、深くお詫び申し上げます。",
            "ご期待に沿えず、大変申し訳ございませんでした。",
            "このたびはご迷惑をおかけしまして、誠に申し訳ございません。",
        ],
        "dissatisfied": [
            "ご満足いただけなかったこと、心よりお詫び申し上げます。",
            "ご期待に添えなかった点、申し訳ございませんでした。",
            "ご不便をおかけしましたことをお詫び申し上げます。",
        ],
        "request": [
            "ご要望をお寄せいただきありがとうございます。",
            "ご提案ありがとうございます。",
            "お問い合わせありがとうございます。",
        ],
        "normal": [
            "嬉しいお言葉をいただき、誠にありがとうございます。",
            "温かいご感想をありがとうございます。",
            "ご利用いただきありがとうございます。",
        ],
    }

    template = tone_templates.get(tone, tone_templates["polite"])
    responses = sentiment_responses.get(sentiment, sentiment_responses["normal"])

    replies = []
    for response in responses:
        reply = f"{template['prefix']}\n\n{response}\n\n{template['suffix']}"
        if emoji_enabled:
            emoji_map = {
                "angry": " 🙇💦",
                "dissatisfied": " 🙇‍♂️✨",
                "request": " 📝✨",
                "normal": " 😊🙏✨",
            }
            reply += emoji_map.get(sentiment, " ✨")
        replies.append(reply)

    return GeneratedReplies(
        replies=replies,
        tokens_used=0,
        model="mock-claude-3",
        prompt="mock prompt",
    )
