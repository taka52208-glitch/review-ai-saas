# Review AI - 口コミ自動対応SaaS

店舗・企業がSNS/口コミへの返信業務をAIで効率化し、炎上リスクを低減しながら顧客対応品質を維持できるB2B SaaSプラットフォーム

## 主要機能

- **口コミ一元管理**: Instagram/Facebook/Google Business Profileからの口コミを一括取得
- **AI分析**: 感情分類・緊急度判定・炎上リスク判定・カテゴリ分類
- **AI返信生成**: プラットフォーム別トーン最適化、複数案生成
- **返信投稿**: 下書き保存・手動承認後に各プラットフォームへ投稿
- **条件付き自動返信**: 高評価 + 炎上リスクなしの口コミは自動返信
- **サブスクリプション課金**: Stripe連携（Free/Pro/Enterprise）

## 技術スタック

| 領域 | 技術 |
|------|------|
| フロントエンド | React 18 + TypeScript 5 + MUI v6 + Vite 5 |
| バックエンド | Python 3.12 + FastAPI + SQLAlchemy 2.0 |
| データベース | PostgreSQL (Neon) |
| AI | Claude API (Anthropic) |
| 決済 | Stripe |
| インフラ | Google Cloud Run + Vercel |

## クイックスタート

### 前提条件

- Node.js 20+
- Python 3.12+
- PostgreSQL 15+

### フロントエンド

```bash
cd frontend
npm install
cp .env.example .env.local
# .env.local を編集
npm run dev
# http://localhost:3247 でアクセス
```

### バックエンド

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
cp .env.example .env
# .env を編集
alembic upgrade head
uvicorn app.main:app --reload --port 8432
# http://localhost:8432/docs でAPIドキュメント
```

## ドキュメント

| ドキュメント | 説明 |
|-------------|------|
| [docs/requirements.md](docs/requirements.md) | 要件定義書 |
| [docs/IMPLEMENTATION_MANUAL.md](docs/IMPLEMENTATION_MANUAL.md) | 実装マニュアル |
| [docs/PRODUCTION_CHECKLIST.md](docs/PRODUCTION_CHECKLIST.md) | 本番運用チェックリスト |
| [docs/SCOPE_PROGRESS.md](docs/SCOPE_PROGRESS.md) | 進捗管理表 |
| [CLAUDE.md](CLAUDE.md) | プロジェクト設定・コーディング規約 |

## ディレクトリ構成

```
├── README.md                 # 本ファイル
├── CLAUDE.md                 # プロジェクト設定
├── docs/
│   ├── requirements.md       # 要件定義書
│   ├── IMPLEMENTATION_MANUAL.md  # 実装マニュアル
│   ├── PRODUCTION_CHECKLIST.md   # 本番運用チェックリスト
│   └── SCOPE_PROGRESS.md     # 進捗管理表
├── mockups/                  # UIモックアップ (HTML)
├── frontend/                 # フロントエンドソースコード
│   ├── src/
│   │   ├── components/       # 共通コンポーネント
│   │   ├── pages/            # ページコンポーネント
│   │   ├── services/         # APIサービス
│   │   ├── contexts/         # React Context
│   │   ├── hooks/            # カスタムフック
│   │   ├── theme/            # MUIテーマ
│   │   └── types/            # TypeScript型定義
│   └── ...
└── backend/                  # バックエンドソースコード
    ├── app/
    │   ├── api/              # APIエンドポイント
    │   ├── core/             # 設定・セキュリティ
    │   ├── db/               # データベース設定
    │   ├── middleware/       # ミドルウェア
    │   ├── models/           # SQLAlchemyモデル
    │   ├── schemas/          # Pydanticスキーマ
    │   └── services/         # ビジネスロジック
    ├── alembic/              # DBマイグレーション
    └── tests/                # テストコード
```

## ライセンス

Proprietary - All Rights Reserved

## サポート

技術的な質問は実装マニュアルを参照してください。
