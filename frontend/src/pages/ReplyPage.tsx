import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Button,
  TextField,
  ToggleButtonGroup,
  ToggleButton,
  Switch,
  FormControlLabel,
  Chip,
  Avatar,
  Divider,
  Alert,
  CircularProgress,
  Snackbar,
  Paper,
  Skeleton,
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import SaveIcon from '@mui/icons-material/Save';
import SendIcon from '@mui/icons-material/Send';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import { MainLayout } from '../layouts/MainLayout';
import type { Review, ReplyTone, Platform } from '../types';
import {
  mockGetReviewById,
  mockGenerateReplies,
  mockSaveDraft,
  mockPostReply,
} from '../services/api/mockReplyService';

// プラットフォーム別ラベル
const platformLabels: Record<Platform, string> = {
  instagram: 'Instagram',
  facebook: 'Facebook',
  google: 'Google',
};

// 感情ラベルと色
const sentimentConfig = {
  angry: { label: '怒り', color: '#ef4444' },
  dissatisfied: { label: '不満', color: '#f59e0b' },
  request: { label: '要望', color: '#3b82f6' },
  normal: { label: '普通', color: '#10b981' },
};

// 緊急度ラベルと色
const urgencyConfig = {
  high: { label: '高', color: '#ef4444' },
  medium: { label: '中', color: '#f59e0b' },
  low: { label: '低', color: '#10b981' },
};

// カテゴリラベル
const categoryLabels = {
  service: 'サービス',
  product: '商品',
  delivery: '配送',
  price: '価格',
  other: 'その他',
};

// トーンラベル
const toneLabels: Record<ReplyTone, string> = {
  soft: 'やわらかい',
  casual: 'カジュアル',
  polite: '丁寧',
  formal: 'フォーマル',
};

export const ReplyPage = () => {
  const { reviewId } = useParams<{ reviewId: string }>();
  const navigate = useNavigate();

  // State
  const [review, setReview] = useState<Review | null>(null);
  const [loading, setLoading] = useState(true);
  const [tone, setTone] = useState<ReplyTone>('polite');
  const [emojiEnabled, setEmojiEnabled] = useState(false);
  const [generatedReplies, setGeneratedReplies] = useState<string[]>([]);
  const [selectedReplyIndex, setSelectedReplyIndex] = useState<number | null>(null);
  const [replyContent, setReplyContent] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isPosting, setIsPosting] = useState(false);
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' }>({
    open: false,
    message: '',
    severity: 'success',
  });

  // 口コミ詳細を取得
  useEffect(() => {
    const fetchReview = async () => {
      if (!reviewId) return;
      setLoading(true);
      try {
        const data = await mockGetReviewById(reviewId);
        setReview(data);
      } catch (error) {
        console.error('Failed to fetch review:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchReview();
  }, [reviewId]);

  // AI返信生成
  const handleGenerateReplies = async () => {
    if (!review) return;
    setIsGenerating(true);
    try {
      const result = await mockGenerateReplies(review, {
        reviewId: review.id,
        tone,
        emojiEnabled,
      });
      setGeneratedReplies(result.replies);
      setSelectedReplyIndex(null);
      setReplyContent('');
    } catch (error) {
      setSnackbar({ open: true, message: '返信生成に失敗しました', severity: 'error' });
    } finally {
      setIsGenerating(false);
    }
  };

  // 返信案を選択
  const handleSelectReply = (index: number) => {
    setSelectedReplyIndex(index);
    setReplyContent(generatedReplies[index]);
  };

  // 下書き保存
  const handleSaveDraft = async () => {
    if (!review || !replyContent.trim()) return;
    setIsSaving(true);
    try {
      await mockSaveDraft(review.id, replyContent, tone, emojiEnabled);
      setSnackbar({ open: true, message: '下書きを保存しました', severity: 'success' });
    } catch (error) {
      setSnackbar({ open: true, message: '下書き保存に失敗しました', severity: 'error' });
    } finally {
      setIsSaving(false);
    }
  };

  // 投稿
  const handlePost = async () => {
    if (!review || !replyContent.trim()) return;
    setIsPosting(true);
    try {
      await mockPostReply(review.id, replyContent, tone, emojiEnabled);
      setSnackbar({ open: true, message: '返信を投稿しました', severity: 'success' });
      // 少し待ってからダッシュボードに戻る
      setTimeout(() => navigate('/dashboard'), 1500);
    } catch (error) {
      setSnackbar({
        open: true,
        message: error instanceof Error ? error.message : '投稿に失敗しました',
        severity: 'error',
      });
    } finally {
      setIsPosting(false);
    }
  };

  // 日付フォーマット
  const formatDate = (dateString: string): string => {
    return new Date(dateString).toLocaleString('ja-JP', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (loading) {
    return (
      <MainLayout>
        <Box>
          <Skeleton variant="rectangular" height={40} width={200} sx={{ mb: 3 }} />
          <Skeleton variant="rectangular" height={200} sx={{ mb: 3 }} />
          <Skeleton variant="rectangular" height={300} />
        </Box>
      </MainLayout>
    );
  }

  if (!review) {
    return (
      <MainLayout>
        <Box sx={{ textAlign: 'center', py: 8 }}>
          <Typography variant="h6" color="text.secondary">
            口コミが見つかりませんでした
          </Typography>
          <Button startIcon={<ArrowBackIcon />} onClick={() => navigate('/dashboard')} sx={{ mt: 2 }}>
            ダッシュボードに戻る
          </Button>
        </Box>
      </MainLayout>
    );
  }

  return (
    <MainLayout>
      <Box>
        {/* ヘッダー */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
          <Button startIcon={<ArrowBackIcon />} onClick={() => navigate('/dashboard')}>
            戻る
          </Button>
          <Typography variant="h4" fontWeight={700}>
            返信作成
          </Typography>
        </Box>

        {/* 口コミ詳細カード */}
        <Card sx={{ mb: 3, border: review.analysis.riskFlag ? '2px solid #ef4444' : undefined }}>
          <CardContent>
            <Box sx={{ display: 'flex', gap: 2 }}>
              <Avatar sx={{ bgcolor: 'primary.main', width: 56, height: 56 }}>
                {review.authorName[0]}
              </Avatar>
              <Box sx={{ flex: 1 }}>
                {/* ヘッダー情報 */}
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1, flexWrap: 'wrap' }}>
                  <Typography variant="h6">{review.authorName}</Typography>
                  <Chip label={platformLabels[review.platform]} size="small" variant="outlined" />
                  {review.starRating && (
                    <Typography variant="body2" color="text.secondary">
                      {'★'.repeat(review.starRating)}{'☆'.repeat(5 - review.starRating)}
                    </Typography>
                  )}
                  <Typography variant="body2" color="text.secondary">
                    {formatDate(review.postedAt)}
                  </Typography>
                </Box>

                {/* 本文 */}
                <Paper
                  variant="outlined"
                  sx={{ p: 2, mb: 2, bgcolor: 'grey.50', borderRadius: 2 }}
                >
                  <Typography variant="body1">{review.content}</Typography>
                </Paper>

                {/* AI分析結果 */}
                <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
                  AI分析結果
                </Typography>
                <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                  <Chip
                    label={sentimentConfig[review.analysis.sentiment].label}
                    size="small"
                    sx={{
                      bgcolor: `${sentimentConfig[review.analysis.sentiment].color}20`,
                      color: sentimentConfig[review.analysis.sentiment].color,
                      fontWeight: 600,
                    }}
                  />
                  <Chip
                    label={`緊急度: ${urgencyConfig[review.analysis.urgency].label}`}
                    size="small"
                    sx={{
                      bgcolor: `${urgencyConfig[review.analysis.urgency].color}20`,
                      color: urgencyConfig[review.analysis.urgency].color,
                      fontWeight: 600,
                    }}
                  />
                  <Chip
                    label={`カテゴリ: ${categoryLabels[review.analysis.category]}`}
                    size="small"
                    variant="outlined"
                  />
                  {review.analysis.riskFlag && (
                    <Chip
                      icon={<WarningAmberIcon />}
                      label="炎上リスク"
                      size="small"
                      color="error"
                      sx={{ fontWeight: 600 }}
                    />
                  )}
                </Box>
              </Box>
            </Box>
          </CardContent>
        </Card>

        {/* 炎上リスク警告 */}
        {review.analysis.riskFlag && (
          <Alert severity="warning" sx={{ mb: 3 }}>
            <Typography variant="subtitle2" fontWeight={600}>
              炎上リスクが検知されています
            </Typography>
            <Typography variant="body2">
              この口コミには炎上リスクがあります。返信内容を慎重に確認し、必要に応じて上長に相談してください。
            </Typography>
          </Alert>
        )}

        {/* 返信生成セクション */}
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Typography variant="h6" fontWeight={600} sx={{ mb: 2 }}>
              AI返信生成
            </Typography>

            {/* トーン選択 */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
                トーン
              </Typography>
              <ToggleButtonGroup
                value={tone}
                exclusive
                onChange={(_, value) => value && setTone(value)}
                size="small"
              >
                {(Object.keys(toneLabels) as ReplyTone[]).map((t) => (
                  <ToggleButton key={t} value={t}>
                    {toneLabels[t]}
                  </ToggleButton>
                ))}
              </ToggleButtonGroup>
            </Box>

            {/* 絵文字設定 */}
            <Box sx={{ mb: 3 }}>
              <FormControlLabel
                control={
                  <Switch
                    checked={emojiEnabled}
                    onChange={(e) => setEmojiEnabled(e.target.checked)}
                  />
                }
                label="絵文字を使用する"
              />
            </Box>

            {/* 生成ボタン */}
            <Button
              variant="contained"
              startIcon={isGenerating ? <CircularProgress size={20} color="inherit" /> : <AutoAwesomeIcon />}
              onClick={handleGenerateReplies}
              disabled={isGenerating}
              fullWidth
              size="large"
            >
              {isGenerating ? '生成中...' : '返信を生成'}
            </Button>
          </CardContent>
        </Card>

        {/* 生成された返信案 */}
        {generatedReplies.length > 0 && (
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={600} sx={{ mb: 2 }}>
                返信案を選択
              </Typography>
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                {generatedReplies.map((reply, index) => (
                  <Paper
                    key={index}
                    variant="outlined"
                    sx={{
                      p: 2,
                      cursor: 'pointer',
                      borderColor: selectedReplyIndex === index ? 'primary.main' : 'divider',
                      borderWidth: selectedReplyIndex === index ? 2 : 1,
                      bgcolor: selectedReplyIndex === index ? 'primary.light' : 'background.paper',
                      '&:hover': {
                        borderColor: 'primary.main',
                        bgcolor: 'action.hover',
                      },
                      transition: 'all 0.2s',
                    }}
                    onClick={() => handleSelectReply(index)}
                  >
                    <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
                      <Chip
                        label={`案${index + 1}`}
                        size="small"
                        color={selectedReplyIndex === index ? 'primary' : 'default'}
                      />
                      <Typography
                        variant="body2"
                        sx={{ whiteSpace: 'pre-wrap', flex: 1 }}
                      >
                        {reply}
                      </Typography>
                    </Box>
                  </Paper>
                ))}
              </Box>
            </CardContent>
          </Card>
        )}

        {/* 返信編集エリア */}
        <Card sx={{ mb: 3 }}>
          <CardContent>
            <Typography variant="h6" fontWeight={600} sx={{ mb: 2 }}>
              返信を編集
            </Typography>
            <TextField
              multiline
              rows={6}
              fullWidth
              placeholder="返信内容を入力してください..."
              value={replyContent}
              onChange={(e) => setReplyContent(e.target.value)}
              sx={{ mb: 2 }}
            />
            <Typography variant="caption" color="text.secondary">
              {replyContent.length} 文字
            </Typography>

            <Divider sx={{ my: 2 }} />

            {/* アクションボタン */}
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
              <Button
                variant="outlined"
                startIcon={isSaving ? <CircularProgress size={20} /> : <SaveIcon />}
                onClick={handleSaveDraft}
                disabled={!replyContent.trim() || isSaving || isPosting}
              >
                {isSaving ? '保存中...' : '下書き保存'}
              </Button>
              <Button
                variant="contained"
                startIcon={isPosting ? <CircularProgress size={20} color="inherit" /> : <SendIcon />}
                onClick={handlePost}
                disabled={!replyContent.trim() || isSaving || isPosting}
              >
                {isPosting ? '投稿中...' : '投稿する'}
              </Button>
            </Box>
          </CardContent>
        </Card>

        {/* Snackbar */}
        <Snackbar
          open={snackbar.open}
          autoHideDuration={4000}
          onClose={() => setSnackbar({ ...snackbar, open: false })}
          anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
        >
          <Alert
            onClose={() => setSnackbar({ ...snackbar, open: false })}
            severity={snackbar.severity}
            variant="filled"
          >
            {snackbar.message}
          </Alert>
        </Snackbar>
      </Box>
    </MainLayout>
  );
};

export default ReplyPage;
