# 実装マニュアル

口コミ自動対応SaaS（Review AI）の技術仕様・アーキテクチャ・開発ガイドを記載

---

## 1. システムアーキテクチャ

### 1.1 全体構成

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Frontend      │────▶│   Backend       │────▶│   Database      │
│   (Vercel)      │     │   (Cloud Run)   │     │   (Neon)        │
│   React + Vite  │     │   FastAPI       │     │   PostgreSQL    │
└─────────────────┘     └────────┬────────┘     └─────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │ Claude   │ │ Meta     │ │ Stripe   │
              │ API      │ │ Graph API│ │ API      │
              └──────────┘ └──────────┘ └──────────┘
                                 │
                                 ▼
                          ┌──────────┐
                          │ Google   │
                          │ Business │
                          └──────────┘
```

### 1.2 レイヤー構成

```
Frontend (React)
├── pages/          # ページコンポーネント
├── components/     # 共通コンポーネント
├── services/       # APIクライアント
├── contexts/       # グローバル状態
└── types/          # 型定義

Backend (FastAPI)
├── api/            # エンドポイント定義
│   ├── endpoints/  # 各リソースのルート
│   ├── deps.py     # 依存性注入
│   └── router.py   # ルーター集約
├── services/       # ビジネスロジック
├── models/         # SQLAlchemyモデル
├── schemas/        # Pydanticスキーマ
├── core/           # 設定・セキュリティ
├── middleware/     # ミドルウェア
└── db/             # DB接続設定
```

---

## 2. バックエンド詳細

### 2.1 APIエンドポイント一覧

| メソッド | パス | 説明 | 認証 |
|---------|------|------|------|
| POST | `/api/auth/login` | ログイン | 不要 |
| POST | `/api/auth/register` | ユーザー登録 | 不要 |
| POST | `/api/auth/refresh` | トークン更新 | 必要 |
| GET | `/api/users/me` | 現在のユーザー情報 | 必要 |
| GET | `/api/accounts` | 接続アカウント一覧 | 必要 |
| POST | `/api/accounts/connect` | アカウント接続 | 必要 |
| DELETE | `/api/accounts/{id}` | アカウント切断 | 必要 |
| PATCH | `/api/accounts/{id}/auto-reply` | 自動返信設定 | 必要 |
| GET | `/api/reviews` | 口コミ一覧 | 必要 |
| GET | `/api/reviews/{id}` | 口コミ詳細 | 必要 |
| POST | `/api/reviews/sync` | 口コミ同期 | 必要 |
| POST | `/api/replies/generate` | AI返信生成 | 必要 |
| POST | `/api/replies` | 返信作成（下書き） | 必要 |
| POST | `/api/replies/{id}/post` | 返信投稿 | 必要 |
| GET | `/api/billing/plans` | 料金プラン一覧 | 不要 |
| POST | `/api/billing/checkout` | Checkout作成 | 必要 |
| GET | `/api/billing/subscription` | サブスクリプション情報 | 必要 |
| GET | `/api/billing/usage` | 使用量情報 | 必要 |
| POST | `/api/billing/portal` | カスタマーポータル | 必要 |
| POST | `/api/billing/webhook` | Stripeイベント | 不要 |
| GET | `/api/analytics/summary` | 分析サマリー | 必要 |
| GET | `/api/health` | ヘルスチェック | 不要 |

### 2.2 データモデル

```python
# User - ユーザー
class User:
    id: UUID
    email: str
    hashed_password: str
    plan: str  # free, pro, enterprise
    stripe_customer_id: str | None
    created_at: datetime
    updated_at: datetime

# ConnectedAccount - 接続SNSアカウント
class ConnectedAccount:
    id: UUID
    user_id: UUID
    platform: str  # instagram, facebook, google
    account_name: str
    access_token: str  # 暗号化
    refresh_token: str | None
    token_expires_at: datetime
    auto_reply_enabled: bool
    auto_reply_min_rating: int  # 4 or 5
    created_at: datetime

# Review - 口コミ
class Review:
    id: UUID
    account_id: UUID
    platform: str
    external_id: str
    author_name: str
    content: str
    star_rating: int | None  # Google only
    status: str  # new, pending, replied
    sentiment: str  # angry, dissatisfied, request, normal
    urgency: str  # high, medium, low
    risk_flag: bool
    category: str
    posted_at: datetime
    fetched_at: datetime

# Reply - 返信
class Reply:
    id: UUID
    review_id: UUID
    content: str
    tone: str  # soft, casual, polite, formal
    emoji_enabled: bool
    status: str  # draft, posted
    created_at: datetime
    posted_at: datetime | None

# UsageRecord - 使用量記録
class UsageRecord:
    id: UUID
    user_id: UUID
    year_month: str  # "2026-01"
    ai_generations: int
    created_at: datetime
    updated_at: datetime
```

### 2.3 サービス層

| サービス | ファイル | 責務 |
|---------|---------|------|
| ClaudeService | `claude_service.py` | AI分析・返信生成 |
| MetaAPIService | `meta_api.py` | Instagram/Facebook連携 |
| GoogleAPIService | `google_api.py` | Google Business連携 |
| SyncService | `sync_service.py` | 口コミ同期処理 |
| AutoReplyService | `auto_reply_service.py` | 自動返信処理 |
| BillingService | `billing_service.py` | Stripe課金処理 |
| UsageService | `usage_service.py` | 使用量管理 |
| AnalyticsService | `analytics_service.py` | 分析データ集計 |

### 2.4 ミドルウェア

| ミドルウェア | ファイル | 機能 |
|-------------|---------|------|
| SecurityHeaders | `security.py` | セキュリティヘッダー付与 |
| RequestLogging | `logging.py` | リクエストログ記録 |
| RateLimit | `rate_limit.py` | レート制限（60 req/min） |

### 2.5 認証フロー

```
1. ログイン
   POST /api/auth/login
   → JWT access_token (30分) + refresh_token (7日) 発行

2. API呼び出し
   Authorization: Bearer {access_token}
   → deps.py の get_current_user で検証

3. トークン更新
   POST /api/auth/refresh
   → 新しい access_token 発行
```

---

## 3. フロントエンド詳細

### 3.1 ページ構成

| ルート | コンポーネント | 説明 |
|--------|--------------|------|
| `/login` | LoginPage | ログイン画面 |
| `/dashboard` | DashboardPage | 口コミ一覧・管理 |
| `/reviews/:id/reply` | ReplyPage | 返信作成・投稿 |
| `/pricing` | PricingPage | 料金プラン |
| `/billing/success` | BillingSuccessPage | 決済完了 |

### 3.2 主要コンポーネント

| コンポーネント | 説明 |
|---------------|------|
| Header | ヘッダー（ユーザー情報・ログアウト） |
| Sidebar | サイドナビゲーション |
| ProtectedRoute | 認証ガード |
| AnalyticsDashboard | 分析グラフ表示 |
| UsageIndicator | 使用量表示 |
| AutoReplySettings | 自動返信設定 |

### 3.3 状態管理

```typescript
// AuthContext - 認証状態
interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

// APIクライアント（Axios）
// - リクエストインターセプター: Authorizationヘッダー付与
// - レスポンスインターセプター: 401時にログアウト
```

### 3.4 型定義（types/index.ts）

フロントエンドとバックエンドで共通の型定義を使用。
主要な型：

- `User` - ユーザー情報
- `Review` - 口コミデータ
- `Reply` - 返信データ
- `ConnectedAccount` - 接続アカウント
- `PlanInfo` - 料金プラン
- `UsageInfo` - 使用量情報

---

## 4. 外部API連携

### 4.1 Claude API

```python
# 口コミ分析
async def analyze_review(content: str) -> AnalysisResult:
    # 感情: angry, dissatisfied, request, normal
    # 緊急度: high, medium, low
    # 炎上リスク: bool
    # カテゴリ: service, product, delivery, price, other

# 返信生成
async def generate_replies(
    review: str,
    tone: str,  # soft, casual, polite, formal
    emoji: bool,
    platform: str
) -> list[str]:  # 3案生成
```

### 4.2 Meta Graph API

```python
# Instagram/Facebookコメント取得
GET /{page_id}/feed?fields=comments{message,from,created_time}

# コメント返信
POST /{comment_id}/replies
Body: { message: "返信内容" }
```

### 4.3 Google Business Profile API

```python
# 口コミ取得
GET /v1/accounts/{account}/locations/{location}/reviews

# 口コミ返信
PUT /v1/{review_name}/reply
Body: { comment: "返信内容" }
```

### 4.4 Stripe API

```python
# Checkout Session作成
stripe.checkout.Session.create(
    mode="subscription",
    customer=customer_id,
    line_items=[{"price": price_id, "quantity": 1}],
    success_url="{frontend_url}/billing/success",
    cancel_url="{frontend_url}/pricing"
)

# Webhook処理
# - checkout.session.completed → プラン更新
# - customer.subscription.updated → ステータス更新
# - customer.subscription.deleted → Free降格
# - invoice.payment_failed → 支払い失敗通知
```

---

## 5. セキュリティ実装

### 5.1 認証・認可

- JWT認証（HS256）
- アクセストークン有効期限: 30分
- リフレッシュトークン有効期限: 7日
- パスワード: bcryptハッシュ化

### 5.2 データ保護

- OAuthトークン: AES-256暗号化（ENCRYPTION_KEY使用）
- 本番環境: HTTPS強制（HSTSヘッダー）
- CORS: 許可オリジンのみ

### 5.3 セキュリティヘッダー

```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
Content-Security-Policy: default-src 'none'
Strict-Transport-Security: max-age=31536000
Permissions-Policy: geolocation=(), microphone=(), camera=()
```

### 5.4 レート制限

- 全API: 60リクエスト/分
- ヘルスチェック: 制限なし
- 超過時: 429 Too Many Requests

---

## 6. 開発環境セットアップ

### 6.1 必要なツール

```bash
# Node.js (フロントエンド)
node -v  # 20.x以上

# Python (バックエンド)
python --version  # 3.12以上

# PostgreSQL
psql --version  # 15以上
```

### 6.2 環境変数

**バックエンド（backend/.env）**
```env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/review_ai
SECRET_KEY=your-secret-key
CLAUDE_API_KEY=sk-ant-...
META_APP_ID=...
META_APP_SECRET=...
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
FRONTEND_URL=http://localhost:3247
DEBUG=true
```

**フロントエンド（frontend/.env.local）**
```env
VITE_API_BASE_URL=http://localhost:8432
```

### 6.3 データベースセットアップ

```bash
# PostgreSQLでDB作成
createdb review_ai

# マイグレーション実行
cd backend
alembic upgrade head
```

### 6.4 開発サーバー起動

```bash
# ターミナル1: バックエンド
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8432

# ターミナル2: フロントエンド
cd frontend
npm run dev
```

---

## 7. テスト

### 7.1 バックエンドテスト

```bash
cd backend
pytest                    # 全テスト実行
pytest -v                 # 詳細表示
pytest tests/test_auth.py # 特定ファイル
pytest --cov=app          # カバレッジ
```

**テストファイル構成**
- `tests/test_auth.py` - 認証API
- `tests/test_reviews.py` - 口コミAPI
- `tests/test_replies.py` - 返信API
- `tests/test_accounts.py` - アカウントAPI
- `tests/test_health.py` - ヘルスチェック
- `tests/test_services.py` - サービス層

### 7.2 フロントエンドテスト

```bash
cd frontend
npm run lint              # ESLint
npm run type-check        # TypeScript型チェック
npm run build             # ビルド確認
```

---

## 8. デプロイ手順

### 8.1 バックエンド（Cloud Run）

```bash
cd backend

# 1. GCPプロジェクト設定
gcloud config set project YOUR_PROJECT_ID

# 2. API有効化
gcloud services enable containerregistry.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# 3. デプロイ
gcloud builds submit --config cloudbuild.yaml

# 4. 環境変数設定
gcloud run services update review-ai-api \
  --region asia-northeast1 \
  --set-env-vars "DATABASE_URL=..." \
  --set-env-vars "SECRET_KEY=..." \
  --set-env-vars "CLAUDE_API_KEY=..." \
  --set-env-vars "STRIPE_SECRET_KEY=..." \
  --set-env-vars "STRIPE_WEBHOOK_SECRET=..." \
  --set-env-vars "FRONTEND_URL=https://your-app.vercel.app" \
  --set-env-vars "DEBUG=false"
```

### 8.2 フロントエンド（Vercel）

```bash
cd frontend

# 1. Vercel CLI インストール
npm install -g vercel

# 2. ログイン
vercel login

# 3. デプロイ
vercel --prod

# 4. 環境変数設定（Vercelダッシュボード）
# VITE_API_BASE_URL = Cloud Run URL
```

### 8.3 Stripe Webhook設定

1. Stripeダッシュボード > Developers > Webhooks
2. エンドポイント追加: `https://your-api.run.app/api/billing/webhook`
3. イベント選択:
   - `checkout.session.completed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`

---

## 9. 運用・監視

### 9.1 ログ確認

```bash
# Cloud Logging
gcloud logging read "resource.type=cloud_run_revision" --limit 50

# エラーログのみ
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR"
```

### 9.2 ヘルスチェック

```bash
curl https://your-api.run.app/api/health
# {"status":"healthy","version":"0.1.0","database":"connected"}
```

### 9.3 ロールバック

```bash
# 前のリビジョン確認
gcloud run revisions list --service review-ai-api --region asia-northeast1

# トラフィック切り替え
gcloud run services update-traffic review-ai-api \
  --region asia-northeast1 \
  --to-revisions PREVIOUS_REVISION=100
```

---

## 10. トラブルシューティング

| 問題 | 原因 | 対処 |
|------|------|------|
| 502 Bad Gateway | コンテナ起動失敗 | ログ確認、環境変数確認 |
| 401 Unauthorized | JWT期限切れ | トークンリフレッシュ |
| 429 Too Many Requests | レート制限 | 60秒待機後リトライ |
| Stripe Webhook 400 | 署名検証失敗 | STRIPE_WEBHOOK_SECRET確認 |
| OAuth失敗 | トークン期限切れ | 再接続を促す |
| AI生成失敗 | API制限 | CLAUDE_API_KEY確認、制限確認 |
| DB接続エラー | 接続文字列不正 | DATABASE_URL確認、SSL設定確認 |

---

## 11. コーディング規約

詳細は `CLAUDE.md` を参照。

### 主なルール

- TypeScript: strictモード
- Python: flake8 + black準拠
- インデント: 2スペース（TS）/ 4スペース（Python）
- 関数: 100行以下
- ファイル: 700行以下

---

*最終更新: 2026-01-05*
