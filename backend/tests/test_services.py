"""Tests for service modules."""

import pytest

from app.services.claude_service import (
    Sentiment,
    Urgency,
    Category,
    _mock_analyze,
    _mock_generate_replies,
)


class TestMockAnalyze:
    """Tests for mock analysis function."""

    def test_analyze_angry_content(self):
        """Test analysis of angry content."""
        content = "最悪のサービスでした。許せない！"
        result = _mock_analyze(content)
        assert result.sentiment == Sentiment.ANGRY
        assert result.urgency == Urgency.HIGH
        assert result.risk_flag is True

    def test_analyze_dissatisfied_content(self):
        """Test analysis of dissatisfied content."""
        content = "対応が遅くて困りました。"
        result = _mock_analyze(content)
        assert result.sentiment == Sentiment.DISSATISFIED
        assert result.urgency == Urgency.MEDIUM

    def test_analyze_request_content(self):
        """Test analysis of request content."""
        content = "営業時間について質問があります。教えてください。"
        result = _mock_analyze(content)
        assert result.sentiment == Sentiment.REQUEST

    def test_analyze_normal_content(self):
        """Test analysis of normal/positive content."""
        content = "素晴らしいサービスでした。ありがとうございます！"
        result = _mock_analyze(content)
        assert result.sentiment == Sentiment.NORMAL
        assert result.urgency == Urgency.LOW
        assert result.risk_flag is False

    def test_analyze_neutral_content(self):
        """Test analysis of neutral content."""
        content = "普通でした。"
        result = _mock_analyze(content)
        assert result.category == Category.SERVICE


class TestMockGenerateReplies:
    """Tests for mock reply generation function."""

    def test_generate_replies_polite(self):
        """Test generating polite replies."""
        result = _mock_generate_replies("normal", "polite", False)
        assert len(result.replies) == 3
        for reply in result.replies:
            assert "誠にありがとうございます" in reply or "賜り" in reply

    def test_generate_replies_casual(self):
        """Test generating casual replies."""
        result = _mock_generate_replies("normal", "casual", False)
        assert len(result.replies) == 3
        for reply in result.replies:
            assert "！" in reply

    def test_generate_replies_with_emoji(self):
        """Test generating replies with emoji."""
        result = _mock_generate_replies("normal", "polite", True)
        assert len(result.replies) == 3
        for reply in result.replies:
            # Check for emoji characters
            assert any(ord(c) > 127 for c in reply)

    def test_generate_replies_for_angry(self):
        """Test generating replies for angry sentiment."""
        result = _mock_generate_replies("angry", "polite", False)
        assert len(result.replies) == 3
        for reply in result.replies:
            assert "お詫び" in reply or "申し訳" in reply

    def test_generate_replies_for_dissatisfied(self):
        """Test generating replies for dissatisfied sentiment."""
        result = _mock_generate_replies("dissatisfied", "polite", False)
        assert len(result.replies) == 3

    def test_generate_replies_for_request(self):
        """Test generating replies for request sentiment."""
        result = _mock_generate_replies("request", "polite", False)
        assert len(result.replies) == 3
        for reply in result.replies:
            assert "ありがとう" in reply

    def test_generate_replies_all_tones(self):
        """Test generating replies with all tones."""
        for tone in ["soft", "casual", "polite", "formal"]:
            result = _mock_generate_replies("normal", tone, False)
            assert len(result.replies) == 3
            assert result.model == "mock-claude-3"
