# 口コミ自動対応SaaS - 要件定義書

## 要件定義の作成原則
- **「あったらいいな」は絶対に作らない**
- **拡張可能性のための余分な要素は一切追加しない**
- **将来の「もしかして」のための準備は禁止**
- **今、ここで必要な最小限の要素のみ**

---

## 1. プロジェクト概要

### 1.1 成果目標
店舗・企業がSNS/口コミへの返信業務をAIで効率化し、炎上リスクを低減しながら顧客対応品質を維持できるB2B SaaSプラットフォーム

### 1.2 成功指標

#### 定量的指標
- 返信作成時間の削減率: 手動対応比で70%以上短縮
- 炎上リスク検知精度: 95%以上の精度でリスク判定
- 平均返信時間: 24時間以内の返信率90%以上

#### 定性的指標
- 運用負荷軽減: 担当者が「返信業務が楽になった」と感じる
- 返信品質の一貫性: ブランドトーンを維持した返信ができる
- 安心感: 炎上リスクのある投稿を見逃さない安心感

---

## 2. システム全体像

### 2.1 主要機能一覧
- **口コミ・コメント取得**: Instagram/Facebook/Googleから一元取得
- **AI分析**: 感情分類・緊急度判定・炎上リスク判定・カテゴリ分類
- **AI返信生成**: プラットフォーム別トーン最適化、複数案生成
- **返信投稿**: 下書き保存・手動承認後に投稿

### 2.2 対象プラットフォーム（MVP）
| プラットフォーム | コメント取得 | コメント返信 | 備考 |
|-----------------|-------------|-------------|------|
| Instagram | ○ | ○ | Business/Creatorアカウント限定 |
| Facebook | ○ | ○ | ページ管理者権限が必要 |
| Google Business Profile | ○ | ○ | 星評価取得可能 |
| ~~TikTok~~ | - | - | MVPから除外（返信API未提供） |

### 2.3 MVPの範囲
- 認証: シンプルなログイン機能のみ
- チーム管理: なし（単一ユーザー想定）
- 課金: なし（後続フェーズで追加）
- 自動返信: なし（手動承認のみ）

---

## 3. ページ詳細仕様

### 3.1 P-001: 口コミ管理ダッシュボード

#### 目的
全プラットフォームの口コミ・コメントを一元管理し、AI分析結果を基に優先度を判断して効率的に対応する

#### 主要機能
- SNSアカウント接続（OAuth認証）
- 口コミ・コメント一覧表示（プラットフォーム別タブ）
- ステータス管理（新着/未返信/返信済み）
- AI分析結果表示（感情/緊急度/炎上リスク/カテゴリ）
- 星評価表示（Google）
- フィルター・検索機能

#### 必要な操作
| 操作種別 | 操作内容 | 必要な入力 | 期待される出力 |
|---------|---------|-----------|---------------|
| 取得 | SNSアカウント一覧取得 | ユーザーID | 接続済みアカウント一覧 |
| 作成 | SNSアカウント接続 | OAuth認証情報 | 接続成功/失敗 |
| 取得 | 口コミ一覧取得 | プラットフォーム、フィルター条件 | 口コミ一覧+AI分析結果 |
| 更新 | ステータス更新 | 口コミID、新ステータス | 更新結果 |
| 削除 | SNSアカウント切断 | アカウントID | 切断成功/失敗 |

#### 処理フロー
1. ユーザーがSNSアカウントを接続（OAuth認証）
2. システムが定期的に口コミ・コメントを取得
3. Claude APIで自動分析（感情/緊急度/炎上リスク/カテゴリ）
4. 分析結果付きで一覧表示
5. ユーザーが口コミを選択して返信作成ページへ遷移

#### データ構造（概念）
```yaml
ConnectedAccount:
  識別子: account_id（UUID）
  基本情報:
    - platform（必須）: instagram | facebook | google
    - account_name（必須）: 表示名
    - access_token（必須）: 暗号化して保存
    - refresh_token（任意）: トークン更新用
    - token_expires_at（必須）: トークン有効期限
  メタ情報:
    - created_at
    - updated_at
  関連:
    - User（多対1）

Review:
  識別子: review_id（UUID）
  基本情報:
    - platform（必須）: instagram | facebook | google
    - external_id（必須）: プラットフォーム側のID
    - author_name（必須）: 投稿者名
    - content（必須）: 口コミ本文
    - star_rating（任意）: 星評価（Googleのみ、1-5）
    - posted_at（必須）: 投稿日時
  ステータス:
    - status（必須）: new | pending | replied
  AI分析結果:
    - sentiment（必須）: angry | dissatisfied | request | normal
    - urgency（必須）: high | medium | low
    - risk_flag（必須）: boolean
    - category（必須）: service | product | delivery | price | other
  メタ情報:
    - fetched_at
    - analyzed_at
  関連:
    - ConnectedAccount（多対1）
    - Reply（1対多）
```

---

### 3.2 P-002: 返信作成・投稿

#### 目的
AIで最適な返信文を生成し、確認・編集後にプラットフォームへ投稿する

#### 主要機能
- 口コミ原文表示
- AI分析詳細表示
- AI返信生成（複数案）
- トーン調整（プラットフォーム別最適化）
- 絵文字ON/OFF切替
- 返信文編集
- 下書き保存
- 投稿実行

#### 必要な操作
| 操作種別 | 操作内容 | 必要な入力 | 期待される出力 |
|---------|---------|-----------|---------------|
| 取得 | 口コミ詳細取得 | 口コミID | 口コミ詳細+AI分析結果 |
| 作成 | AI返信生成 | 口コミID、トーン設定、絵文字設定 | 返信案3件 |
| 作成 | 下書き保存 | 口コミID、返信文 | 保存成功/失敗 |
| 作成 | 返信投稿 | 口コミID、返信文 | 投稿成功/失敗 |

#### 処理フロー
1. 口コミ詳細とAI分析結果を表示
2. ユーザーがトーン・絵文字設定を選択
3. 「返信を生成」ボタンでClaude APIが3案生成
4. ユーザーが案を選択または編集
5. 「下書き保存」または「投稿する」を選択
6. 投稿時はプラットフォームAPIで返信を送信
7. ステータスを「返信済み」に更新

#### データ構造（概念）
```yaml
Reply:
  識別子: reply_id（UUID）
  基本情報:
    - content（必須）: 返信本文
    - tone（必須）: soft | casual | polite | formal
    - emoji_enabled（必須）: boolean
    - status（必須）: draft | posted
  メタ情報:
    - created_at
    - posted_at
  関連:
    - Review（多対1）

AIGenerationLog:
  識別子: log_id（UUID）
  基本情報:
    - review_id（必須）: 対象口コミID
    - prompt（必須）: 生成時のプロンプト
    - generated_replies（必須）: 生成された3案（JSON）
    - selected_index（任意）: 選択された案のインデックス
    - model（必須）: 使用モデル名
    - tokens_used（必須）: 使用トークン数
  メタ情報:
    - created_at
```

---

## 4. データ設計概要

### 4.1 主要エンティティ

```yaml
User:
  概要: システム利用者
  主要属性:
    - email, password_hash
  関連:
    - ConnectedAccount（1対多）

ConnectedAccount:
  概要: 接続されたSNSアカウント
  主要属性:
    - platform, account_name, access_token, token_expires_at
  関連:
    - User（多対1）
    - Review（1対多）

Review:
  概要: 取得した口コミ・コメント
  主要属性:
    - platform, external_id, author_name, content, star_rating
    - status, sentiment, urgency, risk_flag, category
  関連:
    - ConnectedAccount（多対1）
    - Reply（1対多）

Reply:
  概要: 返信データ（下書き・投稿済み）
  主要属性:
    - content, tone, emoji_enabled, status
  関連:
    - Review（多対1）
```

### 4.2 エンティティ関係図
```
User ─── ConnectedAccount ─── Review ─── Reply
  │           │                  │
  │           │                  └── AIGenerationLog
  │           │
  └───────────┘（1対多）
```

### 4.3 バリデーションルール
```yaml
メールアドレス:
  - ルール: 有効なメール形式
  - 理由: アカウント識別のため

パスワード:
  - ルール: 8文字以上
  - 理由: セキュリティ確保のため

返信本文:
  - ルール: 1文字以上、プラットフォーム上限以下
  - 理由: 空投稿防止、API制限対応

アクセストークン:
  - ルール: AES-256で暗号化して保存
  - 理由: セキュリティ確保のため
```

---

## 5. 制約事項

### 外部API制限
| プラットフォーム | 制限内容 |
|-----------------|---------|
| Instagram | 200リクエスト/時間、書き込み60回/時間 |
| Facebook | 200リクエスト/時間/ユーザー |
| Google Business Profile | 10回/分/プロフィール（編集操作） |
| Claude API | Tier依存（50 RPM〜） |

### 技術的制約
- Instagram/Facebook: Business/Creatorアカウントのみ対応
- Google: Organization登録・API申請が必要
- 全プラットフォーム: OAuth認証によるユーザー同意が必須

---

## 5.1 セキュリティ要件

### 基本方針
本プロジェクトは **CVSS 3.1（Common Vulnerability Scoring System）** に準拠したセキュリティ要件を満たすこと。

### プロジェクト固有の必須要件

**認証機能（MVP含む）**:
- ブルートフォース攻撃対策（アカウントロックアウト）
- パスワードポリシー（8文字以上）
- セッション管理（タイムアウト、CSRF対策）

**OAuthトークン管理**:
- アクセストークンはAES-256で暗号化して保存
- リフレッシュトークンの安全な管理
- トークン漏洩時の即時無効化機能

**その他の一般要件**:
- HTTPSの強制（本番環境）
- セキュリティヘッダー設定（本番環境）
- 入力値のサニタイゼーション
- エラーメッセージでの情報漏洩防止

---

### 運用要件：可用性とヘルスチェック

**ヘルスチェックエンドポイント（必須）**:
- エンドポイント: `/api/health`
- 目的: Cloud Runでのliveness/readinessプローブ
- 要件: データベース接続確認、5秒以内の応答

**グレースフルシャットダウン（必須）**:
- SIGTERMシグナルハンドラーの実装
- 進行中のリクエスト完了まで待機
- タイムアウト: 8秒（Cloud Runの10秒制限に対応）

---

## 6. 複合API処理（バックエンド内部処理）

### 複合処理-001: 口コミ取得・AI分析
**トリガー**: 定期実行（5分間隔）またはユーザーの手動更新
**フロントエンドAPI**: POST /api/reviews/sync
**バックエンド内部処理**:
1. 接続済み全アカウントのトークン有効性確認
2. 各プラットフォームAPIから新規口コミ取得
3. 取得した口コミをDBに保存
4. Claude APIで感情分析・緊急度判定・炎上リスク判定
5. 分析結果をDBに保存
**結果**: 同期完了通知（取得件数）
**外部サービス依存**: Meta Graph API, Google Business Profile API, Claude API

### 複合処理-002: AI返信生成
**トリガー**: 「返信を生成」ボタンクリック
**フロントエンドAPI**: POST /api/replies/generate
**バックエンド内部処理**:
1. 口コミ本文とAI分析結果を取得
2. プラットフォーム別トーン設定を適用
3. Claude APIで返信案を3件生成
4. 生成ログをDBに保存
**結果**: 返信案3件
**外部サービス依存**: Claude API

### 複合処理-003: 返信投稿
**トリガー**: 「投稿する」ボタンクリック
**フロントエンドAPI**: POST /api/replies/{reply_id}/post
**バックエンド内部処理**:
1. 返信内容とプラットフォーム情報を取得
2. 対象プラットフォームAPIで返信を投稿
3. 投稿成功時、ステータスを「返信済み」に更新
4. 口コミのステータスも「返信済み」に更新
**結果**: 投稿成功/失敗
**外部サービス依存**: Meta Graph API または Google Business Profile API

---

## 7. 技術スタック

### フロントエンド
```yaml
フレームワーク: React 18
言語: TypeScript 5
UIライブラリ: MUI v6
状態管理: Zustand
ルーティング: React Router v6
データフェッチ: React Query
ビルドツール: Vite 5
```

### バックエンド
```yaml
言語: Python 3.12
フレームワーク: FastAPI
ORM: SQLAlchemy 2.0
非同期処理: asyncio + httpx
```

### データベース
```yaml
メインDB: PostgreSQL（Neon）
```

### インフラ
```yaml
フロントエンド: Vercel
バックエンド: Google Cloud Run
```

---

## 8. 必要な外部サービス・アカウント

### 必須サービス
| サービス名 | 用途 | 取得先 | 備考 |
|-----------|------|--------|------|
| Meta Developer | Instagram/Facebook API | https://developers.facebook.com | App Review必須（2-6週間） |
| Google Cloud Platform | GBP API | https://console.cloud.google.com | Organization登録・API申請必須 |
| Anthropic | Claude API | https://console.anthropic.com | 従量課金 |
| Neon | PostgreSQL | https://neon.tech | 無料枠あり |
| Vercel | フロントエンドホスティング | https://vercel.com | 無料枠あり |
| Google Cloud | バックエンドホスティング | https://console.cloud.google.com | 無料枠あり |

---

## 9. 今後の拡張予定

**原則**: 拡張予定があっても、必要最小限の実装のみを行う

Phase 11: 機能拡張オーケストレーターで追加実装予定:
- TikTok対応（公式API提供時）
- チーム管理（メンバー招待、権限管理）
- 条件付き自動返信（★4以上のみ、炎上リスクなしのみ）
- Stripe課金連携（プラン別制限）
- ダッシュボード・分析機能
- 返信履歴・ログ機能

---

*最終更新: 2026-01-03*
