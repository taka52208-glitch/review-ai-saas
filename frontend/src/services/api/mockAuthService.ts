import type { User, LoginCredentials, AuthResponse } from '../../types';

// モックユーザーデータ
const MOCK_USERS: { email: string; password: string; user: User }[] = [
  {
    email: 'test@review-ai.local',
    password: 'TestPass123!',
    user: {
      id: 'user-001',
      email: 'test@review-ai.local',
      name: 'テストユーザー',
      createdAt: '2026-01-01T00:00:00Z',
      updatedAt: '2026-01-01T00:00:00Z',
    },
  },
  {
    email: 'demo@example.com',
    password: 'demo123',
    user: {
      id: 'user-002',
      email: 'demo@example.com',
      name: 'デモユーザー',
      createdAt: '2026-01-01T00:00:00Z',
      updatedAt: '2026-01-01T00:00:00Z',
    },
  },
];

// トークン生成（モック）
const generateToken = (): string => {
  return `mock-token-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

// ログイン処理（モック）
export const mockLogin = async (credentials: LoginCredentials): Promise<AuthResponse> => {
  // 遅延をシミュレート
  await new Promise((resolve) => setTimeout(resolve, 500));

  const foundUser = MOCK_USERS.find(
    (u) => u.email === credentials.email && u.password === credentials.password
  );

  if (!foundUser) {
    throw new Error('メールアドレスまたはパスワードが正しくありません');
  }

  return {
    user: foundUser.user,
    accessToken: generateToken(),
    refreshToken: generateToken(),
  };
};

// ログアウト処理（モック）
export const mockLogout = async (): Promise<void> => {
  await new Promise((resolve) => setTimeout(resolve, 200));
};

// 現在のユーザー取得（モック）
export const mockGetCurrentUser = async (token: string): Promise<User | null> => {
  await new Promise((resolve) => setTimeout(resolve, 300));

  // トークンが存在すればデモユーザーを返す（実際のAPIではトークン検証を行う）
  if (token && token.startsWith('mock-token-')) {
    return MOCK_USERS[0].user;
  }

  return null;
};

// トークンリフレッシュ（モック）
export const mockRefreshToken = async (refreshToken: string): Promise<{ accessToken: string }> => {
  await new Promise((resolve) => setTimeout(resolve, 300));

  if (!refreshToken || !refreshToken.startsWith('mock-token-')) {
    throw new Error('Invalid refresh token');
  }

  return {
    accessToken: generateToken(),
  };
};
