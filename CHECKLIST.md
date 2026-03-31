# VisionGuard Implementation Checklist

## Phase 1: Foundation ✅

### Project Scaffolding
- [x] Backend project structure (`backend/app/`)
- [x] `pyproject.toml` with all dependencies
- [x] FastAPI app entry point (`app/main.py`)
- [x] Configuration module (`app/core/config.py`)
- [x] Docker Compose (PostgreSQL + TimescaleDB, Redis, Backend, Frontend)
- [x] Backend Dockerfile
- [x] Frontend Dockerfile

### Database
- [x] SQLAlchemy async engine + session factory (`app/core/database.py`)
- [x] All DB models matching spec schema (`app/models/models.py`):
  - [x] `users` table
  - [x] `cameras` table
  - [x] `detection_zones` table
  - [x] `events` table
  - [x] `analytics_data` table (TimescaleDB hypertable)
  - [x] `heatmaps` table
  - [x] `alert_rules` table
  - [x] `notification_channels` table
  - [x] `alert_logs` table
  - [x] `recordings` table
- [x] Alembic migration setup (`alembic/`, `alembic.ini`)

### Auth System
- [x] Password hashing (bcrypt via passlib) (`app/core/security.py`)
- [x] JWT access + refresh token creation & validation
- [x] Auth dependency (`app/core/deps.py` — `get_current_user`)
- [x] Role-based access control helper (`require_role`)
- [x] `POST /api/v1/auth/login`
- [x] `POST /api/v1/auth/refresh`
- [x] `GET /api/v1/auth/me`

### Camera CRUD
- [x] Pydantic schemas (`app/schemas/schemas.py` — Camera*)
- [x] `GET /api/v1/cameras` — list cameras
- [x] `POST /api/v1/cameras` — create camera
- [x] `GET /api/v1/cameras/{id}` — get camera
- [x] `PUT /api/v1/cameras/{id}` — update camera
- [x] `DELETE /api/v1/cameras/{id}` — delete camera
- [x] `POST /api/v1/cameras/{id}/start` — start processing
- [x] `POST /api/v1/cameras/{id}/stop` — stop processing
- [x] `POST /api/v1/cameras/{id}/test` — test connection (OpenCV)
- [x] `GET /api/v1/cameras/{id}/stats` — real-time stats

### Detection Zones
- [x] Pydantic schemas (Zone*)
- [x] `GET /api/v1/cameras/{id}/zones` — list zones
- [x] `POST /api/v1/cameras/{id}/zones` — create zone
- [x] `GET /api/v1/zones/{id}` — get zone
- [x] `PUT /api/v1/zones/{id}` — update zone
- [x] `DELETE /api/v1/zones/{id}` — delete zone

### Events
- [x] Pydantic schemas (Event*)
- [x] `GET /api/v1/events` — list events (with filters)
- [x] `GET /api/v1/events/{id}` — get event
- [x] `GET /api/v1/events/summary` — event count summary
- [x] `POST /api/v1/events/{id}/acknowledge` — acknowledge event

### Alerts & Notifications
- [x] `GET /api/v1/alerts/rules` — list rules
- [x] `POST /api/v1/alerts/rules` — create rule
- [x] `PUT /api/v1/alerts/rules/{id}` — update rule
- [x] `DELETE /api/v1/alerts/rules/{id}` — delete rule
- [x] `GET /api/v1/alerts/log` — alert log
- [x] `GET /api/v1/notifications/channels` — list channels
- [x] `POST /api/v1/notifications/channels` — create channel
- [x] `PUT /api/v1/notifications/channels/{id}` — update channel

### Analytics
- [x] `GET /api/v1/analytics/people-count`
- [x] `GET /api/v1/analytics/occupancy`
- [x] `GET /api/v1/analytics/dashboard`

### System
- [x] `GET /api/v1/health` — health check
- [x] `GET /api/v1/system/status` — system status
- [x] `GET /api/v1/system/models` — available AI models

### Frontend (Phase 1)
- [x] Next.js 14 project scaffold (`frontend/`)
- [x] Tailwind CSS config
- [x] Root layout + homepage (dashboard card grid)
- [x] Login page
- [x] API client utility (`src/lib/api.ts`)

### Tests (Phase 1)
- [x] Test configuration (`tests/conftest.py`)
- [x] Auth endpoint tests (`tests/test_auth.py`)
- [x] Camera CRUD tests (`tests/test_cameras.py`)
- [x] Zone CRUD tests (`tests/test_zones.py`)
- [x] Event endpoint tests (`tests/test_events.py`)
- [x] Alert rule tests (`tests/test_alerts.py`)
- [x] Analytics endpoint tests (`tests/test_analytics.py`)
- [x] System/health tests (`tests/test_system.py`)

---

## Phase 2: Video Pipeline (Not Started)

### Stream Capture & Processing
- [ ] Frame capture service from RTSP/USB/HTTP streams
- [ ] Frame preprocessing (resize to 640x640 for YOLO)
- [ ] Frame skipping (process every Nth frame)
- [ ] `GET /api/v1/cameras/{id}/snapshot` — current frame
- [ ] `GET /api/v1/cameras/{id}/stream` — MJPEG live stream

### AI Detection Integration
- [ ] YOLO-NAS integration (`super-gradients` or `ultralytics`)
- [ ] Object detection on frames (person, car, etc.)
- [ ] ONNX Runtime optimization for CPU inference
- [ ] Object tracking integration (Norfair/DeepSORT)
- [ ] Detection overlay rendering (bounding boxes + labels)

### Multi-Camera Support
- [ ] Concurrent processing of multiple camera feeds
- [ ] Camera process manager (start/stop individual pipelines)
- [ ] Redis-based frame queue for decoupled processing

## Phase 3: Zone Detection (Not Started)

- [ ] Zone editor frontend UI (draw polygons/lines on camera view — `react-konva`/`fabric.js`)
- [ ] Point-in-polygon check (is detected object inside zone?)
- [ ] Line crossing detection logic
- [ ] Occupancy counting per zone
- [ ] `GET /api/v1/zones/{id}/stats` — zone statistics
- [ ] Zone visualization on live feed (overlay)

## Phase 4: Event System (Not Started)

- [ ] Event generation from zone analysis
- [ ] Event snapshot saving (image capture on trigger)
- [ ] Event clip recording (ffmpeg: 5s before + 5s after)
- [ ] `GET /api/v1/events/{id}/snapshot` — download snapshot
- [ ] `GET /api/v1/events/{id}/clip` — download clip
- [ ] `GET /api/v1/events/live` — SSE/WebSocket event stream
- [ ] WebSocket: `WS /ws/events` — real-time event notifications
- [ ] WebSocket: `WS /ws/stream/{camera_id}` — live annotated video frames
- [ ] WebSocket: `WS /ws/stats` — real-time stats updates

## Phase 5: Alerts & Notifications (Not Started)

- [ ] Alert scheduling (active hours only)
- [ ] Alert cooldown (prevent spam — respect `cooldown_seconds`)
- [ ] Webhook notification sender
- [ ] Telegram notification sender
- [ ] Discord notification sender
- [ ] Email notification sender
- [ ] `POST /api/v1/notifications/channels/{id}/test` — test notification

## Phase 6: Analytics (Not Started)

- [ ] TimescaleDB hypertable setup for `analytics_data`
- [ ] `GET /api/v1/analytics/traffic-flow` — entry/exit per zone
- [ ] `GET /api/v1/analytics/peak-hours` — busiest hours
- [ ] `GET /api/v1/analytics/vehicle-count` — vehicle count over time
- [ ] `GET /api/v1/analytics/heatmap` — get/generate heatmap
- [ ] `GET /api/v1/analytics/comparison` — compare two time periods
- [ ] Heatmap generation (accumulate positions → overlay image)
- [ ] `GET /api/v1/heatmaps` — list generated heatmaps
- [ ] `POST /api/v1/heatmaps/generate` — generate new heatmap
- [ ] `GET /api/v1/heatmaps/{id}` — view heatmap
- [ ] `GET /api/v1/heatmaps/{id}/image` — download heatmap image

## Phase 7: Recordings & Reports (Not Started)

- [ ] Continuous recording per camera (ffmpeg segmented)
- [ ] `GET /api/v1/recordings` — list recordings
- [ ] `GET /api/v1/recordings/{id}/stream` — stream recording playback
- [ ] `GET /api/v1/recordings/{id}/download` — download recording
- [ ] `DELETE /api/v1/recordings/{id}` — delete recording
- [ ] `GET /api/v1/recordings/search` — search by time range
- [ ] Storage management (auto-cleanup old recordings)
- [ ] `GET /api/v1/reports/daily-summary` — daily report
- [ ] `GET /api/v1/reports/weekly-summary` — weekly report
- [ ] `GET /api/v1/reports/camera-uptime` — camera availability
- [ ] `GET /api/v1/reports/zone-activity` — activity per zone
- [ ] `GET /api/v1/reports/export` — export to CSV

## Phase 8: Advanced Features & Integration (Not Started)

- [ ] PPE detection (hard hat, safety vest)
- [ ] Abandoned object detection (static object > threshold)
- [ ] Loitering detection (duration in zone > threshold)
- [ ] `POST /api/v1/webhooks/incoming` — receive external commands
- [ ] Period comparison analytics
- [ ] 3rd-party webhook integration (push counts to POS, etc.)
- [ ] API documentation (OpenAPI/Swagger)
- [ ] Performance optimization (batch inference, skip frames)
- [ ] Docker deployment with GPU support (CUDA)

### Frontend Pages (Not Started)
- [ ] `/cameras` — Camera management page
- [ ] `/cameras/{id}` — Live feed + detection overlays + zones
- [ ] `/cameras/{id}/zones` — Zone editor (draw/edit detection zones)
- [ ] `/cameras/{id}/settings` — Detection config, model selection
- [ ] `/events` — Filterable event log with thumbnails
- [ ] `/events/{id}` — Event detail (snapshot, clip, metadata)
- [ ] `/analytics` — Analytics dashboard with charts (Recharts)
- [ ] `/analytics/heatmap` — Heatmap view per camera
- [ ] `/analytics/compare` — Period comparison
- [ ] `/recordings` — Recording browser & playback
- [ ] `/alerts` — Alert management (rules + channels)
- [ ] `/alerts/log` — Alert history
- [ ] `/reports` — Summary reports & export
- [ ] `/settings` — System settings (users, storage, models)
- [x] Schema validation tests

---

## Phase 2: Video Pipeline (Week 3-5) — NOT YET STARTED
- [ ] Frame capture from RTSP/USB/HTTP streams
- [ ] YOLO-NAS integration (object detection)
- [ ] Object tracking (Norfair)
- [ ] MJPEG live stream output to browser
- [ ] Detection overlay rendering
- [ ] Multi-camera concurrent processing

## Phase 3: Zone Detection (Week 6-7) — NOT YET STARTED
- [ ] Zone editor UI (draw polygons/lines on camera view)
- [ ] Point-in-polygon check
- [ ] Line crossing detection
- [ ] Occupancy counting
- [ ] Zone visualization on live feed

## Phase 4: Event System (Week 8-9) — NOT YET STARTED
- [ ] Event generation from zone analysis
- [ ] Event storage with snapshots
- [ ] Event clip recording (ffmpeg)
- [ ] Real-time event WebSocket stream
- [ ] Event acknowledgement flow

## Phase 5: Alerts & Notifications (Week 10) — NOT YET STARTED
- [ ] Alert scheduling (active hours)
- [ ] Alert cooldown (prevent spam)
- [ ] Webhook notifications
- [ ] Telegram/Discord/Email notifications

## Phase 6: Analytics (Week 11-13) — NOT YET STARTED
- [ ] TimescaleDB hypertable setup
- [ ] People counting analytics
- [ ] Heatmap generation
- [ ] Analytics dashboard with charts

## Phase 7: Recordings & Reports (Week 14-15) — NOT YET STARTED
- [ ] Continuous recording
- [ ] Recording browser and playback
- [ ] Storage management
- [ ] Report generation + CSV export

## Phase 8: Advanced Features (Week 16-18) — NOT YET STARTED
- [ ] PPE detection
- [ ] Abandoned object detection
- [ ] Loitering detection
- [ ] Period comparison analytics
- [ ] 3rd-party webhook integration
- [ ] Docker deployment with GPU support
