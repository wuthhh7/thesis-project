# คำแนะนำการติดตั้ง (Setup Guide)

## 📋 ความต้องการเบื้องต้น

### **Required Software**
- Docker Desktop (version 20.10+)
  - Windows: https://www.docker.com/products/docker-desktop
  - Mac: https://www.docker.com/products/docker-desktop
  - Linux: Install via package manager
- Git (optional, for cloning)
- Terminal/Command Prompt

### **System Requirements**
- RAM: Minimum 4GB (8GB recommended)
- Disk: Minimum 5GB free space
- CPU: Multi-core processor

---

## 🚀 ขั้นตอนการติดตั้ง

### **ขั้นที่ 1: Clone Repository**

**Option A: ใช้ Git (ถ้าติดตั้งไว้)**
```bash
git clone https://github.com/wuthhh7/thesis-project.git
cd thesis-project
```

**Option B: ดาวน์โหลด ZIP**
1. ไปที่ https://github.com/wuthhh7/thesis-project
2. คลิก "Code" → "Download ZIP"
3. แตกไฟล์และเปิด folder

---

### **ขั้นที่ 2: ตรวจสอบไฟล์**

```bash
ls -la
```

ควรเห็น:
```
.gitignore
.env.example
README.md
app.py
Dockerfile
requirements.txt
docker-compose.yml
config/
  ├── nginx.conf
  ├── prometheus.yml
  └── promtail-config.yaml
docs/
  ├── ARCHITECTURE.md
  ├── SETUP.md
  └── TESTING.md
```

---

### **ขั้นที่ 3: เตรียมไฟล์ Environment (Optional)**

```bash
cp .env.example .env
```

แก้ไขค่าใน `.env` ตามต้องการ (หรือข้ามไปได้ใช้ default)

---

### **ขั้นที่ 4: เปิด Docker Desktop**

- **Windows/Mac**: คลิก Docker Desktop icon
- **Linux**: Docker daemon จะรัน automatically

**ตรวจสอบ:**
```bash
docker --version
docker ps
```

ถ้าเห็น version ก็ OK

---

### **ขั้นที่ 5: Build & Run Containers**

**Option A: Build images ก่อนแล้ว run**
```bash
docker-compose build
docker-compose up -d
```

**Option B: Run ทันที (auto build)**
```bash
docker-compose up -d
```

**เวลาในการสร้างครั้งแรก: 3-10 นาที** (ขึ้นอยู่กับ internet)

---

### **ขั้นที่ 6: ตรวจสอบสถานะ**

```bash
docker-compose ps
```

ควรเห็นแบบนี้:
```
NAME           STATUS         PORTS
web1           Up 2 minutes   0.0.0.0:3001->3000/tcp
web2           Up 2 minutes   0.0.0.0:3002->3000/tcp
nginx-lb       Up 2 minutes   0.0.0.0:80->80/tcp
prometheus     Up 2 minutes   0.0.0.0:9090->9090/tcp
grafana        Up 2 minutes   0.0.0.0:3000->3000/tcp
loki           Up 2 minutes   0.0.0.0:3100->3100/tcp
promtail       Up 2 minutes
```

---

## 🌐 การเข้าใช้งาน

### **Web Applications**
- Web 1: http://localhost:3001
- Web 2: http://localhost:3002
- Load Balancer: http://localhost:80

### **Monitoring Tools**
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- Loki: http://localhost:3100

---

## 🧪 ทดสอบระบบ

### **1. ทดสอบ Web App**

```bash
# ผ่าน Load Balancer
curl http://localhost:80

# หรือ Direct
curl http://localhost:3001
curl http://localhost:3002
```

คำตอบ response:
```json
{"message": "Hello from web1", "instance_id": "1", "timestamp": "2024-01-10T..."}
```

---

### **2. ทดสอบ Health Check**

```bash
curl http://localhost:80/health
```

คำตอบ:
```json
{"status": "healthy", "service": "web1", "instance_id": "1", "timestamp": "2024-01-10T..."}
```

---

### **3. ทดสอบ Metrics**

```bash
curl http://localhost:80/metrics
```

คำตอบ Prometheus metrics

---

### **4. เข้า Prometheus Dashboard**

1. เปิด http://localhost:9090
2. ไปที่ "Graph" tab
3. พิมพ์ query:
   ```
   http_requests_total
   ```
4. คลิก "Execute"

จะเห็น metrics จาก web apps

---

### **5. เข้า Grafana Dashboard**

1. เปิด http://localhost:3000
2. Login: admin / admin
3. ไปที่ "Configuration" → "Data Sources"
4. ตรวจสอบว่า Prometheus connected
5. ไปที่ "Dashboards" → "Browse"

---

## 🛠️ คำสั่ง Docker Compose ที่สำคัญ

### **ดู logs**
```bash
# ทั้งหมด
docker-compose logs -f

# Service เฉพาะ
docker-compose logs -f web1
docker-compose logs -f nginx
```

### **รีสตาร์ท service**
```bash
docker-compose restart web1
```

### **เข้าไปใน container**
```bash
docker-compose exec web1 bash
```

### **ลบ containers + volumes**
```bash
docker-compose down -v
```

---

## ❌ Troubleshooting

### **Problem: Port already in use**

**Error:**
```
ERROR: for nginx  Cannot start service nginx: driver failed...
```

**Solution:**
```bash
# ดูว่า port ไหนใช้อยู่
netstat -tulpn | grep :80

# Kill process ที่ใช้ port
lsof -ti:80 | xargs kill -9

# หรือ เปลี่ยน port ใน docker-compose.yml
```

---

### **Problem: Docker Desktop ไม่เปิด**

**Solution:**
```bash
# Restart Docker
# Windows/Mac: ปิดแล้วเปิดใหม่ Docker Desktop icon

# Linux:
sudo systemctl restart docker
```

---

### **Problem: Containers ไม่เปิด**

**Check logs:**
```bash
docker-compose logs
```

**Try rebuild:**
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

---

### **Problem: Connection refused**

**Solution:**
1. ตรวจสอบว่า containers เปิดอยู่: `docker-compose ps`
2. รอให้ services เตรียมพร้อม
3. ลอง restart

---

## 📝 Production Deployment

สำหรับ deployment จริง:

1. เปลี่ยน default passwords
2. ตั้งค่า SSL/TLS certificates
3. ตั้งค่า backup & disaster recovery
4. ตั้งค่า monitoring alerts
5. ใช้ container registry (Docker Hub, ECR)
6. ใช้ orchestration platform (Kubernetes)

---

## 🆘 ติดต่อปัญหา

ถ้าติดปัญหา:
1. ตรวจสอบ logs: `docker-compose logs`
2. ตรวจสอบ Docker Desktop status
3. ลอง restart
