import { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Button,
  Grid,
  Chip,
  ToggleButtonGroup,
  ToggleButton,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  CircularProgress,
  Alert,
} from '@mui/material';
import CheckIcon from '@mui/icons-material/Check';
import { MainLayout } from '../layouts/MainLayout';
import { useAuth } from '../contexts/AuthContext';
import { billingService } from '../services/api/billingService';
import type { PlanInfo, BillingPeriod } from '../types';

export const PricingPage = () => {
  const { user } = useAuth();
  const [plans, setPlans] = useState<PlanInfo[]>([]);
  const [billingPeriod, setBillingPeriod] = useState<BillingPeriod>('monthly');
  const [loading, setLoading] = useState(true);
  const [checkoutLoading, setCheckoutLoading] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchPlans = async () => {
      try {
        const data = await billingService.getPlans();
        setPlans(data);
      } catch (err) {
        setError('プラン情報の取得に失敗しました');
      } finally {
        setLoading(false);
      }
    };
    fetchPlans();
  }, []);

  const handleUpgrade = async (planId: string) => {
    setCheckoutLoading(planId);
    setError(null);
    try {
      await billingService.createCheckout(planId, billingPeriod);
    } catch (err: any) {
      setError(err.response?.data?.detail || '決済処理に失敗しました');
      setCheckoutLoading(null);
    }
  };

  const handleManageSubscription = async () => {
    try {
      await billingService.openCustomerPortal();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'ポータルを開けませんでした');
    }
  };

  const getPrice = (plan: PlanInfo) => {
    if (billingPeriod === 'yearly') {
      return plan.priceYearly;
    }
    return plan.priceMonthly;
  };

  const formatPrice = (price: number | null) => {
    if (price === null) return '無料';
    return `¥${price.toLocaleString()}`;
  };

  const currentPlan = user?.subscriptionPlan || 'free';

  if (loading) {
    return (
      <MainLayout>
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
          <CircularProgress />
        </Box>
      </MainLayout>
    );
  }

  return (
    <MainLayout>
      <Box sx={{ maxWidth: 1200, mx: 'auto', px: 2, py: 4 }}>
        <Typography variant="h4" fontWeight={700} textAlign="center" sx={{ mb: 2 }}>
          料金プラン
        </Typography>
        <Typography variant="body1" color="text.secondary" textAlign="center" sx={{ mb: 4 }}>
          ビジネスに最適なプランを選択してください
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 4 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* 月額/年額切り替え */}
        <Box sx={{ display: 'flex', justifyContent: 'center', mb: 4 }}>
          <ToggleButtonGroup
            value={billingPeriod}
            exclusive
            onChange={(_, value) => value && setBillingPeriod(value)}
            size="large"
          >
            <ToggleButton value="monthly">月額</ToggleButton>
            <ToggleButton value="yearly">
              年額
              <Chip label="2ヶ月分お得" size="small" color="success" sx={{ ml: 1 }} />
            </ToggleButton>
          </ToggleButtonGroup>
        </Box>

        {/* プランカード */}
        <Grid container spacing={3} justifyContent="center">
          {plans.map((plan) => {
            const isCurrentPlan = plan.id === currentPlan;
            const isPro = plan.id === 'pro';

            return (
              <Grid size={{ xs: 12, sm: 6, md: 4 }} key={plan.id}>
                <Card
                  sx={{
                    height: '100%',
                    border: isPro ? '2px solid' : '1px solid',
                    borderColor: isPro ? 'primary.main' : 'divider',
                    position: 'relative',
                    display: 'flex',
                    flexDirection: 'column',
                  }}
                >
                  {isPro && (
                    <Chip
                      label="おすすめ"
                      color="primary"
                      size="small"
                      sx={{
                        position: 'absolute',
                        top: -12,
                        left: '50%',
                        transform: 'translateX(-50%)',
                      }}
                    />
                  )}
                  <CardContent sx={{ p: 3, flex: 1, display: 'flex', flexDirection: 'column' }}>
                    <Typography variant="h5" fontWeight={700} sx={{ mb: 1 }}>
                      {plan.name}
                    </Typography>
                    <Box sx={{ mb: 1 }}>
                      <Typography variant="h3" fontWeight={700} component="span">
                        {formatPrice(getPrice(plan))}
                      </Typography>
                      {plan.priceMonthly && (
                        <Typography component="span" variant="body2" color="text.secondary">
                          /{billingPeriod === 'yearly' ? '年' : '月'}
                        </Typography>
                      )}
                    </Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                      {plan.monthlyLimit
                        ? `月${plan.monthlyLimit}回のAI返信生成`
                        : '無制限のAI返信生成'}
                    </Typography>

                    <List dense sx={{ flex: 1 }}>
                      {plan.features.map((feature, i) => (
                        <ListItem key={i} disableGutters sx={{ py: 0.5 }}>
                          <ListItemIcon sx={{ minWidth: 32 }}>
                            <CheckIcon color="success" fontSize="small" />
                          </ListItemIcon>
                          <ListItemText
                            primary={feature}
                            primaryTypographyProps={{ variant: 'body2' }}
                          />
                        </ListItem>
                      ))}
                    </List>

                    <Box sx={{ mt: 'auto', pt: 2 }}>
                      {isCurrentPlan ? (
                        <Button
                          variant="outlined"
                          fullWidth
                          size="large"
                          onClick={plan.id !== 'free' ? handleManageSubscription : undefined}
                          disabled={plan.id === 'free'}
                        >
                          {plan.id === 'free' ? '現在のプラン' : 'プランを管理'}
                        </Button>
                      ) : plan.id === 'free' ? (
                        <Button variant="outlined" fullWidth size="large" disabled>
                          無料
                        </Button>
                      ) : (
                        <Button
                          variant="contained"
                          fullWidth
                          size="large"
                          disabled={checkoutLoading !== null}
                          onClick={() => handleUpgrade(plan.id)}
                        >
                          {checkoutLoading === plan.id ? (
                            <CircularProgress size={24} color="inherit" />
                          ) : (
                            'アップグレード'
                          )}
                        </Button>
                      )}
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            );
          })}
        </Grid>

        {/* FAQ or additional info */}
        <Box sx={{ mt: 6, textAlign: 'center' }}>
          <Typography variant="body2" color="text.secondary">
            すべてのプランに14日間の返金保証が付いています
          </Typography>
        </Box>
      </Box>
    </MainLayout>
  );
};

export default PricingPage;
