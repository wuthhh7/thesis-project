# ระบบอัตโนมัติสำหรับการปรับขนาดเซิร์ฟเวอร์และกู้คืนบริการเว็บไซต์

## 📌 Automated Server Scaling and Service Recovery System with Health Monitoring

### 🎯 วัตถุประสงค์
โปรเจคนี้เป็นปริญญานิพนธ์ที่มีวัตถุประสงค์เพื่อ:
- สร้างระบบเพิ่มขนาดเซิร์ฟเวอร์อัตโนมัติ (Auto-scaling)
- ตรวจสอบสุขภาพของบริการ (Health Monitoring)
- กู้คืนบริการอัตโนมัติ (Self-Healing)
- รวมศูนย์ข้อมูลบันทึก (Centralized Logging)
- แจ้งเตือนผ่าน Discord

---

## 🏗️ สถาปัตยกรรมระบบ

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                    User/Client Layer (External Traffic)                     │
└──────────────────────────────────────────────────────────────────────────────┘
                                      │
        ┌──────────────────────────────▼───────────────────────────────┐
        │         Nginx Load Balancer                                 │
        │  - Port 80/443                                              │
        │  - Load Balancing Strategy                                  │
        │  - SSL/TLS Termination                                      │
        │  - Gzip Compression                                         │
        └──────────────────────────────┬───────────────────────────────┘
                                       │
    ┌──────────────────────────────────┼──────────────────────────────┐
    │                                  │                              │
┌───▼──┐                          ┌───▼──┐                        ┌──▼───┐
│Web 1 │                          │Web 2 │                        │Web 3+│
│:3000 │                          │:3000 │                        │:3000 │ (Dynamic scaling)
└───┬──┘                          └───┬──┘                        └──┬───┘
    │ Prometheus metrics              │ Prometheus metrics           │
    │ /metrics                        │ /metrics                     │
    └────────────────────────────────┬──────────────────────────────┘
                                     │
        ┌────────────────────────────▼─────────────────────────────┐
        │         Monitoring Stack                                 │
        ├──────────────────────────────────────────────────────────┤
        │ Prometheus:9090   (Metrics)                              │
        │ Grafana:3000      (Dashboard)                            │
        │ Loki:3100         (Logs)                                 │
        │ Promtail          (Log shipper)                          │
        └────────────────────────────┬─────────────────────────────┘
                                     │
        ┌────────────────────────────▼─────────────────────────────┐
        │         Notification Channel                             │
        ├──────────────────────────────────────────────────────────┤
        │ Discord Webhook                                          │
        │ - Alert notifications                                    │
        │ - Error notifications                                    │
        └──────────────────────────────────────────────────────────┘
```

---

## 🛠️ เทคโนโลยีที่ใช้

| ชื่อ | รุ่น | บทบาท |
|------|-----|-------|
| Docker | Latest | Container runtime |
| Docker Compose | 3.8 | Orchestration |
| Python | 3.9 | Web application |
| Flask | 2.3.0 | Web framework |
| Nginx | Alpine | Load balancer |
| Prometheus | Latest | Metrics database |
| Grafana | Latest | Visualization dashboard |
| Loki | Latest | Log aggregation |
| Promtail | Latest | Log shipper |

---

## 📋 ข้อมูลการติดตั้ง

### **ขั้นที่ 1: Clone Repository**
```bash
git clone https://github.com/wuthhh7/thesis-project.git
cd thesis-project
```

### **ขั้นที่ 2: ตรวจสอบไฟล์**
```bash
ls -la
```

ควรเห็น:
```
app.py
Docker
docker-compose.yml
Dockerfile
requirements.txt
config/
  ├── nginx.conf
  ├── prometheus.yml
  └── promtail-config.yaml
```

### **ขั้นที่ 3: รัน Docker Compose**
```bash
docker-compose up -d
```

### **ขั้นที่ 4: ตรวจสอบสถานะ**
```bash
docker-compose ps
```

คำตอบเหมาะ `Up` ทั้งหมด

---

## 🌐 URLs ที่เข้าได้

| Service | URL | ชื่อผู้ใช้/รหัสผ่าน | หมายเหตุ |
|---------|-----|-----------|--------|
| Web App 1 | http://localhost:3001 | - | - |
| Web App 2 | http://localhost:3002 | - | - |
| Load Balancer | http://localhost:80 | - | - |
| Prometheus | http://localhost:9090 | - | - |
| Grafana | http://localhost:3000 | admin | admin |
| Loki | http://localhost:3100 | - | - |

---

## 🧪 ทดสอบระบบ

### **ทดสอบ Load Balancer**
```bash
curl http://localhost:80
```

คำตอบ response จาก web app

### **ทดสอบ Metrics**
```bash
curl http://localhost:80/metrics
```

### **ทดสอบ Health Check**
```bash
curl http://localhost:80/health
```

---

## 📊 ใช้งานระบบ

### **1. ดู Dashboard ใน Grafana**
- เข้า http://localhost:3000
- Login: admin / admin
- สร้าง Dashboard สำหรับดู metrics

### **2. Load Testing**
```bash
# ใช้ Apache Bench
ab -n 1000 -c 10 http://localhost:80/

# หรือใช้ Locust ถ้าติดตั้งไว้
locust -f locustfile.py
```

### **3. ดู Logs ใน Grafana**
- ไปที่ Explore
- เลือก Loki
- ค้นหา logs

---

## 🛑 การหยุดระบบ

```bash
# หยุด containers ทั้งหมด
docker-compose down

# หยุดและลบ volumes
docker-compose down -v
```

---

## 📝 โครงสร้างไฟล์จริง

```
thesis-project/
├── README.md                          # ไฟล์นี้
├── docker-compose.yml                 # Docker Compose config
├── Dockerfile                         # Blueprint สำหรับ web app
├── app.py                             # Python Flask application
├── requirements.txt                   # Python dependencies
├── config/
│   ├── nginx.conf                     # Nginx load balancer config
│   ├── prometheus.yml                 # Prometheus config
│   └── promtail-config.yaml           # Promtail config
├── docs/
│   ├── ARCHITECTURE.md                # รายละเอียด architecture
│   ├── SETUP.md                       # คำแนะนำการติดตั้ง
│   └── TESTING.md                     # วิธี testing
├── .env.example                       # Environment variables template
└── .gitignore
```

---

## 🔧 คำสั่ง Docker Compose ที่สำคัญ

```bash
# เปิด containers ทั้งหมด
docker-compose up -d

# ดูสถานะ
docker-compose ps

# ดู logs ของ service เฉพาะ
docker-compose logs -f web1

# เข้าไปใน container
docker-compose exec web1 bash

# รีสตาร์ท service
docker-compose restart web1

# หยุด
docker-compose down
```

---

## 📞 ผู้สร้าง

- **ชื่อ**: wuthhh7
- **มหาวิทยาลัย**: มจพ
- **สาขา**: IPTM
- **ปีที่**: ปีสาม

---

## 📚 อ่านเพิ่มเติม

- [Architecture Documentation](./docs/ARCHITECTURE.md)
- [Setup Guide](./docs/SETUP.md)
- [Testing Guide](./docs/TESTING.md)

---

## 📄 License

MIT License - ใช้เพื่อการศึกษา
