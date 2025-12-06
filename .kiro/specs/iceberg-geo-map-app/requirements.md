# Requirements Document

## Introduction

このシステムは、Apache Iceberg v3のgeo機能を検証するための地図WEBアプリケーションです。ラスベガス周辺に複数の多角形（ポリゴン）オブジェクトを配置し、Docker環境で動作する地図インターフェースを提供します。

## Glossary

- **System**: 本地図WEBアプリケーション全体
- **Iceberg**: Apache Icebergテーブルフォーマット（バージョン3）
- **Polygon**: 複数の座標点で構成される多角形の地理的オブジェクト
- **Las Vegas Area**: ラスベガス市とその周辺地域（北緯36度、西経115度を中心とする範囲）
- **Docker Container**: アプリケーションを実行する隔離されたコンテナ環境
- **Web Map Interface**: ブラウザ上で地図を表示・操作するユーザーインターフェース
- **Geometry**: 平面空間データ型（2次元平面座標系を使用）
- **Geography**: 地球の曲率を考慮したグローバル地理空間データ型（球面座標系を使用）
- **Split View**: 2つの地図を並べて表示する画面レイアウト

## Requirements

### Requirement 1

**User Story:** 開発者として、Iceberg v3のgeo機能を検証するために、geometryとgeographyの両方のデータ型で地理データを保存・取得できるシステムが必要です。

#### Acceptance Criteria

1. WHEN the System starts THEN the System SHALL initialize two separate Iceberg tables for Geometry and Geography data types
2. WHEN polygon data is stored THEN the System SHALL persist the same polygon data in both Geometry and Geography formats
3. WHEN the System queries polygon data THEN the System SHALL retrieve polygons from both tables with their complete coordinate arrays
4. WHEN the System reads geo data THEN the System SHALL validate that coordinates are in valid longitude-latitude format
5. WHERE Iceberg v3 geo features are used THEN the System SHALL utilize native Geometry and Geography data types for storage

### Requirement 2

**User Story:** ユーザーとして、geometryとgeographyの両方のデータ型で保存された多角形オブジェクトを、分割された画面で並べて比較したいです。

#### Acceptance Criteria

1. WHEN the Web Map Interface loads THEN the System SHALL display a Split View with two maps side by side
2. WHEN the Split View is shown THEN the System SHALL label one map as Geometry and the other as Geography
3. WHEN polygon data is rendered THEN the System SHALL display at least 5 distinct polygons on each map
4. WHEN polygons are displayed THEN the System SHALL render each polygon with visible boundaries and fill colors
5. WHEN both maps are shown THEN the System SHALL center both maps on the Las Vegas Area
6. WHEN the maps are interactive THEN the System SHALL allow users to pan and zoom each map independently

### Requirement 3

**User Story:** 開発者として、アプリケーションをDocker環境で簡単にデプロイ・実行できる必要があります。

#### Acceptance Criteria

1. WHEN the Docker Container is built THEN the System SHALL include all necessary dependencies for the web application
2. WHEN the Docker Container starts THEN the System SHALL automatically initialize the Iceberg storage backend
3. WHEN the Docker Container is running THEN the System SHALL expose the web application on a specified port
4. WHEN Docker Compose is used THEN the System SHALL orchestrate all required services including storage and web server
5. WHERE environment variables are provided THEN the System SHALL configure Iceberg connection parameters accordingly

### Requirement 4

**User Story:** ユーザーとして、地図上の各多角形オブジェクトの詳細情報を確認し、geometryとgeographyの違いを理解したいです。

#### Acceptance Criteria

1. WHEN a user clicks on a polygon THEN the System SHALL display information about that polygon
2. WHEN polygon information is shown THEN the System SHALL include the data type (Geometry or Geography)
3. WHEN polygon information is shown THEN the System SHALL include the number of coordinate points
4. WHEN polygon information is shown THEN the System SHALL display a unique identifier for the polygon
5. WHEN multiple polygons overlap THEN the System SHALL allow selection of the topmost polygon
6. WHEN no polygon is selected THEN the System SHALL clear any previously displayed polygon information

### Requirement 5

**User Story:** 開発者として、Parquetファイルが10数個生成される程度の十分なデータ量が自動的に生成・投入されることで、Icebergの動作を検証できる必要があります。

#### Acceptance Criteria

1. WHEN the System initializes THEN the System SHALL generate sample polygon data for the Las Vegas Area
2. WHEN sample data is generated THEN the System SHALL create at least 1000 polygon records per table
3. WHEN sample data is generated THEN the System SHALL create polygons with 4 to 10 coordinate points each
4. WHEN sample data is created THEN the System SHALL ensure all coordinates fall within the Las Vegas Area boundaries
5. WHEN sample data is stored THEN the System SHALL write identical polygon data to both Geometry and Geography tables
6. WHEN data is written to Iceberg tables THEN the System SHALL generate approximately 10 to 15 Parquet files per table
7. WHEN the System restarts THEN the System SHALL preserve previously stored polygon data in both tables

### Requirement 6

**User Story:** 開発者として、システムが正常に動作していることを確認するためのヘルスチェック機能が必要です。

#### Acceptance Criteria

1. WHEN a health check endpoint is called THEN the System SHALL return the status of the web server
2. WHEN a health check is performed THEN the System SHALL verify connectivity to the Iceberg storage backend
3. WHEN the System is healthy THEN the System SHALL return a success status code
4. WHEN the System encounters errors THEN the System SHALL return appropriate error status codes
5. WHEN health check fails THEN the System SHALL include error details in the response
