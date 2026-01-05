/**
 * Billing API Service
 * Handles subscription and usage management
 */

import { apiClient } from './client';
import type { PlanInfo, UsageInfo, SubscriptionInfo, BillingPeriod } from '../../types';

interface ApiPlanInfo {
  id: string;
  name: string;
  monthly_limit: number | null;
  price_monthly: number | null;
  price_yearly: number | null;
  features: string[];
}

interface PlansResponse {
  plans: ApiPlanInfo[];
}

interface CheckoutResponse {
  checkout_url: string;
  session_id: string;
}

interface PortalResponse {
  url: string;
}

export const billingService = {
  /**
   * Get available subscription plans
   */
  async getPlans(): Promise<PlanInfo[]> {
    const response = await apiClient.get<PlansResponse>('/api/billing/plans');
    return response.data.plans.map((plan) => ({
      ...plan,
      id: plan.id as PlanInfo['id'],
      monthlyLimit: plan.monthly_limit ?? null,
      priceMonthly: plan.price_monthly ?? null,
      priceYearly: plan.price_yearly ?? null,
    }));
  },

  /**
   * Create checkout session and redirect to Stripe
   */
  async createCheckout(planId: string, billingPeriod: BillingPeriod): Promise<string> {
    const response = await apiClient.post<CheckoutResponse>('/api/billing/checkout', {
      plan_id: planId,
      billing_period: billingPeriod,
    });
    // Redirect to Stripe Checkout
    window.location.href = response.data.checkout_url;
    return response.data.session_id;
  },

  /**
   * Get current subscription information
   */
  async getSubscription(): Promise<SubscriptionInfo> {
    const response = await apiClient.get('/api/billing/subscription');
    return {
      plan: response.data.plan,
      status: response.data.status,
      currentPeriodEnd: response.data.current_period_end,
      stripeSubscriptionId: response.data.stripe_subscription_id,
    };
  },

  /**
   * Get current usage information
   */
  async getUsage(): Promise<UsageInfo> {
    const response = await apiClient.get('/api/billing/usage');
    return {
      used: response.data.used,
      limit: response.data.limit,
      yearMonth: response.data.year_month,
      percentage: response.data.percentage,
    };
  },

  /**
   * Open Stripe Customer Portal for subscription management
   */
  async openCustomerPortal(): Promise<void> {
    const response = await apiClient.post<PortalResponse>('/api/billing/portal');
    window.location.href = response.data.url;
  },
};
