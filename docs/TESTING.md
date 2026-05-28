# วิธีการ Testing (Testing Guide)

## 🧪 Types of Testing

### **1. Functional Testing**
### **2. Load Testing**
### **3. Health Check Testing**
### **4. Metrics Collection Testing**

---

## 1️⃣ Functional Testing

### **Test Case 1: Main Page**
```bash
curl -v http://localhost:80/
```

**Expected Response:**
- Status Code: 200
- Body: JSON with message

---

### **Test Case 2: Health Endpoint**
```bash
curl -v http://localhost:80/health
```

**Expected Response:**
- Status Code: 200
- Body: {"status": "healthy", ...}

---

### **Test Case 3: API Endpoint**
```bash
curl -v http://localhost:80/api/data
```

**Expected Response:**
- Status Code: 200
- Body: {"data": [1,2,3,4,5], ...}

---

### **Test Case 4: Metrics Endpoint**
```bash
curl -v http://localhost:80/metrics
```

**Expected Response:**
- Status Code: 200
- Content-Type: text/plain
- Body: Prometheus format metrics

---

## 2️⃣ Load Testing

### **Method A: Apache Bench (ab)**

**Installation:**
```bash
# Windows: Install Apache HTTP Server
# Mac: brew install httpd
# Linux: sudo apt-get install apache2-utils
```

**Run Test:**
```bash
# 100 requests, 10 concurrent
ab -n 100 -c 10 http://localhost:80/

# 1000 requests, 50 concurrent
ab -n 1000 -c 50 http://localhost:80/

# With verbose output
ab -v 2 -n 100 -c 10 http://localhost:80/
```

**Sample Output:**
```
This is ApacheBench, Version 2.3
Apache HTTP Server Benchmarking Utility

Server Software:        nginx/1.21.0
Server Hostname:        localhost
Server Port:            80

Document Path:          /
Document Length:        50 bytes

Concurrency Level:      10
Time taken for tests:    2.345 seconds
Complete requests:      100
Failed requests:        0
Requests per second:    42.64
Mean time per request:  234.56 ms
```

---

### **Method B: Locust (Python-based)**

**Installation:**
```bash
pip install locust
```

**Create locustfile.py:**
```python
from locust import HttpUser, task, between

class WebsiteUser(HttpUser):
    wait_time = between(1, 3)
    
    @task(1)
    def index(self):
        self.client.get("/")
    
    @task(2)
    def api_data(self):
        self.client.get("/api/data")
    
    @task(1)
    def heavy(self):
        self.client.get("/api/heavy")
```

**Run Test:**
```bash
locust -f locustfile.py -u 100 -r 10 --run-time 60
```

---

### **Method C: Apache JMeter**

**Installation:** https://jmeter.apache.org/

**Basic Test Plan:**
1. Thread Group: 100 users, ramp-up 10s
2. HTTP Request: GET http://localhost:80/
3. View Results Tree

---

## 3️⃣ Health Check Testing

### **Docker Health Status**
```bash
# Check container health
docker ps --format "table {{.Names}}\t{{.Status}}"
```

**Expected:**
```
web1           Up 5 minutes (healthy)
web2           Up 5 minutes (healthy)
nginx-lb       Up 5 minutes
```

---

### **Manual Health Check**
```bash
# From host
for i in {1..10}; do
  curl -s http://localhost:3001/health | jq .
  sleep 1
done
```

---

## 4️⃣ Metrics Collection Testing

### **Verify Prometheus is Scraping**

1. Open http://localhost:9090
2. Click "Status" → "Targets"
3. Check if all targets are "UP"

**Expected:**
```
web1:3000        UP      1.2s ago
web2:3000        UP      1.2s ago
nginx:80         UP      1.2s ago
```

---

### **Query Metrics in Prometheus**

**Query 1: Request Count**
```promql
http_requests_total
```

**Query 2: Request Rate**
```promql
rate(http_requests_total[5m])
```

**Query 3: Active Requests**
```promql
http_active_requests
```

**Query 4: Request Duration**
```promql
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
```

---

## ✅ Performance Testing Checklist

- [ ] **Baseline Testing** (Normal traffic)
  - RPS (Requests Per Second)
  - Response time
  - Error rate

- [ ] **Load Testing** (High traffic)
  - Concurrent users
  - System stability
  - Resource utilization

- [ ] **Spike Testing** (Traffic spike)
  - Load Balancer behavior
  - Container restart
  - Recovery time

- [ ] **Stress Testing** (Beyond capacity)
  - Breaking point
  - Error handling
  - Graceful degradation

- [ ] **Endurance Testing** (Long duration)
  - Memory leaks
  - Connection pooling
  - Log rotation

---

## 📈 Expected Results

### **Web App Performance**
- Response time: < 100ms (99th percentile)
- Error rate: < 0.1%
- Throughput: 100+ RPS per container

### **Load Balancer Performance**
- Latency added: < 10ms
- Requests distributed evenly
- Failover time: < 30 seconds

### **System Resources**
- CPU: < 80% under normal load
- Memory: < 1GB per web container
- Network: Stable under high traffic

---

## 🔧 Troubleshooting Issues

### **High Response Time**
1. Check CPU usage
2. Increase container resources
3. Check database queries

### **High Error Rate**
1. Check application logs
2. Verify backend connectivity
3. Check Nginx config

### **Uneven Load Distribution**
1. Verify Nginx upstream config
2. Check backend health
3. Restart Nginx

---

## 📋 Test Report Template

```
# Test Report: [Test Name]
Date: YYYY-MM-DD
Tester: [Your Name]

## Test Environment
- Docker Compose Version: x.x.x
- OS: [Windows/Mac/Linux]
- Containers: [Number]

## Test Results
- Total Requests: XXX
- Success Rate: XX%
- Avg Response Time: XXms
- Max Response Time: XXms
- Min Response Time: XXms

## Issues Found
1. [Issue description]
2. [Issue description]

## Recommendations
1. [Recommendation]
2. [Recommendation]
```
