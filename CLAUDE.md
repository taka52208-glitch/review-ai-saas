# プロジェクト設定

## 基本設定
```yaml
プロジェクト名: 口コミ自動対応SaaS
開始日: 2026-01-03
技術スタック:
  frontend: React 18 + TypeScript 5 + MUI v6 + Vite 5
  backend: Python 3.12 + FastAPI + SQLAlchemy 2.0
  database: PostgreSQL (Neon)
```

## 開発環境
```yaml
ポート設定:
  frontend: 3247
  backend: 8432
  database: 5433

環境変数:
  設定ファイル: .env.local（ルートディレクトリ）
  必須項目:
    - DATABASE_URL
    - ANTHROPIC_API_KEY
    - META_APP_ID
    - META_APP_SECRET
    - GOOGLE_CLIENT_ID
    - GOOGLE_CLIENT_SECRET
    - JWT_SECRET_KEY
    - ENCRYPTION_KEY (トークン暗号化用)
```

## テスト認証情報
```yaml
開発用アカウント:
  email: test@review-ai.local
  password: TestPass123!

外部サービス:
  Meta: Sandboxモードで開発
  Google: テストユーザー設定で開発
  Claude: APIキーで直接接続
```

## コーディング規約

### 命名規則
```yaml
ファイル名:
  - コンポーネント: PascalCase.tsx (例: ReviewList.tsx)
  - ユーティリティ: camelCase.ts (例: formatDate.ts)
  - 定数: UPPER_SNAKE_CASE.ts (例: API_ENDPOINTS.ts)
  - Pythonモジュール: snake_case.py (例: review_service.py)

変数・関数:
  - TypeScript変数: camelCase
  - TypeScript関数: camelCase
  - Python変数: snake_case
  - Python関数: snake_case
  - 定数: UPPER_SNAKE_CASE
  - 型/インターフェース: PascalCase
  - Pythonクラス: PascalCase
```

### コード品質
```yaml
必須ルール:
  - TypeScript: strictモード有効
  - 未使用の変数/import禁止
  - console.log本番環境禁止
  - エラーハンドリング必須
  - 関数行数: 100行以下
  - ファイル行数: 700行以下
  - 複雑度(McCabe): 10以下
  - 行長: 120文字

フォーマット:
  - インデント: スペース2つ (TypeScript) / スペース4つ (Python)
  - セミコロン: あり (TypeScript)
  - クォート: シングル (TypeScript) / ダブル (Python)
```

## プロジェクト固有ルール

### APIエンドポイント
```yaml
命名規則:
  - RESTful形式を厳守
  - 複数形を使用 (/reviews, /accounts)
  - ケバブケース使用 (/connected-accounts)

主要エンドポイント:
  - GET /api/accounts - 接続アカウント一覧
  - POST /api/accounts/connect - アカウント接続
  - DELETE /api/accounts/:id - アカウント切断
  - GET /api/reviews - 口コミ一覧
  - POST /api/reviews/sync - 口コミ同期
  - GET /api/reviews/:id - 口コミ詳細
  - POST /api/replies/generate - AI返信生成
  - POST /api/replies/:id/post - 返信投稿
  - GET /api/health - ヘルスチェック
```

### 型定義
```yaml
配置:
  frontend: src/types/index.ts
  backend: src/schemas/

同期ルール:
  - フロントエンドとバックエンドで型定義を一致させる
  - OpenAPI仕様書から自動生成を推奨
```

### セキュリティ
```yaml
トークン管理:
  - OAuthアクセストークンはAES-256で暗号化
  - JWTは短い有効期限（1時間）+ リフレッシュトークン
  - 環境変数で機密情報を管理

API制限対応:
  - Rate Limit超過時は指数バックオフでリトライ
  - 各プラットフォームの制限を遵守
```

## 最新技術情報（知識カットオフ対応）
```yaml
注意点:
  - Instagram Basic Display APIは2024年12月4日に廃止済み
  - Instagram Graph APIはBusiness/Creatorアカウント専用
  - Meta App Reviewは2-6週間かかる
  - Google Business Profile Q&A APIは2025年11月3日に廃止予定
```

## ディレクトリ構成
```
口コミ自動対応のSaasサービスの開発/
├── CLAUDE.md
├── docs/
│   ├── requirements.md
│   └── SCOPE_PROGRESS.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── types/
│   │   ├── utils/
│   │   └── stores/
│   ├── eslint.config.js
│   └── .prettierrc
└── backend/
    ├── src/
    │   ├── api/
    │   ├── services/
    │   ├── models/
    │   ├── schemas/
    │   └── utils/
    ├── .flake8
    └── pyproject.toml
```
