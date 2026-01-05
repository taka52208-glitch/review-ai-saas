import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Box, Typography, Button, Paper, Alert } from '@mui/material';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import { MainLayout } from '../layouts/MainLayout';

export const BillingSuccessPage = () => {
  const navigate = useNavigate();
  const [countdown, setCountdown] = useState(5);

  useEffect(() => {
    const timer = setInterval(() => {
      setCountdown((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          navigate('/dashboard');
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [navigate]);

  return (
    <MainLayout>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          minHeight: 'calc(100vh - 200px)',
          px: 2,
        }}
      >
        <Paper
          sx={{
            p: 6,
            textAlign: 'center',
            maxWidth: 500,
          }}
        >
          <CheckCircleIcon
            sx={{
              fontSize: 80,
              color: 'success.main',
              mb: 2,
            }}
          />
          <Typography variant="h4" fontWeight={700} sx={{ mb: 2 }}>
            お支払いが完了しました
          </Typography>
          <Typography variant="body1" color="text.secondary" sx={{ mb: 4 }}>
            プランのアップグレードが正常に完了しました。
            <br />
            新しいプランの機能をすぐにご利用いただけます。
          </Typography>

          <Alert severity="info" sx={{ mb: 4, textAlign: 'left' }}>
            プラン変更の反映には数分かかる場合があります。
            反映されない場合は、ページを更新してください。
          </Alert>

          <Box sx={{ mb: 2 }}>
            <Button
              variant="contained"
              size="large"
              onClick={() => navigate('/dashboard')}
              fullWidth
            >
              ダッシュボードへ
            </Button>
          </Box>

          <Typography variant="body2" color="text.secondary">
            {countdown}秒後に自動的にダッシュボードへ移動します
          </Typography>
        </Paper>
      </Box>
    </MainLayout>
  );
};

export default BillingSuccessPage;
