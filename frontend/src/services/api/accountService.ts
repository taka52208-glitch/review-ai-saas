/**
 * Account API Service
 * Handles account-related API calls including auto-reply settings
 */

import { apiClient } from './client';
import type { AutoReplySettings, AutoReplySettingsUpdate, ConnectedAccount } from '../../types';

export const accountService = {
  /**
   * Get all connected accounts
   */
  async getAccounts(): Promise<ConnectedAccount[]> {
    const response = await apiClient.get<ConnectedAccount[]>('/accounts');
    return response.data;
  },

  /**
   * Get auto-reply settings for an account
   */
  async getAutoReplySettings(accountId: string): Promise<AutoReplySettings> {
    const response = await apiClient.get<AutoReplySettings>(
      `/accounts/${accountId}/auto-reply-settings`
    );
    return response.data;
  },

  /**
   * Update auto-reply settings for an account
   */
  async updateAutoReplySettings(
    accountId: string,
    settings: AutoReplySettingsUpdate
  ): Promise<AutoReplySettings> {
    const response = await apiClient.patch<AutoReplySettings>(
      `/accounts/${accountId}/auto-reply-settings`,
      settings
    );
    return response.data;
  },

  /**
   * Delete a connected account
   */
  async deleteAccount(accountId: string): Promise<void> {
    await apiClient.delete(`/accounts/${accountId}`);
  },
};
