# Iceberg Geo Map Application

Apache Iceberg v3のgeo機能を検証するための地図WEBアプリケーション
![](./e1.png)

## Overview

このアプリケーションは、Apache Iceberg v3のGeometryとGeographyデータ型を使用して、アメリカ全土に分散した正六角形のポリゴンを保存・表示します。分割画面で両方のデータ型を並べて比較でき、Icebergの地理空間機能を実際に体験できます。

### 主な特徴

- **広域分散データ**: アメリカ50州 + ラスベガスに合計255個の正六角形ポリゴン
- **各州に5つのポリゴン**: 中央、北、南、東、西に配置（重ならないように配置）
- **10kmサイズ**: 各ポリゴンは直径約10kmの正六角形
- **2つのデータ型**: GeometryとGeographyで同じデータを保存・比較
- **WKB形式**: Well-Known Binary形式で地理空間データを効率的に保存

## System Architecture

本システムは3層アーキテクチャで構成されています：

```
┌─────────────────────────────────────────┐
│         Web Browser (Client)            │
│  ┌─────────────┐  ┌─────────────┐     │
│  │ Geometry    │  │ Geography   │     │
│  │ Map View    │  │ Map View    │     │
│  └─────────────┘  └─────────────┘     │
└─────────────────────────────────────────┘
                    │
                    │ HTTP/REST API
                    ▼
┌─────────────────────────────────────────┐
│         FastAPI Web Server              │
│  ┌──────────────────────────────────┐  │
│  │  API Endpoints                    │  │
│  │  - GET /polygons/geometry         │  │
│  │  - GET /polygons/geography        │  │
│  │  - GET /health                    │  │
│  └──────────────────────────────────┘  │
│  ┌──────────────────────────────────┐  │
│  │  Data Service Layer               │  │
│  └──────────────────────────────────┘  │
└─────────────────────────────────────────┘
                    │
                    │ PyIceberg API
                    ▼
┌─────────────────────────────────────────┐
│      Apache Iceberg Storage             │
│  ┌─────────────┐  ┌─────────────┐     │
│  │ Geometry    │  │ Geography   │     │
│  │ Table       │  │ Table       │     │
│  └─────────────┘  └─────────────┘     │
│                                         │
│         MinIO (S3-compatible)           │
└─────────────────────────────────────────┘
```

### Components

1. **Web Frontend**: Leaflet.jsベースの地図インターフェース。GeometryとGeographyの2つの地図を並べて表示し、ポリゴンのクリックで詳細情報を表示します。

2. **FastAPI Backend**: RESTful APIを提供し、Icebergテーブルからデータを取得してGeoJSON形式で返します。

3. **Apache Iceberg Storage**: GeometryとGeographyの2つのテーブルを管理し、MinIOをストレージバックエンドとして使用します。

4. **MinIO**: S3互換のオブジェクトストレージ。Icebergのメタデータとデータファイル（Parquet）を保存します。

## Technology Stack

- **Backend**: Python (FastAPI + PyIceberg)
- **Frontend**: HTML/JavaScript (Leaflet.js)
- **Storage**: Apache Iceberg v3 with MinIO (S3-compatible)
- **Container**: Docker & Docker Compose

## Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)
- 最低2GB以上の空きメモリ

## Quick Start

### 1. Clone the repository

```bash
git clone <repository-url>
cd iceberg-geo-map-app
```

### 2. Copy the environment template

```bash
cp .env.template .env
```

### 3. (Optional) Edit configuration

`.env`ファイルを編集して設定をカスタマイズできます。デフォルト設定でも動作します。

### 4. Start the application

```bash
docker compose up --build
```

初回起動時は以下の処理が自動的に実行されます：

1. MinIO（S3互換ストレージ）の起動
2. Icebergテーブルの作成（GeometryとGeography）
3. サンプルデータの生成と投入
   - アメリカ50州に各5つの正六角形ポリゴン（250個）
   - ラスベガスに5つの正六角形ポリゴン（5個）
   - 合計255個のポリゴンを各テーブルに保存
4. Webアプリケーションの起動

起動完了まで1-2分程度かかります。ログで以下のメッセージが表示されたら準備完了です：

```text
web-app_1  | INFO:     Application startup complete.
```

## Accessing the Application

アプリケーションが起動したら、以下のURLにアクセスできます：

### Web Interface
**URL**: http://localhost:8000

メインの地図インターフェースです。画面は2つに分割されており：

- **左側**: Geometryデータ型で保存されたポリゴン（青色、半透明）
- **右側**: Geographyデータ型で保存されたポリゴン（赤色、半透明）

各ポリゴンをクリックすると、以下の情報が表示されます：

- ポリゴンID
- 州名とポリゴン番号（例: "California #1"）
- データ型（Geometry/Geography）
- 座標点の数（正六角形なので7点：6つの頂点 + 閉じるための1点）

地図は自由にパンやズームができます。初期表示はアメリカ全土が見えるズームレベルです。

### MinIO Console
**URL**: http://localhost:9001  
**Credentials**: minioadmin / minioadmin

MinIOの管理コンソールです。Icebergのデータファイル（Parquet）やメタデータを確認できます。

### API Health Check
**URL**: http://localhost:8000/api/health

システムの健全性を確認できます。正常時は以下のようなレスポンスが返ります：
```json
{
  "status": "healthy",
  "iceberg_connection": "ok",
  "tables": {
    "geometry": "ok",
    "geography": "ok"
  }
}
```

## API Endpoints

### GET /api/polygons/geometry
Geometryテーブルからポリゴンデータを取得します。

**Response**:
```json
{
  "polygons": [
    {
      "id": "polygon-001",
      "coordinates": [[-115.1, 36.1], [-115.0, 36.1], ...],
      "data_type": "geometry",
      "name": "Sample Polygon"
    }
  ]
}
```

### GET /api/polygons/geography
Geographyテーブルからポリゴンデータを取得します。

**Response**: Geometryエンドポイントと同じ形式

### GET /api/health
システムの健全性チェックを実行します。

**Response**:
```json
{
  "status": "healthy|unhealthy",
  "iceberg_connection": "ok|error",
  "tables": {
    "geometry": "ok|error",
    "geography": "ok|error"
  }
}
```

## Project Structure

```
.
├── backend/                    # Pythonバックエンド
│   ├── config/                # 設定ファイル
│   │   ├── iceberg_config.py  # Iceberg接続設定
│   │   └── logging_config.py  # ログ設定
│   ├── init/                  # 初期化スクリプト
│   │   ├── initialize.py      # メイン初期化処理
│   │   ├── setup_tables.py    # テーブル作成
│   │   └── load_sample_data.py # サンプルデータ生成
│   ├── middleware/            # ミドルウェア
│   │   └── logging_middleware.py # ログミドルウェア
│   ├── models/                # データモデル
│   │   ├── polygon.py         # Polygonモデル
│   │   └── schemas.py         # Pydanticスキーマ
│   ├── repositories/          # データアクセス層
│   │   └── iceberg_repository.py # Iceberg操作
│   ├── routers/               # APIエンドポイント
│   ├── services/              # ビジネスロジック
│   │   └── data_generator.py # データ生成ロジック
│   ├── tests/                 # テストファイル
│   │   ├── test_api_endpoints.py
│   │   ├── test_core_logic.py
│   │   └── test_data_layer.py
│   └── main.py                # FastAPIアプリケーション
├── frontend/                  # フロントエンド
│   ├── css/
│   │   └── styles.css         # スタイルシート
│   ├── js/
│   │   ├── api-client.js      # API通信
│   │   └── map.js             # 地図描画ロジック
│   └── index.html             # メインHTML
├── .kiro/                     # Kiro仕様ファイル
│   └── specs/
│       └── iceberg-geo-map-app/
│           ├── requirements.md # 要件定義
│           ├── design.md      # 設計書
│           └── tasks.md       # タスクリスト
├── Dockerfile                 # Dockerイメージ定義
├── docker-compose.yml         # Docker Compose設定
├── entrypoint.sh             # コンテナエントリーポイント
├── requirements.txt          # Python依存関係
├── .env.template             # 環境変数テンプレート
└── README.md                 # このファイル
```

## Environment Variables

以下の環境変数で設定をカスタマイズできます。`.env`ファイルで設定します。

### MinIO/S3 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `AWS_ACCESS_KEY_ID` | `minioadmin` | MinIOのアクセスキーID |
| `AWS_SECRET_ACCESS_KEY` | `minioadmin` | MinIOのシークレットアクセスキー |
| `AWS_REGION` | `us-east-1` | AWS リージョン（MinIOでは任意） |
| `S3_ENDPOINT` | `http://minio:9000` | S3互換エンドポイントURL |

### Iceberg Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `ICEBERG_CATALOG_URI` | `http://minio:9000/warehouse` | Icebergカタログの URI |
| `ICEBERG_WAREHOUSE_PATH` | `/warehouse` | Icebergウェアハウスのパス |

### Application Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `WEB_PORT` | `8000` | Webアプリケーションのポート番号 |
| `LOG_LEVEL` | `INFO` | ログレベル（DEBUG, INFO, WARNING, ERROR） |

### 設定例

開発環境でデバッグログを有効にする場合：
```bash
LOG_LEVEL=DEBUG
```

別のポートで起動する場合：
```bash
WEB_PORT=8080
```

## Development

### サービスの停止

```bash
docker-compose down
```

### データを削除して再起動

すべてのデータ（Icebergテーブル、MinIOストレージ）を削除して最初からやり直す場合：
```bash
docker-compose down -v
docker-compose up --build
```

### ログの確認

特定のサービスのログを確認：
```bash
# Webアプリケーションのログ
docker-compose logs -f web-app

# MinIOのログ
docker-compose logs -f minio

# 初期化スクリプトのログ
docker-compose logs iceberg-init
```

### コンテナ内でコマンド実行

```bash
# Pythonシェルを起動
docker-compose exec web-app python

# Bashシェルを起動
docker-compose exec web-app bash
```


## Data Details

### Sample Data Generation

初回起動時に以下のサンプルデータが自動生成されます：

- **ポリゴン数**: 各テーブル（Geometry/Geography）に255個
  - アメリカ50州 × 5個 = 250個
  - ラスベガス × 5個 = 5個
- **形状**: 正六角形（6つの頂点 + 閉じるための1点 = 7座標点）
- **サイズ**: 直径約10km（半径5km）
- **配置**: 各州の中心から中央、北、南、東、西に配置（17km間隔で重ならない）
- **範囲**: アメリカ全土（北緯25-49度、西経125-66度）
- **Parquetファイル**: 各テーブルに約6個のParquetファイルが生成される（バッチサイズ50）
- **データ形式**: WKB (Well-Known Binary)形式でバイナリ保存

### Data Persistence

データはDockerボリュームに永続化されます：
- `./data/warehouse`: Icebergウェアハウスデータ
- `./data/minio`: MinIOストレージデータ

これらのディレクトリは`.gitignore`に含まれています。

## Troubleshooting

### ポート競合エラー

```
Error: bind: address already in use
```

**解決方法**: `.env`ファイルで`WEB_PORT`を変更するか、競合しているプロセスを停止してください。

```bash
# 使用中のポートを確認
lsof -i :8000

# 別のポートを使用
echo "WEB_PORT=8080" >> .env
```

### MinIO接続エラー

```
Error: Failed to connect to MinIO
```

**解決方法**: MinIOサービスが起動するまで待つか、再起動してください。

```bash
docker-compose restart minio
docker-compose restart web-app
```

### データが表示されない

**確認事項**:
1. 初期化が完了しているか確認：
   ```bash
   docker-compose logs iceberg-init
   ```
2. ヘルスチェックエンドポイントで状態確認：
   ```bash
   curl http://localhost:8000/api/health
   ```
3. データを再生成：
   ```bash
   docker-compose down -v
   docker-compose up --build
   ```

### メモリ不足エラー

Dockerに割り当てられたメモリが不足している場合、Docker Desktopの設定でメモリを増やしてください（推奨: 4GB以上）。

## Performance Notes

- 初回データ生成には30秒〜1分程度かかります
- 地図上に255個のポリゴンが表示されます（各州に5つずつ分散）
- ポリゴンは半透明で表示されるため、背景の地図が見やすくなっています
- アメリカ全土表示時は、各州のポリゴンが小さく表示されます
- ズームインすると、正六角形の形状がはっきり確認できます
- ブラウザのコンソールでパフォーマンスメトリクスを確認できます

## GeometryとGeographyの違い

このアプリケーションでは、同じポリゴンデータを2つの異なるデータ型で保存しています：

### Geometry（ジオメトリ）
- **座標系**: 平面座標系（2D平面）
- **計算**: 単純な平面幾何学（ピタゴラスの定理など）
- **用途**: 狭い範囲での測定に適している
- **特徴**: 計算が高速だが、広範囲では地球の曲率を無視するため誤差が大きい

### Geography（ジオグラフィ）
- **座標系**: 球面座標系（地球の曲率を考慮）
- **計算**: 球面幾何学（大圏距離など）
- **用途**: 広範囲での測定に適している
- **特徴**: 地球の曲率を考慮するため正確だが、計算コストが高い

### 視覚的な違い

アメリカ全土のような広範囲では、GeometryとGeographyで以下の違いが現れます：

- **距離計算**: 同じ2点間の距離でも、Geographyの方が正確
- **面積計算**: 大きなポリゴンの面積は、Geographyの方が実際の値に近い
- **形状の歪み**: 高緯度（アラスカなど）では、Geometryで歪みが大きくなる

このアプリケーションでは、両方のデータ型を並べて表示することで、これらの違いを視覚的に確認できます。

## Security Notes

このアプリケーションは検証・開発用途を想定しています：

- MinIOのデフォルト認証情報（minioadmin/minioadmin）を使用
- APIエンドポイントに認証なし
- CORSは全オリジンを許可

**本番環境では使用しないでください。** 本番環境で使用する場合は、以下の対策が必要です：

- 強固な認証情報の設定
- API認証の実装
- CORS設定の厳格化
- HTTPS/TLSの有効化

## License Compliance Notes

### MinIO (AGPLv3) について

このプロジェクトは開発・検証用にMinIO（GNU AGPLv3ライセンス）を使用しています。

**重要**: AGPLv3は、ネットワーク経由でソフトウェアを提供する場合でも、ソースコードの開示義務が発生します。

**商用利用や本番環境での使用を検討する場合:**

1. **オプション1**: MinIOの商用ライセンスを取得
2. **オプション2**: 別のS3互換ストレージを使用（AWS S3、Google Cloud Storage、Azure Blob Storageなど）
3. **オプション3**: AGPLv3の条件に従い、ソースコードを公開

詳細は[MinIOのライセンスページ](https://min.io/product/overview)を参照してください。

### OpenStreetMap データについて

地図タイルはOpenStreetMapのデータを使用しています。ODbL（Open Database License）に基づき、以下の帰属表示が必要です：

- 地図上に「© OpenStreetMap contributors」の表示（実装済み）
- データを改変・再配布する場合は、同じライセンスで公開する必要があります

詳細は[OpenStreetMapの著作権ページ](https://www.openstreetmap.org/copyright)を参照してください。

## Contributing

バグ報告や機能リクエストは、GitHubのIssueで受け付けています。

## License

MIT License

## Third-Party Licenses and Acknowledgments

このプロジェクトは以下のオープンソースソフトウェアを使用しています：

### Backend Dependencies

- **[Apache Iceberg](https://iceberg.apache.org/)** - Apache License 2.0
  - テーブルフォーマットとメタデータ管理
  
- **[PyIceberg](https://py.iceberg.apache.org/)** - Apache License 2.0
  - Python用Icebergクライアントライブラリ

- **[FastAPI](https://fastapi.tiangolo.com/)** - MIT License
  - 高性能なPython Webフレームワーク

- **[PyArrow](https://arrow.apache.org/docs/python/)** - Apache License 2.0
  - Apache Arrowの Python実装

- **[MinIO](https://min.io/)** - GNU AGPLv3
  - S3互換オブジェクトストレージ

### Frontend Dependencies

- **[Leaflet.js](https://leafletjs.com/)** - BSD 2-Clause License
  - インタラクティブ地図ライブラリ

- **[OpenStreetMap](https://www.openstreetmap.org/)** - ODbL (Open Database License)
  - 地図タイルデータ
  - © OpenStreetMap contributors

### Development Tools

- **[Docker](https://www.docker.com/)** - Apache License 2.0
  - コンテナ化プラットフォーム

- **[Python](https://www.python.org/)** - PSF License
  - プログラミング言語

### Attributions

地図タイルは [OpenStreetMap](https://www.openstreetmap.org/copyright) のコントリビューターによって提供されています。

このプロジェクトで使用されているすべてのオープンソースソフトウェアの作者とコントリビューターに感謝します。
