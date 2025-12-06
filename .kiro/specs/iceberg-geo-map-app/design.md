# Design Document

## Overview

本システムは、Apache Iceberg v3のgeo機能を検証するための地図WEBアプリケーションです。GeometryとGeographyの2つの地理空間データ型を使用して、ラスベガス周辺の多角形オブジェクトを保存し、分割画面で並べて表示します。

技術スタック：
- **Backend**: Python（PyIceberg、FastAPI）
- **Frontend**: HTML/JavaScript（Leaflet.js for mapping）
- **Storage**: Apache Iceberg v3（MinIO/S3互換ストレージ）
- **Container**: Docker & Docker Compose

## Architecture

システムは以下の3層アーキテクチャで構成されます：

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

## Components and Interfaces

### 1. Web Frontend

**責任**: ユーザーインターフェースの提供と地図の描画

**主要コンポーネント**:
- `index.html`: Split Viewレイアウトを含むメインページ
- `map.js`: Leaflet.jsを使用した地図初期化とポリゴン描画ロジック
- `api-client.js`: バックエンドAPIとの通信

**インターフェース**:
```javascript
// API Client
async function fetchPolygons(dataType) {
  // dataType: 'geometry' or 'geography'
  // Returns: Array of polygon objects
}

// Map Renderer
function renderPolygons(map, polygons, color) {
  // Renders polygons on the specified Leaflet map
}
```

### 2. FastAPI Backend

**責任**: RESTful APIの提供とビジネスロジックの実行

**主要コンポーネント**:
- `main.py`: FastAPIアプリケーションのエントリーポイント
- `routers/polygons.py`: ポリゴンデータ取得エンドポイント
- `routers/health.py`: ヘルスチェックエンドポイント
- `services/iceberg_service.py`: Icebergテーブルとのやり取り
- `services/data_generator.py`: サンプルデータ生成

**API エンドポイント**:
```
GET /api/polygons/geometry
  Response: {
    "polygons": [
      {
        "id": "string",
        "coordinates": [[lon, lat], ...],
        "data_type": "geometry"
      }
    ]
  }

GET /api/polygons/geography
  Response: {
    "polygons": [
      {
        "id": "string",
        "coordinates": [[lon, lat], ...],
        "data_type": "geography"
      }
    ]
  }

GET /api/health
  Response: {
    "status": "healthy",
    "iceberg_connection": "ok",
    "tables": {
      "geometry": "ok",
      "geography": "ok"
    }
  }
```

### 3. Iceberg Storage Layer

**責任**: 地理空間データの永続化と取得

**主要コンポーネント**:
- `models/polygon.py`: ポリゴンデータモデル定義
- `models/schemas.py`: IcebergテーブルスキーマとPyArrowスキーマの定義
- `repositories/iceberg_repository.py`: Icebergテーブル操作の抽象化

**スキーマ変換の注意点**:
- PyIcebergの`schema_to_pyarrow()`関数を使用してIcebergスキーマをPyArrowスキーマに変換する
- この関数は、フィールドID、nullability、ドキュメントなど、すべてのメタデータを含む完全に互換性のあるスキーマを生成する
- 手動でPyArrowスキーマを作成すると、メタデータの不一致によりスキーマ検証エラーが発生する
- 地理空間データはWKB (Well-Known Binary)形式でBinaryTypeとして保存される

**テーブルスキーマ**:
```python
# Geometry Table Schema (PyIceberg)
geometry_schema = Schema(
    NestedField(1, "id", StringType(), required=True),
    NestedField(2, "name", StringType(), required=False),
    NestedField(3, "polygon_wkb", BinaryType(), required=True),  # WKB format for geo data
    NestedField(4, "created_at", TimestampType(), required=True)
)

# Geography Table Schema (PyIceberg)
geography_schema = Schema(
    NestedField(1, "id", StringType(), required=True),
    NestedField(2, "name", StringType(), required=False),
    NestedField(3, "polygon_wkb", BinaryType(), required=True),  # WKB format for geo data
    NestedField(4, "created_at", TimestampType(), required=True)
)
```

**データ挿入アプローチ**: 
```python
from pyiceberg.io.pyarrow import schema_to_pyarrow

# Get PyArrow schema from Iceberg table schema
arrow_schema = schema_to_pyarrow(iceberg_table.schema())

# Create PyArrow table with Iceberg-derived schema
arrow_table = pa.Table.from_pylist(records, schema=arrow_schema)
```

PyIcebergの`schema_to_pyarrow()`関数を使用して、IcebergスキーマからPyArrowスキーマを生成します。この方法により、フィールドID、nullability、メタデータなど、すべてのスキーマ属性が正確に一致します。

### 4. Data Initialization

**責任**: 起動時のサンプルデータ生成と投入

**主要コンポーネント**:
- `init/setup_tables.py`: Icebergテーブルの初期化
- `init/load_sample_data.py`: ラスベガス周辺のサンプルポリゴン生成

**サンプルデータ生成ロジック**:
- ラスベガス中心座標: (36.1699, -115.1398)
- 生成範囲: 中心から半径約20km以内
- ポリゴン数: 各テーブルに1000個以上（Parquetファイルが10-15個生成される程度）
- 各ポリゴン: 4-10個の座標点
- バッチサイズ: 100レコードずつ書き込み（Parquetファイル分割を促進）
- 地理空間データ形式: WKB (Well-Known Binary) - 標準的なバイナリ形式でポリゴンを保存

## Data Models

### Polygon Model

```python
from dataclasses import dataclass
from typing import List, Tuple
from datetime import datetime

@dataclass
class Polygon:
    id: str
    name: str
    coordinates: List[Tuple[float, float]]  # [(lon, lat), ...]
    data_type: str  # "geometry" or "geography"
    created_at: datetime
    
    def to_geojson(self) -> dict:
        """Convert to GeoJSON format for frontend rendering"""
        return {
            "type": "Feature",
            "properties": {
                "id": self.id,
                "name": self.name,
                "data_type": self.data_type
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [self.coordinates]
            }
        }
```

### Las Vegas Area Bounds

```python
LAS_VEGAS_CENTER = (36.1699, -115.1398)  # (lat, lon)
LAS_VEGAS_BOUNDS = {
    "north": 36.35,
    "south": 36.00,
    "east": -114.95,
    "west": -115.35
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Data persistence round trip

*For any* polygon with valid coordinates, storing it in both Geometry and Geography tables and then retrieving it should return the same coordinate data in both tables.
**Validates: Requirements 1.2, 1.3**

### Property 2: Coordinate validation

*For any* coordinate input, the system should accept valid longitude-latitude pairs (longitude: -180 to 180, latitude: -90 to 90) and reject invalid coordinates.
**Validates: Requirements 1.4**

### Property 3: Polygon rendering completeness

*For any* set of polygons retrieved from the backend, all polygons should be rendered on the corresponding map view with visible boundaries and fill colors.
**Validates: Requirements 2.3, 2.4**

### Property 4: Configuration from environment

*For any* valid set of environment variables for Iceberg connection parameters, the system should successfully configure and connect to the Iceberg backend using those parameters.
**Validates: Requirements 3.5**

### Property 5: Polygon information display completeness

*For any* polygon selected by the user, the displayed information should include the polygon ID, data type (Geometry or Geography), and the number of coordinate points.
**Validates: Requirements 4.2, 4.3, 4.4**

### Property 6: Generated polygon coordinate count

*For any* polygon generated by the sample data generator, it should have between 4 and 10 coordinate points (inclusive).
**Validates: Requirements 5.3**

### Property 7: Generated coordinates within bounds

*For any* coordinate generated by the sample data generator, it should fall within the Las Vegas Area boundaries (lat: 36.00-36.35, lon: -115.35 to -114.95).
**Validates: Requirements 5.4**

### Property 8: Data consistency across tables

*For any* sample data generation run, the Geometry and Geography tables should contain the same number of polygons with identical coordinate data.
**Validates: Requirements 5.5**

### Property 9: Error response format

*For any* error condition in the health check or API endpoints, the system should return an appropriate HTTP error status code (4xx or 5xx) and include error details in the response body.
**Validates: Requirements 6.4, 6.5**

## Error Handling

### API Error Responses

すべてのAPIエンドポイントは、エラー発生時に以下の形式でレスポンスを返します：

```json
{
  "error": "error_code",
  "message": "Human-readable error message",
  "details": {
    "additional": "context"
  }
}
```

### Error Categories

1. **Validation Errors (400 Bad Request)**
   - 無効な座標形式
   - 範囲外の座標値
   - 不正なリクエストパラメータ

2. **Storage Errors (500 Internal Server Error)**
   - Icebergテーブルへの接続失敗
   - データ読み書きエラー
   - MinIO/S3接続エラー

3. **Not Found Errors (404 Not Found)**
   - 存在しないポリゴンIDの参照
   - 存在しないエンドポイント

### Retry Logic

- Icebergストレージへの接続は、初回失敗時に最大3回リトライ（指数バックオフ）
- 一時的なネットワークエラーは自動的にリトライ
- 永続的なエラーはログに記録し、適切なエラーレスポンスを返す

## Testing Strategy

本システムでは、ユニットテストとプロパティベーステストの両方を使用して包括的なテストカバレッジを実現します。

### Unit Testing

**フレームワーク**: pytest

**対象**:
- API エンドポイントの基本動作
- データモデルのシリアライゼーション/デシリアライゼーション
- サンプルデータ生成の基本ロジック
- ヘルスチェックエンドポイント
- エラーハンドリングの特定のケース

**例**:
```python
def test_health_endpoint_returns_200():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert "status" in response.json()

def test_polygon_to_geojson_conversion():
    polygon = Polygon(id="test", name="Test", coordinates=[(0,0), (1,0), (1,1), (0,1)])
    geojson = polygon.to_geojson()
    assert geojson["type"] == "Feature"
    assert geojson["geometry"]["type"] == "Polygon"
```

### Property-Based Testing

**フレームワーク**: Hypothesis (Python)

**設定**: 各プロパティテストは最低100回の反復実行を行う

**対象**: 設計ドキュメントで定義された9つの正確性プロパティ

**テストタグ形式**: 各プロパティベーステストには、対応する正確性プロパティを参照するコメントを含める
```python
# Feature: iceberg-geo-map-app, Property 1: Data persistence round trip
@given(st.lists(st.tuples(st.floats(-180, 180), st.floats(-90, 90)), min_size=4, max_size=10))
def test_data_persistence_round_trip(coordinates):
    ...
```

**ジェネレータ戦略**:
- 座標: 有効な経度(-180〜180)と緯度(-90〜90)の範囲内でランダム生成
- ポリゴン: 4〜10個の座標点を持つポリゴンを生成
- ラスベガス範囲内の座標: 制約付きジェネレータを使用

### Integration Testing

- Docker Compose環境での完全なスタックテスト
- フロントエンドからバックエンド、Icebergストレージまでのエンドツーエンドフロー
- 複数のポリゴンの作成、保存、取得、表示の一連の流れ

## Deployment Configuration

### Docker Compose Structure

```yaml
services:
  minio:
    # S3-compatible storage for Iceberg
    
  iceberg-init:
    # One-time initialization: create tables and load sample data
    
  web-app:
    # FastAPI backend + static frontend serving
```

### Environment Variables

```bash
# MinIO/S3 Configuration
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
AWS_REGION=us-east-1
S3_ENDPOINT=http://minio:9000

# Iceberg Configuration
ICEBERG_CATALOG_URI=http://minio:9000/warehouse
ICEBERG_WAREHOUSE_PATH=/warehouse

# Application Configuration
WEB_PORT=8000
LOG_LEVEL=INFO
```

### Volume Mounts

- `./data/warehouse`: Icebergウェアハウスデータの永続化
- `./data/minio`: MinIOデータの永続化

## Performance Considerations

### Data Generation

- 1000個のポリゴンを100個ずつのバッチで書き込み
- 各バッチは個別のParquetファイルとして保存される見込み
- 合計で10-15個のParquetファイルが生成される

### Frontend Optimization

- 地図上に表示するポリゴン数が多い場合、クラスタリングやページネーションを検討
- 初期表示では全ポリゴンをロードするが、将来的にはビューポート内のみ取得する最適化が可能

### Iceberg Query Optimization

- パーティショニング: 現時点では不要（データ量が小規模）
- 将来的な拡張: 地理的範囲やタイムスタンプでパーティション分割

## Security Considerations

- MinIOのアクセスキーは環境変数で管理
- 本番環境では、より強固な認証情報を使用
- APIエンドポイントには現時点で認証なし（検証用途のため）
- 将来的な拡張: JWT認証、CORS設定の厳格化

## Future Enhancements

1. **追加の地理空間操作**
   - ポリゴンの交差判定
   - 距離計算（GeometryとGeographyでの違いを可視化）
   - バッファリング操作

2. **パフォーマンス比較**
   - GeometryとGeographyでのクエリパフォーマンス測定
   - インデックス戦略の比較

3. **データ編集機能**
   - UIからの新規ポリゴン作成
   - 既存ポリゴンの編集・削除

4. **可視化の強化**
   - ヒートマップ表示
   - 3D地形表示
   - アニメーション効果
