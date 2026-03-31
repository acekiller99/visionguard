# VisionGuard — Visual Analysis Platform (CCTV / Webcam AI)

## Project Identity

| Field | Value |
|-------|-------|
| **Project Name** | VisionGuard |
| **Code** | `visionguard` |
| **Domain** | Computer Vision, CCTV Analytics, Visual Automation |
| **Type** | Backend-heavy with real-time dashboard frontend |
| **Primary Language** | Python (FastAPI + OpenCV + YOLO) + TypeScript (Next.js) |
| **License** | MIT |

---

## 1. Project Overview

VisionGuard is a self-hosted visual analysis platform that processes CCTV/webcam feeds using computer vision and AI to:
- **People counting** — Count people entering/exiting zones, track occupancy
- **Motion detection** — Detect movement in restricted areas, after-hours alerts
- **Object detection** — Identify objects (vehicles, packages, people, animals)
- **Intrusion detection** — Alert when someone enters a defined restricted zone
- **Face detection** (not recognition) — Detect presence of faces, blur for privacy
- **Vehicle detection & counting** — Parking lot occupancy, traffic counting
- **Heatmap generation** — Foot traffic heatmaps over time
- **Line crossing detection** — Count entities crossing a virtual line
- **Loitering detection** — Alert when someone stays in an area too long
- **Abandoned object detection** — Static object that appears and doesn't move
- **PPE detection** — Hard hat, safety vest detection (industrial safety)
- **Real-time dashboards** — Live feeds with overlaid analytics
- **Event recording** — Save clips when events are detected
- **Webhook/API alerts** — Push notifications to any external system
- **Multi-camera support** — Manage multiple RTSP/USB/HTTP camera streams

> **Privacy Note**: VisionGuard does NOT perform facial recognition (identifying WHO someone is). It only detects the presence of faces/people. No biometric data is stored.

---

## 2. Technology Stack (All Free / Open-Source)

| Component | Technology | License | Purpose |
|-----------|-----------|---------|---------|
| Backend | FastAPI | MIT | REST API + WebSocket |
| Frontend | Next.js 14+ | MIT | Dashboard with live video |
| Video Processing | OpenCV (`opencv-python-headless`) | Apache 2.0 | Core video/image processing |
| Object Detection | YOLOv8 (`ultralytics`) | AGPL-3.0 (free for non-commercial; use v5/v7 MIT alt) | Real-time object detection |
| Object Detection Alt | YOLOv5 (`yolov5`) | GPL-3.0 | Alternative YOLO version |
| Object Detection Alt2 | YOLO-NAS (via `super-gradients`) | Apache 2.0 | **Best free commercial option** |
| Pose Estimation | MediaPipe | Apache 2.0 | Body pose, hand, face mesh |
| Tracking | `norfair` or `deep-sort-realtime` | BSD/MIT | Multi-object tracking across frames |
| Stream Input | OpenCV RTSP/USB + `ffmpeg` | LGPL | Camera stream ingestion |
| Stream Output | MJPEG via FastAPI / HLS via ffmpeg | — | Live video to browser |
| Database | PostgreSQL 16 | PostgreSQL License | Event logs, config, analytics |
| Time-Series | TimescaleDB (PostgreSQL ext) | Apache 2.0 | Time-series analytics data |
| Cache/Queue | Redis / Valkey | BSD | Real-time pub/sub, frame queue |
| Task Queue | Celery | BSD | Background video processing |
| File Storage | Local filesystem or MinIO | Apache 2.0 | Event clips, snapshots |
| Frontend Video | `<video>` + MJPEG / hls.js | BSD | Live video playback |
| Charts | Recharts | MIT | Analytics charts |
| UI | shadcn/ui + Tailwind CSS | MIT | Component library |
| Drawing/Zones | `react-konva` or `fabric.js` | MIT | Draw detection zones on camera view |
| AI Acceleration | ONNX Runtime (CPU) | MIT | Model inference optimization |
| GPU (optional) | CUDA via PyTorch (if Nvidia GPU available) | BSD | GPU-accelerated inference |

### YOLO License Note
- **YOLOv8 (ultralytics)**: AGPL-3.0 — free for open-source projects. For commercial use, alternatives:
  - **YOLO-NAS** via `super-gradients`: Apache 2.0, fully free for commercial use
  - **YOLOv5**: GPL-3.0, fine for self-hosted internal tools
  - **RT-DETR** (via ultralytics or PaddlePaddle): Apache 2.0
- All models have free pre-trained weights (COCO dataset: 80 object classes)

---

## 3. Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│               VisionGuard Frontend (Next.js)                     │
│  ┌───────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │
│  │ Live View │ │ Zone     │ │ Event    │ │ Analytics        │  │
│  │ Dashboard │ │ Config   │ │ Log      │ │ Dashboard        │  │
│  │ (Multi-   │ │ (Draw    │ │ (Clips,  │ │ (Counts, Heat-   │  │
│  │  Camera)  │ │  Regions)│ │  Alerts) │ │  maps, Trends)   │  │
│  └───────────┘ └──────────┘ └──────────┘ └──────────────────┘  │
└──────────────────────────┬──────────────────────────────────────┘
                           │ REST + WebSocket + MJPEG Stream
┌──────────────────────────▼──────────────────────────────────────┐
│                      FastAPI Backend                              │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Video Pipeline Manager                       │   │
│  │  ┌────────┐  ┌────────┐  ┌────────┐  ┌────────────────┐ │   │
│  │  │Stream  │→ │Frame   │→ │AI      │→ │Event           │ │   │
│  │  │Capture │  │Pre-    │  │Detector│  │Processor       │ │   │
│  │  │(RTSP/  │  │process │  │(YOLO + │  │(Zone check,    │ │   │
│  │  │USB/HTTP│  │(resize,│  │tracker)│  │ counting,      │ │   │
│  │  │)       │  │ crop)  │  │        │  │ alerts)        │ │   │
│  │  └────────┘  └────────┘  └────────┘  └────────────────┘ │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────┐      │
│  │ Camera   │ │ Zone     │ │ Event    │ │ Analytics     │      │
│  │ Service  │ │ Service  │ │ Service  │ │ Service       │      │
│  ├──────────┤ ├──────────┤ ├──────────┤ ├───────────────┤      │
│  │ Alert    │ │ Clip     │ │ Heatmap  │ │ Report        │      │
│  │ Service  │ │ Service  │ │ Service  │ │ Service       │      │
│  └──────────┘ └──────────┘ └──────────┘ └───────────────┘      │
├──────────────────────────────────────────────────────────────────┤
│  Redis (Frame Queue + Pub/Sub) │ PostgreSQL + TimescaleDB        │
├──────────────────────────────────────────────────────────────────┤
│  MinIO / Local FS (Event Clips, Snapshots, Heatmap Images)       │
└──────────────────────────────────────────────────────────────────┘
        │                    │                    │
   ┌────▼─────┐    ┌────────▼──────┐    ┌───────▼────────┐
   │ RTSP     │    │ USB Webcam   │    │ HTTP/MJPEG     │
   │ Cameras  │    │              │    │ Cameras        │
   └──────────┘    └──────────────┘    └────────────────┘
```

### Video Processing Pipeline (Per Camera)

```
Frame Capture (30fps from RTSP/USB)
    │
    ▼
Frame Preprocessing
    - Resize to detection resolution (640x640 for YOLO)
    - Skip frames (process every Nth frame for performance, e.g., every 3rd)
    │
    ▼
AI Detection (YOLO-NAS / YOLOv8)
    - Detect: person, car, truck, bicycle, dog, etc. (80 COCO classes)
    - Output: bounding boxes + class + confidence
    │
    ▼
Object Tracking (Norfair / DeepSORT)
    - Assign persistent IDs to detected objects across frames
    - Track movement paths
    │
    ▼
Zone Analysis
    - Check if tracked objects are inside defined zones
    - Line crossing: detect when object crosses virtual line
    - Loitering: check if object stays in zone > threshold time
    │
    ▼
Event Generation
    - Counting events (person entered/exited)
    - Intrusion alerts (object in restricted zone)
    - Loitering alerts
    - Abandoned object alerts (static detection > threshold)
    │
    ▼
Event Actions
    - Store event in database
    - Save event clip (5s before + 5s after)
    - Save snapshot image
    - Send webhook notification
    - Push via WebSocket to dashboard
    - Accumulate for heatmap generation
```

---

## 4. Database Schema

```sql
-- Cameras
CREATE TABLE cameras (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    location_description VARCHAR(500), -- 'Main Entrance', 'Parking Lot B'
    stream_url VARCHAR(500) NOT NULL, -- 'rtsp://user:pass@192.168.1.100:554/stream1'
    stream_type VARCHAR(20) NOT NULL, -- 'rtsp', 'usb', 'http', 'file'
    device_index INT, -- for USB cameras (0, 1, 2...)
    resolution_width INT DEFAULT 1920,
    resolution_height INT DEFAULT 1080,
    fps INT DEFAULT 30,
    process_fps INT DEFAULT 10, -- frames to actually process per second
    detection_model VARCHAR(50) DEFAULT 'yolo-nas-s', -- model to use
    confidence_threshold DECIMAL(3, 2) DEFAULT 0.5, -- min confidence for detection
    enabled_detections JSONB DEFAULT '["person", "car"]', -- which classes to detect
    is_active BOOLEAN DEFAULT true,
    is_recording BOOLEAN DEFAULT false, -- continuous recording
    snapshot_interval_seconds INT DEFAULT 60, -- periodic snapshot
    status VARCHAR(20) DEFAULT 'offline', -- 'online', 'offline', 'error'
    last_seen_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Detection Zones (drawn on camera view)
CREATE TABLE detection_zones (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    camera_id UUID REFERENCES cameras(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL, -- 'Entrance', 'Restricted Area', 'Parking Row A'
    zone_type VARCHAR(30) NOT NULL,
    -- 'counting_line' — virtual line for counting entries/exits
    -- 'intrusion' — alert when any detection enters
    -- 'loitering' — alert if someone stays > duration
    -- 'occupancy' — count people currently inside zone
    -- 'monitoring' — general monitoring, log events
    -- 'ppe_check' — check for PPE in this zone
    coordinates JSONB NOT NULL,
    -- For polygon zone: [{"x": 0.1, "y": 0.2}, {"x": 0.5, "y": 0.2}, ...] (normalized 0-1)
    -- For counting line: [{"x": 0.1, "y": 0.5}, {"x": 0.9, "y": 0.5}]
    direction VARCHAR(20), -- for counting lines: 'left_to_right', 'top_to_bottom', 'both'
    alert_enabled BOOLEAN DEFAULT true,
    loitering_threshold_seconds INT DEFAULT 30, -- for loitering zones
    max_occupancy INT, -- for occupancy zones
    target_classes JSONB DEFAULT '["person"]', -- what to detect in this zone
    color VARCHAR(7) DEFAULT '#FF0000', -- display color
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Detection Events
CREATE TABLE events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    camera_id UUID REFERENCES cameras(id) ON DELETE CASCADE,
    zone_id UUID REFERENCES detection_zones(id) ON DELETE SET NULL,
    event_type VARCHAR(30) NOT NULL,
    -- 'person_entered', 'person_exited', 'intrusion', 'loitering',
    -- 'vehicle_entered', 'vehicle_exited', 'abandoned_object',
    -- 'line_crossed_in', 'line_crossed_out', 'occupancy_exceeded',
    -- 'motion_detected', 'ppe_violation'
    object_class VARCHAR(50), -- 'person', 'car', 'truck', etc.
    object_track_id INT, -- tracker assigned ID
    confidence DECIMAL(3, 2),
    bounding_box JSONB, -- {"x": 0.2, "y": 0.3, "w": 0.1, "h": 0.3} normalized
    snapshot_path VARCHAR(500), -- path to event snapshot image
    clip_path VARCHAR(500), -- path to event video clip
    metadata JSONB DEFAULT '{}', -- extra info (e.g., {"ppe_missing": ["helmet"]})
    severity VARCHAR(10) DEFAULT 'info', -- 'info', 'warning', 'critical'
    is_acknowledged BOOLEAN DEFAULT false,
    acknowledged_by UUID,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Analytics (time-series via TimescaleDB)
-- This is a hypertable (TimescaleDB) for efficient time-series queries
CREATE TABLE analytics_data (
    time TIMESTAMPTZ NOT NULL,
    camera_id UUID NOT NULL,
    zone_id UUID,
    metric_type VARCHAR(30) NOT NULL,
    -- 'people_count', 'vehicle_count', 'occupancy', 'entries', 'exits',
    -- 'motion_level', 'ppe_violations'
    value DECIMAL(10, 2) NOT NULL,
    metadata JSONB DEFAULT '{}'
);
-- SELECT create_hypertable('analytics_data', 'time'); -- TimescaleDB

-- Heatmaps (pre-generated heatmap images)
CREATE TABLE heatmaps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    camera_id UUID REFERENCES cameras(id) ON DELETE CASCADE,
    heatmap_type VARCHAR(20) NOT NULL, -- 'foot_traffic', 'vehicle_traffic', 'dwell_time'
    period_start TIMESTAMPTZ NOT NULL,
    period_end TIMESTAMPTZ NOT NULL,
    image_path VARCHAR(500) NOT NULL, -- path to heatmap image
    resolution VARCHAR(20), -- '1920x1080'
    total_detections INT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Alert Rules
CREATE TABLE alert_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    camera_id UUID REFERENCES cameras(id) ON DELETE CASCADE,
    zone_id UUID REFERENCES detection_zones(id) ON DELETE CASCADE,
    event_type VARCHAR(30) NOT NULL, -- which event triggers this alert
    severity VARCHAR(10) DEFAULT 'warning',
    cooldown_seconds INT DEFAULT 60, -- don't re-alert within this period
    notification_channels JSONB DEFAULT '[]',
    -- [{"type": "webhook", "url": "..."}, {"type": "telegram", "chat_id": "..."}]
    schedule JSONB, -- when this rule is active (e.g., after hours only)
    -- {"days": [0,1,2,3,4], "start_time": "18:00", "end_time": "06:00"}
    is_active BOOLEAN DEFAULT true,
    last_triggered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Notification Channels
CREATE TABLE notification_channels (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    channel_type VARCHAR(30) NOT NULL, -- 'webhook', 'telegram', 'discord', 'email'
    config JSONB NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Alert Log
CREATE TABLE alert_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alert_rule_id UUID REFERENCES alert_rules(id) ON DELETE SET NULL,
    event_id UUID REFERENCES events(id) ON DELETE SET NULL,
    channel_id UUID REFERENCES notification_channels(id),
    message TEXT NOT NULL,
    status VARCHAR(20), -- 'sent', 'failed'
    error_message TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Recordings (continuous recording segments)
CREATE TABLE recordings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    camera_id UUID REFERENCES cameras(id) ON DELETE CASCADE,
    file_path VARCHAR(500) NOT NULL,
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ,
    duration_seconds INT,
    file_size_bytes BIGINT,
    format VARCHAR(10) DEFAULT 'mp4',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    role VARCHAR(50) NOT NULL, -- 'admin', 'operator', 'viewer'
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 5. API Endpoints

### Authentication
```
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
GET    /api/v1/auth/me
```

### Cameras
```
GET    /api/v1/cameras                         - List all cameras with status
POST   /api/v1/cameras                        - Add camera
GET    /api/v1/cameras/{id}                    - Camera detail + current stats
PUT    /api/v1/cameras/{id}                    - Update camera config
DELETE /api/v1/cameras/{id}                    - Remove camera
POST   /api/v1/cameras/{id}/start              - Start processing feed
POST   /api/v1/cameras/{id}/stop               - Stop processing feed
GET    /api/v1/cameras/{id}/snapshot            - Get current frame/snapshot
GET    /api/v1/cameras/{id}/stream              - MJPEG live stream (with overlays)
POST   /api/v1/cameras/{id}/test               - Test camera connection
GET    /api/v1/cameras/{id}/stats              - Real-time stats (counts, occupancy)
```

### Detection Zones
```
GET    /api/v1/cameras/{id}/zones              - List zones for camera
POST   /api/v1/cameras/{id}/zones             - Create zone (polygon/line)
GET    /api/v1/zones/{id}                      - Zone detail
PUT    /api/v1/zones/{id}                      - Update zone (coordinates, rules)
DELETE /api/v1/zones/{id}                      - Delete zone
GET    /api/v1/zones/{id}/stats                - Zone statistics (counts, avg occupancy)
```

### Events
```
GET    /api/v1/events                          - List events (filter by camera, zone, type, date)
GET    /api/v1/events/{id}                     - Event detail with snapshot/clip
GET    /api/v1/events/{id}/snapshot             - Download event snapshot
GET    /api/v1/events/{id}/clip                - Download event clip
POST   /api/v1/events/{id}/acknowledge          - Acknowledge event
GET    /api/v1/events/live                     - SSE/WebSocket stream of new events
GET    /api/v1/events/summary                  - Event count summary by type
```

### Analytics
```
GET    /api/v1/analytics/people-count           - People count over time
       ?camera_id=xxx&zone_id=xxx&from=2026-03-01&to=2026-03-31&interval=1h
GET    /api/v1/analytics/occupancy              - Zone occupancy over time
GET    /api/v1/analytics/traffic-flow           - Entry/exit counts per zone
GET    /api/v1/analytics/peak-hours             - Busiest hours analysis
GET    /api/v1/analytics/vehicle-count          - Vehicle count over time
GET    /api/v1/analytics/heatmap                - Get/generate heatmap
       ?camera_id=xxx&type=foot_traffic&from=2026-03-01&to=2026-03-31
GET    /api/v1/analytics/comparison             - Compare two time periods
GET    /api/v1/analytics/dashboard              - Aggregated dashboard data
```

### Alert Rules
```
GET    /api/v1/alerts/rules                    - List alert rules
POST   /api/v1/alerts/rules                   - Create alert rule
PUT    /api/v1/alerts/rules/{id}              - Update rule
DELETE /api/v1/alerts/rules/{id}              - Delete rule
GET    /api/v1/alerts/log                      - Alert notification log
```

### Notification Channels
```
GET    /api/v1/notifications/channels           - List channels
POST   /api/v1/notifications/channels          - Add channel
PUT    /api/v1/notifications/channels/{id}     - Update channel
POST   /api/v1/notifications/channels/{id}/test - Test notification
```

### Recordings
```
GET    /api/v1/recordings                      - List recordings (filter by camera, date)
GET    /api/v1/recordings/{id}/stream           - Stream recording playback
GET    /api/v1/recordings/{id}/download         - Download recording file
DELETE /api/v1/recordings/{id}                  - Delete recording
GET    /api/v1/recordings/search                - Search recordings by time range
```

### Heatmaps
```
GET    /api/v1/heatmaps                        - List generated heatmaps
POST   /api/v1/heatmaps/generate               - Generate new heatmap
GET    /api/v1/heatmaps/{id}                   - View heatmap
GET    /api/v1/heatmaps/{id}/image             - Download heatmap image
```

### Reports
```
GET    /api/v1/reports/daily-summary            - Daily event/count summary
GET    /api/v1/reports/weekly-summary           - Weekly aggregated report
GET    /api/v1/reports/camera-uptime            - Camera availability report
GET    /api/v1/reports/zone-activity            - Activity per zone
GET    /api/v1/reports/export                   - Export analytics data (CSV)
```

### System / Integration
```
GET    /api/v1/health                           - Health check
GET    /api/v1/system/status                    - System status (GPU, CPU, memory, active feeds)
GET    /api/v1/system/models                    - Available AI models
POST   /api/v1/webhooks/incoming                - Receive commands from external systems
       Body: { "action": "get_count", "camera_id": "...", "zone_id": "..." }
```

### WebSocket Endpoints
```
WS     /ws/stream/{camera_id}                  - Live annotated video frames (base64)
WS     /ws/events                              - Real-time event notifications
WS     /ws/stats                               - Real-time stats updates (counts, occupancy)
```

---

## 6. Frontend Pages

| Route | Page | Description |
|-------|------|-------------|
| `/login` | Login | Authentication |
| `/` | Dashboard | Multi-camera grid, live stats, recent events |
| `/cameras` | Camera Management | List, add, configure cameras |
| `/cameras/{id}` | Camera View | Live feed + detection overlays + zones |
| `/cameras/{id}/zones` | Zone Editor | Draw/edit detection zones on camera view |
| `/cameras/{id}/settings` | Camera Settings | Detection config, model selection |
| `/events` | Event Log | Filterable event list with thumbnails |
| `/events/{id}` | Event Detail | Snapshot, clip playback, metadata |
| `/analytics` | Analytics Dashboard | Charts: people count, occupancy, traffic |
| `/analytics/heatmap` | Heatmap View | Generated heatmaps per camera |
| `/analytics/compare` | Period Comparison | Compare traffic between time periods |
| `/recordings` | Recording Browser | Browse, search, playback recordings |
| `/alerts` | Alert Management | Alert rules, notification channels |
| `/alerts/log` | Alert Log | History of sent alerts |
| `/reports` | Reports | Summary reports, export |
| `/settings` | System Settings | Users, storage, model config |

### Live Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  VisionGuard  │  Active: 8/10 cameras  │  Events Today: 142    │
├────────────────────────────┬────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐│  📊 LIVE STATS                    │
│  │ Cam 1    │ │ Cam 2    ││                                    │
│  │ Entrance │ │ Lobby    ││  👥 Total People Now: 47           │
│  │ 👥 12    │ │ 👥 8     ││  🚗 Vehicles in Lot: 23/50       │
│  └──────────┘ └──────────┘│  ⚠️  Active Alerts: 2             │
│  ┌──────────┐ ┌──────────┐│                                    │
│  │ Cam 3    │ │ Cam 4    ││  📈 Today's Traffic:              │
│  │ Parking  │ │ Back Door││  [Hourly bar chart]                │
│  │ 🚗 23   │ │ 👥 0     ││                                    │
│  └──────────┘ └──────────┘│  🔔 RECENT EVENTS                 │
├────────────────────────────┤  10:23 - Intrusion @ Back Door    │
│  ┌──────────┐ ┌──────────┐│  10:15 - Occupancy 47 @ Lobby     │
│  │ Cam 5    │ │ Cam 6    ││  10:02 - Person entered Zone A     │
│  │ Warehouse│ │ Office   ││  09:58 - Vehicle entered Parking   │
│  │ 🔒 PPE  │ │ 👥 5     ││  09:45 - Loitering @ Entrance     │
│  └──────────┘ └──────────┘│                                    │
└────────────────────────────┴────────────────────────────────────┘
```

---

## 7. AI Models and Detection Classes

### Pre-trained COCO Dataset Classes (80 classes, free)

Most useful for VisionGuard:
- **person** — people counting, intrusion, loitering
- **car, truck, bus, motorcycle, bicycle** — vehicle counting, parking
- **backpack, suitcase, handbag** — abandoned object detection
- **dog, cat** — animal detection
- **cell phone, laptop** — item detection

### Model Options (all free)

| Model | Size | Speed (CPU) | Speed (GPU) | Accuracy (mAP) | License |
|-------|------|------------|------------|----------------|---------|
| YOLO-NAS-S | 12.2M params | ~100ms | ~5ms | 47.5% | Apache 2.0 |
| YOLO-NAS-M | 31.9M params | ~200ms | ~8ms | 51.6% | Apache 2.0 |
| YOLO-NAS-L | 44.5M params | ~350ms | ~12ms | 52.2% | Apache 2.0 |
| YOLOv8n | 3.2M params | ~80ms | ~3ms | 37.3% | AGPL-3.0 |
| YOLOv8s | 11.2M params | ~150ms | ~5ms | 44.9% | AGPL-3.0 |
| YOLOv8m | 25.9M params | ~300ms | ~8ms | 50.2% | AGPL-3.0 |
| RT-DETR-L | 32M params | ~400ms | ~15ms | 53.0% | Apache 2.0 |

**Recommended**: Start with **YOLO-NAS-S** (Apache 2.0, good balance of speed and accuracy on CPU).

### Custom Training (Optional, Advanced)

Users can fine-tune models on their own data for specific use cases (e.g., PPE detection, specific vehicle types). Tools: ultralytics train, super-gradients.

---

## 8. Performance Considerations

### Per-Camera Resource Usage (Approximate)

| Setting | CPU (1 core) | RAM | Notes |
|---------|-------------|-----|-------|
| 640x480, 5fps, YOLO-NAS-S | ~30% | ~300MB | Budget setup |
| 1280x720, 10fps, YOLO-NAS-S | ~60% | ~500MB | Standard |
| 1920x1080, 15fps, YOLO-NAS-M | ~90% | ~800MB | High quality |
| With GPU (RTX 3060+) | ~5% CPU | ~1GB VRAM | GPU recommended for 4+ cameras |

### Scaling Strategy
```
1-4 cameras: Single server, CPU mode
5-10 cameras: Single server with GPU (RTX 3060+)
10+ cameras: Multiple worker servers with centralized backend
  - Each worker handles 4-8 cameras
  - Workers report to central API via Redis
  - Frontend connects to central API
```

---

## 9. Implementation Phases

### Phase 1: Foundation (Week 1-2)
- [ ] Project scaffolding, DB schema, migrations
- [ ] Auth system
- [ ] Camera CRUD (config, stream URL)
- [ ] Basic camera connection test (OpenCV RTSP)

### Phase 2: Video Pipeline (Week 3-5)
- [ ] Frame capture from RTSP/USB/HTTP streams
- [ ] YOLO-NAS integration (object detection)
- [ ] Object tracking (Norfair)
- [ ] MJPEG live stream output to browser
- [ ] Detection overlay rendering (bounding boxes, labels)
- [ ] Multi-camera support (concurrent processing)

### Phase 3: Zone Detection (Week 6-7)
- [ ] Zone editor UI (draw polygons/lines on camera view)
- [ ] Zone-based detection logic:
  - Point-in-polygon check
  - Line crossing detection
  - Occupancy counting
- [ ] Zone visualization on live feed

### Phase 4: Event System (Week 8-9)
- [ ] Event generation from zone analysis
- [ ] Event storage with snapshots
- [ ] Event clip recording (ffmpeg)
- [ ] Event log with filtering and search
- [ ] Real-time event WebSocket stream
- [ ] Event acknowledgement

### Phase 5: Alerts & Notifications (Week 10)
- [ ] Alert rule configuration
- [ ] Alert scheduling (active hours)
- [ ] Alert cooldown (prevent spam)
- [ ] Webhook notifications
- [ ] Telegram/Discord/Email notifications
- [ ] Alert log

### Phase 6: Analytics (Week 11-13)
- [ ] Time-series data storage (TimescaleDB)
- [ ] People counting analytics (hourly, daily, weekly)
- [ ] Occupancy tracking over time
- [ ] Traffic flow analysis (entries/exits per zone)
- [ ] Peak hours analysis
- [ ] Heatmap generation (accumulate positions → overlay)
- [ ] Analytics dashboard with charts

### Phase 7: Recordings & Reports (Week 14-15)
- [ ] Continuous recording (optional per camera)
- [ ] Recording browser and playback
- [ ] Storage management (auto-cleanup old recordings)
- [ ] Daily/weekly summary reports
- [ ] CSV data export
- [ ] Camera uptime report

### Phase 8: Advanced Features & Integration (Week 16-18)
- [ ] PPE detection (hard hat, safety vest — custom model or zone rules)
- [ ] Abandoned object detection (static detection)
- [ ] Loitering detection (duration in zone)
- [ ] Period comparison analytics
- [ ] 3rd-party webhook integration (push counts to POS, etc.)
- [ ] API documentation
- [ ] Performance optimization (batch inference, skip frames)
- [ ] Docker deployment (with optional GPU support)

---

## 10. Integration with Other NexusSuite Projects

```
VisionGuard → ServePOS:
  - People counting at restaurant entrance → queue/wait time estimation
  - Webhook: POST /api/v1/integration/people-count
    Body: { "location": "entrance", "count": 12, "timestamp": "..." }

VisionGuard → WareFlow:
  - Loading dock vehicle detection → auto-trigger receiving workflow
  - PPE compliance monitoring in warehouse

VisionGuard → MediCore:
  - Patient waiting area occupancy
  - Emergency room crowd monitoring

VisionGuard → FinLedger:
  - Foot traffic data for revenue-per-visitor analysis
```
