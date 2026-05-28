# สถาปัตยกรรมระบบ (System Architecture)

## 📖 ภาพรวมสถาปัตยกรรม

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                    User/Client Layer                                         │
│                   (External Traffic)                                         │
└──────────────────────────────────────────────────────────────────────────────┘
                                      │
        ┌──────────────────────────────▼─────────────────────────────┐
        │  Nginx Load Balancer             │ (Nginx)
        │  - Port 80/443                   │
        │  - Load Balancing Strategy       │
        │  - SSL/TLS Termination           │
        │  - Gzip Compression              │
        └──────────────────────────────┬──────────────────────────────┘
                                       │
    ┌──────────────────────────────────┼──────────────────────────────┐
    │                                  │                              │
┌───▼──┐                          ┌───▼──┐                        ┌──▼───┐
│Web1  │                          │Web2  │                        │Web3+ │
│Port  │                          │Port  │                        │Port  │ (Dynamic)
│3000  │                          │3000  │                        │3000  │
└───┬──┘                          └───┬──┘                        └──┬───┘
    │ Prometheus                     │ Prometheus                    │
    │ metrics: /metrics              │ metrics: /metrics             │
    │                                │                              │
    └────────────────────────────┬───────────────────────────────────┘
                                 │
        ┌────────────────────────▼─────────────────────────┐
        │   Monitoring Stack  │
        ├──────────────────────────────────────────────────┤
        │ Prometheus:9090   (Metrics)                      │
        │ Grafana:3000      (Dashboard)                    │
        │ Loki:3100         (Logs)                         │
        │ Promtail          (Log shipper)                  │
        └────────────────────────┬─────────────────────────┘
                                 │
        ┌────────────────────────▼─────────────────────────┐
        │     Auto-scaler                                  │
        │     Controller                                   │
        │     + Discord Alert                              │
        └──────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow

### **Flow 1: Request Processing**
```
Client Request (HTTP)
    ↓
Nginx Load Balancer
    ↓
Route to Web1/Web2/Web3 (Round-robin)
    ↓
Flask Application
    ↓
Response back to Client
```

### **Flow 2: Metrics Collection**
```
Web Applications
    ↓ (Emit metrics every request)
Prometheus /metrics endpoint
    ↓ (Scrape every 15s)
Prometheus Time-Series Database
    ↓ (Store)
Grafana Dashboard
    ↓ (Visualize)
Admin/SysAdmin
```

### **Flow 3: Logging**
```
Applications & Containers
    ↓ (Generate logs)
Promtail Log Shipper
    ↓ (Collect & forward)
Loki Log Aggregation
    ↓ (Store)
Grafana Explore
    ↓ (Search & visualize)
Admin/SysAdmin
```

### **Flow 4: Health Monitoring**
```
Docker Container
    ↓
Healthcheck (every 10s)
    ↓
If Unhealthy → Restart
    ↓
If Repeated Failures → Log & Alert
    ↓
Discord Notification
```

---

## 🏗️ Component Details

### **1. Load Balancer (Nginx)**
**ที่อยู่:** `config/nginx.conf`

**บทบาท:**
- รับ requests จาก clients
- กระจาย load ให้ backend servers
- ทำ SSL/TLS termination
- Gzip compression
- Connection pooling

**Strategy:** `least_conn` (ส่งให้ server ที่มี connection น้อยที่สุด)

---

### **2. Web Applications**
**ไฟล์:** `app.py`, `Dockerfile`, `requirements.txt`

**บทบาท:**
- ให้บริการ HTTP requests
- Emit Prometheus metrics
- Health check endpoint
- Structured logging

**Endpoints:**
- `GET /` - Main page
- `GET /health` - Health check
- `GET /metrics` - Prometheus metrics
- `GET /api/data` - Sample API
- `GET /api/heavy` - Heavy processing
- `GET /info` - Service info

---

### **3. Prometheus**
**ที่อยู่:** `config/prometheus.yml`

**บทบาท:**
- Collects metrics from applications
- Time-series database
- Alert evaluation
- Data retention: 15 days

**Scraped Targets:**
- web1:3000/metrics
- web2:3000/metrics
- nginx:80/metrics

---

### **4. Grafana**
**ที่อยู่:** docker-compose.yml

**บทบาท:**
- Dashboard visualization
- Alert management
- Multi-datasource support (Prometheus, Loki)
- User authentication

**Access:** http://localhost:3000 (admin/admin)

---

### **5. Loki & Promtail**
**ที่อยู่:** `config/promtail-config.yaml`

**บทบาท:**
- Log aggregation
- Centralized log storage
- Log querying
- Integration with Grafana

---

## 📊 Metrics ที่ถูก Collect

### **Application Metrics**
```
http_requests_total          # Total requests
http_request_duration_seconds # Request latency
http_active_requests         # Active connections
app_info                     # App metadata
```

### **Container Metrics** (Docker)
```
container_cpu_usage_seconds
container_memory_usage_bytes
container_network_receive_bytes
container_network_transmit_bytes
```

---

## 🔒 Security Considerations

1. **Network Isolation**
   - Services connected via internal Docker network
   - No direct internet access except Load Balancer

2. **Authentication**
   - Grafana: admin/admin (change in production)
   - Prometheus: No auth (internal only)

3. **SSL/TLS**
   - Load balancer can terminate SSL (config ready)
   - Internal communications are unencrypted (safe in Docker network)

---

## 🚀 Scaling Strategy

### **Horizontal Scaling**
- Add more web containers: `docker-compose up -d --scale web=5`
- Load balancer automatically distributes traffic

### **Vertical Scaling**
- Increase container resources in docker-compose.yml
- Adjust memory/CPU limits

---

## 📈 Monitoring Points

1. **Application Level**
   - Request rate
   - Response time
   - Error rate

2. **Infrastructure Level**
   - CPU usage
   - Memory usage
   - Network I/O
   - Disk usage

3. **System Level**
   - Container health
   - Service availability
   - Uptime
