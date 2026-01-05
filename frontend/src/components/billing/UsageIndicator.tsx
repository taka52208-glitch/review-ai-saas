import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Box, Typography, LinearProgress, Chip, Button, Skeleton } from '@mui/material';
import { billingService } from '../../services/api/billingService';
import type { UsageInfo } from '../../types';

export const UsageIndicator = () => {
  const navigate = useNavigate();
  const [usage, setUsage] = useState<UsageInfo | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUsage = async () => {
      try {
        const data = await billingService.getUsage();
        setUsage(data);
      } catch (err) {
        console.error('Failed to fetch usage:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchUsage();
  }, []);

  if (loading) {
    return (
      <Box sx={{ p: 2, bgcolor: 'grey.50', borderRadius: 2 }}>
        <Skeleton variant="text" width="60%" />
        <Skeleton variant="rectangular" height={8} sx={{ mt: 1, borderRadius: 4 }} />
      </Box>
    );
  }

  if (!usage) return null;

  const isUnlimited = usage.limit === null;
  const percentage = usage.percentage ?? 0;
  const isNearLimit = !isUnlimited && percentage >= 80;
  const isAtLimit = !isUnlimited && percentage >= 100;

  const getProgressColor = () => {
    if (isAtLimit) return 'error';
    if (isNearLimit) return 'warning';
    return 'primary';
  };

  return (
    <Box
      sx={{
        p: 2,
        bgcolor: isAtLimit ? 'error.50' : isNearLimit ? 'warning.50' : 'grey.50',
        borderRadius: 2,
        border: '1px solid',
        borderColor: isAtLimit ? 'error.200' : isNearLimit ? 'warning.200' : 'grey.200',
      }}
    >
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          mb: 1,
        }}
      >
        <Typography variant="body2" fontWeight={600}>
          AI返信生成
        </Typography>
        {isUnlimited ? (
          <Chip label="無制限" size="small" color="success" />
        ) : (
          <Typography variant="body2" color="text.secondary">
            {usage.used} / {usage.limit}回
          </Typography>
        )}
      </Box>

      {!isUnlimited && (
        <>
          <LinearProgress
            variant="determinate"
            value={Math.min(percentage, 100)}
            color={getProgressColor()}
            sx={{ height: 8, borderRadius: 4 }}
          />
          {isNearLimit && (
            <Box
              sx={{
                mt: 1.5,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <Typography
                variant="caption"
                color={isAtLimit ? 'error.main' : 'warning.main'}
                fontWeight={500}
              >
                {isAtLimit ? '上限に達しました' : '上限が近づいています'}
              </Typography>
              <Button
                size="small"
                variant="text"
                onClick={() => navigate('/pricing')}
                sx={{ minWidth: 'auto', py: 0 }}
              >
                アップグレード
              </Button>
            </Box>
          )}
        </>
      )}
    </Box>
  );
};

export default UsageIndicator;
