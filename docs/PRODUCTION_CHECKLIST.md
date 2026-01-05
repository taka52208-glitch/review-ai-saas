# 本番運用チェックリスト

## 1. デプロイ前チェック

### 環境変数
- [ ] `SECRET_KEY` - 本番用の安全なキーを生成 (`openssl rand -hex 32`)
- [ ] `DATABASE_URL` - Neon PostgreSQL接続文字列（`?sslmode=require`付き）
- [ ] `CLAUDE_API_KEY` - Anthropic APIキー
- [ ] `CORS_ORIGINS` - 本番フロントエンドURL
- [ ] `DEBUG=false` - デバッグモードOFF
- [ ] `META_APP_ID` / `META_APP_SECRET` - Meta API認証情報
- [ ] `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` - Google API認証情報
- [ ] `STRIPE_SECRET_KEY` - Stripe本番シークレットキー（sk_live_...）
- [ ] `STRIPE_PUBLISHABLE_KEY` - Stripe本番公開キー（pk_live_...）
- [ ] `STRIPE_WEBHOOK_SECRET` - StripeWebhookシークレット（whsec_...）
- [ ] `FRONTEND_URL` - 本番フロントエンドURL（Stripe決済後リダイレクト用）

### データベース
- [ ] Neonプロジェクト作成
- [ ] データベース作成
- [ ] マイグレーション実行: `alembic upgrade head`
- [ ] 接続テスト完了

### 外部サービス
- [ ] Claude API - キー取得・動作確認
- [ ] Meta Graph API - App Review完了
- [ ] Google Business Profile API - API有効化・OAuth設定
- [ ] Stripe - 本番アカウント設定・Webhook設定

---

## 2. Cloud Run デプロイ

### 初回セットアップ
```bash
# GCPプロジェクト選択
gcloud config set project YOUR_PROJECT_ID

# Container Registry API有効化
gcloud services enable containerregistry.googleapis.com

# Cloud Run API有効化
gcloud services enable run.googleapis.com

# Cloud Build API有効化
gcloud services enable cloudbuild.googleapis.com
```

### デプロイ実行
```bash
# 方法1: Cloud Build使用
gcloud builds submit --config cloudbuild.yaml

# 方法2: 手動デプロイ
./deploy.sh YOUR_PROJECT_ID asia-northeast1
```

### 環境変数設定
```bash
gcloud run services update review-ai-api \
  --region asia-northeast1 \
  --set-env-vars "DATABASE_URL=postgresql+asyncpg://..." \
  --set-env-vars "SECRET_KEY=..." \
  --set-env-vars "CLAUDE_API_KEY=..." \
  --set-env-vars "CORS_ORIGINS=[\"https://your-app.vercel.app\"]" \
  --set-env-vars "DEBUG=false"
```

---

## 3. Vercel デプロイ

### 初回セットアップ
```bash
cd frontend
npm install -g vercel
vercel login
```

### デプロイ実行
```bash
vercel --prod
```

### 環境変数設定
Vercelダッシュボードで設定:
- `VITE_API_BASE_URL` = Cloud Run URL

---

## 4. デプロイ後確認

### ヘルスチェック
```bash
# バックエンド
curl https://YOUR_CLOUD_RUN_URL/api/health

# 期待されるレスポンス
# {"status":"healthy","version":"0.1.0","database":"connected"}
```

### 機能テスト
- [ ] ログイン・認証
- [ ] SNSアカウント接続（OAuth）
- [ ] 口コミ同期
- [ ] AI分析
- [ ] 返信生成
- [ ] 返信投稿
- [ ] サブスクリプション購入（Stripe Checkout）
- [ ] Webhook受信（subscription.created等）
- [ ] 使用量制限の動作確認
- [ ] 自動返信の動作確認

---

## 4.1 Stripe本番設定

### アカウント設定
1. Stripeダッシュボード > 設定 > アカウント情報
2. 本番モードに切り替え（テストモードOFF）
3. 事業情報の入力完了を確認

### 商品・価格設定
```bash
# Stripeダッシュボードで商品を作成
# Products > Add product

# Pro Plan
- Name: Pro Plan
- Monthly: ¥2,980/月 (price_pro_monthly)
- Yearly: ¥29,800/年 (price_pro_yearly)

# Enterprise Plan
- Name: Enterprise Plan
- Monthly: ¥9,800/月 (price_enterprise_monthly)
- Yearly: ¥98,000/年 (price_enterprise_yearly)
```

### Webhook設定
1. Stripeダッシュボード > Developers > Webhooks
2. 「Add endpoint」をクリック
3. エンドポイントURL: `https://YOUR_CLOUD_RUN_URL/api/billing/webhook`
4. イベント選択:
   - `checkout.session.completed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
5. Webhook秘密鍵をコピーして環境変数に設定

### 確認事項
- [ ] 本番APIキー取得済み
- [ ] 商品・価格ID確認済み
- [ ] Webhookエンドポイント設定済み
- [ ] テスト決済成功

---

## 5. モニタリング設定

### Cloud Logging
1. GCPコンソール > Logging > Logs Explorer
2. フィルタ: `resource.type="cloud_run_revision"`
3. 重要ログ監視:
   - `severity>=ERROR`
   - `httpRequest.status>=500`

### アラート設定（推奨）
- エラーレート > 1% でアラート
- レスポンス時間 > 3秒 でアラート
- 5xx エラー発生時にメール通知

---

## 6. セキュリティ確認

### 必須項目
- [ ] HTTPS強制（Cloud Runデフォルト）
- [ ] セキュリティヘッダー有効
- [ ] レート制限有効（60 req/min）
- [ ] JWT秘密鍵変更済み
- [ ] デバッグモードOFF
- [ ] OpenAPI/Docsエンドポイント無効化

### 推奨項目
- [ ] WAF設定（Cloud Armor）
- [ ] VPC設定（プライベート通信）
- [ ] シークレット管理（Secret Manager）

---

## 7. バックアップ・復旧

### データベースバックアップ
- Neonは自動バックアップ機能あり
- Point-in-Time Recovery対応

### 復旧手順
1. Neonコンソールでバックアップ選択
2. 新しいブランチとして復元
3. アプリケーションの接続先変更

---

## 8. 運用コマンド

### ログ確認
```bash
gcloud logging read "resource.type=cloud_run_revision AND severity>=WARNING" --limit 50
```

### サービス状態確認
```bash
gcloud run services describe review-ai-api --region asia-northeast1
```

### スケーリング設定変更
```bash
gcloud run services update review-ai-api \
  --region asia-northeast1 \
  --min-instances 1 \
  --max-instances 20
```

### ロールバック
```bash
# 前のリビジョンにトラフィック振り分け
gcloud run services update-traffic review-ai-api \
  --region asia-northeast1 \
  --to-revisions PREVIOUS_REVISION=100
```

---

## 9. トラブルシューティング

### よくある問題

| 症状 | 原因 | 対処 |
|------|------|------|
| 502 Bad Gateway | コンテナ起動失敗 | ログ確認、環境変数確認 |
| 503 Service Unavailable | コールドスタート | min-instances=1 設定 |
| 401 Unauthorized | JWT期限切れ | トークンリフレッシュ |
| 429 Too Many Requests | レート制限 | 待機後リトライ |
| DB接続エラー | 接続文字列不正 | DATABASE_URL確認 |
| Stripe Webhook 400 | 署名検証失敗 | STRIPE_WEBHOOK_SECRET確認 |
| 決済後リダイレクト失敗 | FRONTEND_URL不正 | 環境変数確認 |
| AI返信生成制限 | 月間制限到達 | プランアップグレード案内 |

---

*最終更新: 2026-01-05*
