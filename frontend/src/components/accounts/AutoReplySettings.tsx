import { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Switch,
  FormControl,
  FormControlLabel,
  Select,
  MenuItem,
  InputLabel,
  Slider,
  Alert,
  CircularProgress,
  Chip,
} from '@mui/material';
import {
  SmartToy as AutoReplyIcon,
  Star as StarIcon,
} from '@mui/icons-material';
import { accountService } from '../../services/api/accountService';
import type { AutoReplySettings as AutoReplySettingsType, ReplyTone, Platform } from '../../types';

interface AutoReplySettingsProps {
  accountId: string;
  accountName: string;
  platform: Platform;
}

const TONE_LABELS: Record<ReplyTone, string> = {
  soft: 'やわらかい',
  casual: 'カジュアル',
  polite: '丁寧',
  formal: 'フォーマル',
};

const MIN_STAR_MARKS = [
  { value: 1, label: '1' },
  { value: 2, label: '2' },
  { value: 3, label: '3' },
  { value: 4, label: '4' },
  { value: 5, label: '5' },
];

export const AutoReplySettings = ({
  accountId,
  accountName,
  platform,
}: AutoReplySettingsProps) => {
  const [settings, setSettings] = useState<AutoReplySettingsType | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchSettings = async () => {
      try {
        const data = await accountService.getAutoReplySettings(accountId);
        setSettings(data);
        setError(null);
      } catch (err) {
        setError('設定の読み込みに失敗しました');
        console.error('Failed to fetch auto-reply settings:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchSettings();
  }, [accountId]);

  const updateSettings = async (updates: Partial<AutoReplySettingsType>) => {
    if (!settings) return;

    setSaving(true);
    try {
      const updated = await accountService.updateAutoReplySettings(accountId, updates);
      setSettings(updated);
      setError(null);
    } catch (err) {
      setError('設定の保存に失敗しました');
      console.error('Failed to update auto-reply settings:', err);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <Card variant="outlined">
        <CardContent sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
          <CircularProgress size={24} />
        </CardContent>
      </Card>
    );
  }

  if (!settings) {
    return (
      <Card variant="outlined">
        <CardContent>
          <Alert severity="error">{error || '設定を取得できませんでした'}</Alert>
        </CardContent>
      </Card>
    );
  }

  const isGoogle = platform === 'google';

  return (
    <Card variant="outlined">
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
          <AutoReplyIcon color="primary" />
          <Typography variant="subtitle1" fontWeight={600}>
            自動返信設定
          </Typography>
          <Chip
            label={accountName}
            size="small"
            variant="outlined"
            sx={{ ml: 'auto' }}
          />
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ mb: 3 }}>
          <FormControlLabel
            control={
              <Switch
                checked={settings.autoReplyEnabled}
                onChange={(e) =>
                  updateSettings({ autoReplyEnabled: e.target.checked })
                }
                disabled={saving}
              />
            }
            label={
              <Box>
                <Typography variant="body1">自動返信を有効にする</Typography>
                <Typography variant="caption" color="text.secondary">
                  条件を満たす口コミに自動でAI返信を投稿します
                </Typography>
              </Box>
            }
            sx={{ alignItems: 'flex-start', ml: 0 }}
          />
        </Box>

        {settings.autoReplyEnabled && (
          <>
            <Box sx={{ mb: 3 }}>
              <FormControl fullWidth size="small">
                <InputLabel>返信トーン</InputLabel>
                <Select
                  value={settings.autoReplyTone}
                  label="返信トーン"
                  onChange={(e) =>
                    updateSettings({ autoReplyTone: e.target.value as ReplyTone })
                  }
                  disabled={saving}
                >
                  {Object.entries(TONE_LABELS).map(([value, label]) => (
                    <MenuItem key={value} value={value}>
                      {label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Box>

            {isGoogle && (
              <Box sx={{ mb: 2 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                  <StarIcon sx={{ color: 'warning.main', fontSize: 20 }} />
                  <Typography variant="body2" fontWeight={500}>
                    最低評価（★{settings.autoReplyMinStar}以上で自動返信）
                  </Typography>
                </Box>
                <Slider
                  value={settings.autoReplyMinStar}
                  onChange={(_, value) =>
                    updateSettings({ autoReplyMinStar: value as number })
                  }
                  step={1}
                  marks={MIN_STAR_MARKS}
                  min={1}
                  max={5}
                  disabled={saving}
                  sx={{ mx: 1 }}
                />
                <Typography variant="caption" color="text.secondary">
                  低評価の口コミは炎上リスクがあるため、手動対応をお勧めします
                </Typography>
              </Box>
            )}

            <Alert severity="info" sx={{ mt: 2 }}>
              <Typography variant="body2">
                <strong>安全機能:</strong> 炎上リスクがあると判定された口コミには自動返信しません
              </Typography>
            </Alert>
          </>
        )}
      </CardContent>
    </Card>
  );
};

export default AutoReplySettings;
