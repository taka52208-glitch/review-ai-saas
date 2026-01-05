import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Chip,
  Button,
  Tabs,
  Tab,
  Avatar,
  IconButton,
  Tooltip,
  ToggleButton,
  ToggleButtonGroup,
} from '@mui/material';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import ChatBubbleOutlineIcon from '@mui/icons-material/ChatBubbleOutline';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';
import AccessTimeIcon from '@mui/icons-material/AccessTime';
import ReplyIcon from '@mui/icons-material/Reply';
import VisibilityIcon from '@mui/icons-material/Visibility';
import SyncIcon from '@mui/icons-material/Sync';
import ListIcon from '@mui/icons-material/List';
import BarChartIcon from '@mui/icons-material/BarChart';
import { MainLayout } from '../layouts/MainLayout';
import { AnalyticsDashboard } from '../components/analytics';
import type { Review, Platform } from '../types';

// モックデータ
const mockReviews: Review[] = [
  {
    id: '1',
    accountId: 'acc-1',
    platform: 'google',
    externalId: 'ext-1',
    authorName: '田中太郎',
    content: '対応が遅くて困りました。もう少し迅速に対応していただきたいです。',
    starRating: 2,
    status: 'new',
    analysis: {
      sentiment: 'dissatisfied',
      urgency: 'high',
      riskFlag: true,
      category: 'service',
    },
    postedAt: '2026-01-03T10:30:00Z',
    fetchedAt: '2026-01-03T10:35:00Z',
    analyzedAt: '2026-01-03T10:35:00Z',
  },
  {
    id: '2',
    accountId: 'acc-1',
    platform: 'instagram',
    externalId: 'ext-2',
    authorName: 'yuki_sato',
    content: '素敵なお店でした！また来たいです',
    status: 'pending',
    analysis: {
      sentiment: 'normal',
      urgency: 'low',
      riskFlag: false,
      category: 'service',
    },
    postedAt: '2026-01-03T09:00:00Z',
    fetchedAt: '2026-01-03T09:05:00Z',
    analyzedAt: '2026-01-03T09:05:00Z',
  },
  {
    id: '3',
    accountId: 'acc-2',
    platform: 'facebook',
    externalId: 'ext-3',
    authorName: '佐藤花子',
    content: '商品の品質について問い合わせたいのですが、連絡先を教えてください。',
    status: 'new',
    analysis: {
      sentiment: 'request',
      urgency: 'medium',
      riskFlag: false,
      category: 'product',
    },
    postedAt: '2026-01-02T15:00:00Z',
    fetchedAt: '2026-01-02T15:05:00Z',
    analyzedAt: '2026-01-02T15:05:00Z',
  },
];

// 統計データ
const stats = {
  total: 156,
  unreplied: 12,
  replyRate: 92,
  riskCount: 3,
};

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

export const DashboardPage = () => {
  const [selectedTab, setSelectedTab] = useState(0);
  const [viewMode, setViewMode] = useState<'list' | 'analytics'>('list');
  const navigate = useNavigate();

  const handleTabChange = (_: React.SyntheticEvent, newValue: number) => {
    setSelectedTab(newValue);
  };

  const handleViewModeChange = (_: React.MouseEvent<HTMLElement>, newMode: 'list' | 'analytics' | null) => {
    if (newMode !== null) {
      setViewMode(newMode);
    }
  };

  const handleViewReview = (reviewId: string) => {
    navigate(`/reviews/${reviewId}/reply`);
  };

  const handleReplyToReview = (reviewId: string) => {
    navigate(`/reviews/${reviewId}/reply`);
  };

  // 日付フォーマット
  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));

    if (diffHours < 1) return '1時間以内';
    if (diffHours < 24) return `${diffHours}時間前`;
    const diffDays = Math.floor(diffHours / 24);
    if (diffDays < 7) return `${diffDays}日前`;
    return date.toLocaleDateString('ja-JP');
  };

  return (
    <MainLayout>
      <Box>
        {/* ヘッダー */}
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" fontWeight={700}>
            ダッシュボード
          </Typography>
          <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
            <ToggleButtonGroup
              value={viewMode}
              exclusive
              onChange={handleViewModeChange}
              size="small"
            >
              <ToggleButton value="list">
                <ListIcon sx={{ mr: 0.5 }} />
                一覧
              </ToggleButton>
              <ToggleButton value="analytics">
                <BarChartIcon sx={{ mr: 0.5 }} />
                分析
              </ToggleButton>
            </ToggleButtonGroup>
            <Button variant="contained" startIcon={<SyncIcon />}>
              口コミを同期
            </Button>
          </Box>
        </Box>

        {/* 統計カード */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid size={{ xs: 12, sm: 6, md: 3 }}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Box
                    sx={{
                      width: 48,
                      height: 48,
                      borderRadius: 2,
                      bgcolor: 'primary.light',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <ChatBubbleOutlineIcon sx={{ color: 'primary.main' }} />
                  </Box>
                  <Box>
                    <Typography variant="h4" fontWeight={700}>
                      {stats.total}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      総口コミ数
                    </Typography>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
          <Grid size={{ xs: 12, sm: 6, md: 3 }}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Box
                    sx={{
                      width: 48,
                      height: 48,
                      borderRadius: 2,
                      bgcolor: '#fef3c7',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <AccessTimeIcon sx={{ color: '#f59e0b' }} />
                  </Box>
                  <Box>
                    <Typography variant="h4" fontWeight={700}>
                      {stats.unreplied}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      未返信
                    </Typography>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
          <Grid size={{ xs: 12, sm: 6, md: 3 }}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Box
                    sx={{
                      width: 48,
                      height: 48,
                      borderRadius: 2,
                      bgcolor: '#d1fae5',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <CheckCircleOutlineIcon sx={{ color: '#10b981' }} />
                  </Box>
                  <Box>
                    <Typography variant="h4" fontWeight={700}>
                      {stats.replyRate}%
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      返信率
                    </Typography>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
          <Grid size={{ xs: 12, sm: 6, md: 3 }}>
            <Card sx={{ border: stats.riskCount > 0 ? '2px solid #ef4444' : undefined }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                  <Box
                    sx={{
                      width: 48,
                      height: 48,
                      borderRadius: 2,
                      bgcolor: '#fee2e2',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      animation: stats.riskCount > 0 ? 'pulse 2s infinite' : 'none',
                      '@keyframes pulse': {
                        '0%': { opacity: 1 },
                        '50%': { opacity: 0.5 },
                        '100%': { opacity: 1 },
                      },
                    }}
                  >
                    <WarningAmberIcon sx={{ color: '#ef4444' }} />
                  </Box>
                  <Box>
                    <Typography variant="h4" fontWeight={700} color="error">
                      {stats.riskCount}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      炎上リスク
                    </Typography>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* ビューモード別コンテンツ */}
        {viewMode === 'analytics' ? (
          <AnalyticsDashboard />
        ) : (
          <>
            {/* タブ */}
            <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
              <Tabs value={selectedTab} onChange={handleTabChange}>
                <Tab label="すべて" />
                <Tab label="Instagram" />
                <Tab label="Facebook" />
                <Tab label="Google" />
              </Tabs>
            </Box>

            {/* 口コミ一覧 */}
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              {mockReviews.map((review) => (
                <Card
                  key={review.id}
                  sx={{
                    border: review.analysis.riskFlag ? '2px solid #ef4444' : undefined,
                  }}
                >
                  <CardContent>
                    <Box sx={{ display: 'flex', gap: 2 }}>
                      {/* アバター */}
                      <Avatar sx={{ bgcolor: 'primary.main' }}>
                        {review.authorName[0]}
                      </Avatar>

                      {/* コンテンツ */}
                      <Box sx={{ flex: 1 }}>
                        {/* ヘッダー */}
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                          <Typography variant="subtitle2">{review.authorName}</Typography>
                          <Chip
                            label={platformLabels[review.platform]}
                            size="small"
                            variant="outlined"
                          />
                          {review.starRating && (
                            <Typography variant="body2" color="text.secondary">
                              {'★'.repeat(review.starRating)}
                              {'☆'.repeat(5 - review.starRating)}
                            </Typography>
                          )}
                          <Typography variant="caption" color="text.secondary">
                            {formatDate(review.postedAt)}
                          </Typography>
                        </Box>

                        {/* 本文 */}
                        <Typography variant="body2" sx={{ mb: 2 }}>
                          {review.content}
                        </Typography>

                        {/* AI分析 */}
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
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
                          {review.analysis.riskFlag && (
                            <Chip
                              icon={<WarningAmberIcon />}
                              label="炎上リスク"
                              size="small"
                              color="error"
                              sx={{ fontWeight: 600 }}
                            />
                          )}
                          <Chip
                            label={review.status === 'new' ? '新着' : review.status === 'pending' ? '未返信' : '返信済'}
                            size="small"
                            variant="outlined"
                          />
                        </Box>
                      </Box>

                      {/* アクション */}
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        <Tooltip title="詳細を見る">
                          <IconButton size="small" onClick={() => handleViewReview(review.id)}>
                            <VisibilityIcon />
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="返信を作成">
                          <IconButton size="small" color="primary" onClick={() => handleReplyToReview(review.id)}>
                            <ReplyIcon />
                          </IconButton>
                        </Tooltip>
                      </Box>
                    </Box>
                  </CardContent>
                </Card>
              ))}
            </Box>
          </>
        )}
      </Box>
    </MainLayout>
  );
};

export default DashboardPage;
