import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Grid,
  Typography,
  CircularProgress,
  Alert,
  ToggleButton,
  ToggleButtonGroup,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  AccessTime as AccessTimeIcon,
  Warning as WarningIcon,
  ThumbUp as ThumbUpIcon,
} from '@mui/icons-material';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
  LineChart,
  Line,
} from 'recharts';

// Types
interface SentimentCount {
  angry: number;
  dissatisfied: number;
  request: number;
  normal: number;
}

interface PlatformCount {
  google: number;
  instagram: number;
  facebook: number;
}

interface StatusCount {
  new: number;
  pending: number;
  replied: number;
}

interface DailyStats {
  date: string;
  reviews_count: number;
  replies_count: number;
  avg_response_hours: number | null;
}

interface AnalyticsSummary {
  total_reviews: number;
  total_replies: number;
  response_rate: number;
  avg_response_time_hours: number | null;
  high_risk_count: number;
  high_urgency_count: number;
  sentiment_distribution: SentimentCount;
  platform_distribution: PlatformCount;
  status_distribution: StatusCount;
  daily_stats: DailyStats[];
}

// Mock data for demo
const mockAnalyticsData: AnalyticsSummary = {
  total_reviews: 156,
  total_replies: 142,
  response_rate: 91.0,
  avg_response_time_hours: 4.2,
  high_risk_count: 3,
  high_urgency_count: 8,
  sentiment_distribution: {
    angry: 5,
    dissatisfied: 18,
    request: 23,
    normal: 110,
  },
  platform_distribution: {
    google: 89,
    instagram: 42,
    facebook: 25,
  },
  status_distribution: {
    new: 14,
    pending: 0,
    replied: 142,
  },
  daily_stats: [
    { date: '2026-01-01', reviews_count: 18, replies_count: 16, avg_response_hours: 3.5 },
    { date: '2026-01-02', reviews_count: 22, replies_count: 20, avg_response_hours: 4.1 },
    { date: '2026-01-03', reviews_count: 25, replies_count: 24, avg_response_hours: 3.8 },
  ],
};

// Colors
const SENTIMENT_COLORS = {
  angry: '#f44336',
  dissatisfied: '#ff9800',
  request: '#2196f3',
  normal: '#4caf50',
};

const PLATFORM_COLORS = {
  google: '#4285f4',
  instagram: '#e1306c',
  facebook: '#1877f2',
};

const STATUS_COLORS = {
  new: '#ff9800',
  pending: '#9e9e9e',
  replied: '#4caf50',
};

// Stat Card Component
interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  color: string;
  subtitle?: string;
}

function StatCard({ title, value, icon, color, subtitle }: StatCardProps) {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
          <Box
            sx={{
              backgroundColor: `${color}20`,
              borderRadius: 1,
              p: 1,
              mr: 2,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Box sx={{ color }}>{icon}</Box>
          </Box>
          <Typography variant="body2" color="text.secondary">
            {title}
          </Typography>
        </Box>
        <Typography variant="h4" fontWeight="bold">
          {value}
        </Typography>
        {subtitle && (
          <Typography variant="caption" color="text.secondary">
            {subtitle}
          </Typography>
        )}
      </CardContent>
    </Card>
  );
}

interface AnalyticsDashboardProps {
  isLoading?: boolean;
  error?: string | null;
}

export default function AnalyticsDashboard({ isLoading = false, error = null }: AnalyticsDashboardProps) {
  const [period, setPeriod] = useState<'7' | '30' | '90'>('30');

  // Use mock data for demo
  const data = mockAnalyticsData;

  if (isLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  // Prepare chart data
  const sentimentData = [
    { name: '通常', value: data.sentiment_distribution.normal, color: SENTIMENT_COLORS.normal },
    { name: 'リクエスト', value: data.sentiment_distribution.request, color: SENTIMENT_COLORS.request },
    { name: '不満', value: data.sentiment_distribution.dissatisfied, color: SENTIMENT_COLORS.dissatisfied },
    { name: '怒り', value: data.sentiment_distribution.angry, color: SENTIMENT_COLORS.angry },
  ];

  const platformData = [
    { name: 'Google', value: data.platform_distribution.google, color: PLATFORM_COLORS.google },
    { name: 'Instagram', value: data.platform_distribution.instagram, color: PLATFORM_COLORS.instagram },
    { name: 'Facebook', value: data.platform_distribution.facebook, color: PLATFORM_COLORS.facebook },
  ];

  const dailyData = data.daily_stats.map((d) => ({
    date: d.date.slice(5),
    reviews: d.reviews_count,
    replies: d.replies_count,
  }));

  return (
    <Box>
      {/* Period Selector */}
      <Box sx={{ display: 'flex', justifyContent: 'flex-end', mb: 3 }}>
        <ToggleButtonGroup
          value={period}
          exclusive
          onChange={(_, newPeriod) => newPeriod && setPeriod(newPeriod)}
          size="small"
        >
          <ToggleButton value="7">7日</ToggleButton>
          <ToggleButton value="30">30日</ToggleButton>
          <ToggleButton value="90">90日</ToggleButton>
        </ToggleButtonGroup>
      </Box>

      {/* KPI Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <StatCard
            title="総口コミ数"
            value={data.total_reviews}
            icon={<TrendingUpIcon />}
            color="#2196f3"
            subtitle={`${period}日間`}
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <StatCard
            title="返信率"
            value={`${data.response_rate}%`}
            icon={<ThumbUpIcon />}
            color="#4caf50"
            subtitle={`${data.total_replies}件返信済み`}
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <StatCard
            title="平均対応時間"
            value={data.avg_response_time_hours ? `${data.avg_response_time_hours}時間` : '-'}
            icon={<AccessTimeIcon />}
            color="#ff9800"
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <StatCard
            title="要注意"
            value={data.high_risk_count + data.high_urgency_count}
            icon={<WarningIcon />}
            color="#f44336"
            subtitle={`リスク${data.high_risk_count}件 / 緊急${data.high_urgency_count}件`}
          />
        </Grid>
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={3}>
        {/* Daily Trend Chart */}
        <Grid size={{ xs: 12, md: 8 }}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                日別推移
              </Typography>
              <Box sx={{ height: 300 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={dailyData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line
                      type="monotone"
                      dataKey="reviews"
                      name="口コミ"
                      stroke="#2196f3"
                      strokeWidth={2}
                      dot={{ fill: '#2196f3' }}
                    />
                    <Line
                      type="monotone"
                      dataKey="replies"
                      name="返信"
                      stroke="#4caf50"
                      strokeWidth={2}
                      dot={{ fill: '#4caf50' }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Sentiment Distribution */}
        <Grid size={{ xs: 12, md: 4 }}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                感情分布
              </Typography>
              <Box sx={{ height: 300 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={sentimentData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={2}
                      dataKey="value"
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    >
                      {sentimentData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Platform Distribution */}
        <Grid size={{ xs: 12, md: 6 }}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                プラットフォーム別
              </Typography>
              <Box sx={{ height: 250 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={platformData} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" />
                    <YAxis dataKey="name" type="category" width={80} />
                    <Tooltip />
                    <Bar dataKey="value" name="件数" radius={[0, 4, 4, 0]}>
                      {platformData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Status Distribution */}
        <Grid size={{ xs: 12, md: 6 }}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                対応状況
              </Typography>
              <Box sx={{ height: 250 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={[
                        { name: '新着', value: data.status_distribution.new, color: STATUS_COLORS.new },
                        { name: '対応中', value: data.status_distribution.pending, color: STATUS_COLORS.pending },
                        { name: '返信済み', value: data.status_distribution.replied, color: STATUS_COLORS.replied },
                      ]}
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}件`}
                    >
                      <Cell fill={STATUS_COLORS.new} />
                      <Cell fill={STATUS_COLORS.pending} />
                      <Cell fill={STATUS_COLORS.replied} />
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}
