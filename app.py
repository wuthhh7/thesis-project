from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CollectorRegistry
import time
import os
import logging
from datetime import datetime
import random

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Setup Flask app
app = Flask(__name__)

# Setup Prometheus metrics
registry = CollectorRegistry()

request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status'],
    registry=registry
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['endpoint'],
    registry=registry
)

active_requests = Gauge(
    'http_active_requests',
    'Active HTTP requests',
    registry=registry
)

app_info = Gauge(
    'app_info',
    'Application info',
    ['service_name', 'instance_id'],
    registry=registry
)

# Set app info
service_name = os.getenv('SERVICE_NAME', 'web-unknown')
instance_id = os.getenv('INSTANCE_ID', '0')
app_info.labels(service_name=service_name, instance_id=instance_id).set(1)

logger.info(f"Service started: {service_name} (Instance: {instance_id})")


# ===== Middleware =====
@app.before_request
def before_request():
    """Track active requests before processing"""
    active_requests.inc()
    request.start_time = time.time()


@app.after_request
def after_request(response):
    """Track request metrics after processing"""
    active_requests.dec()
    
    # Calculate duration
    if hasattr(request, 'start_time'):
        duration = time.time() - request.start_time
        request_duration.labels(endpoint=request.endpoint or 'unknown').observe(duration)
    
    # Track request count
    request_count.labels(
        method=request.method,
        endpoint=request.endpoint or 'unknown',
        status=response.status_code
    ).inc()
    
    return response


# ===== Endpoints =====

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint for Docker and Load Balancer"""
    return jsonify({
        'status': 'healthy',
        'service': service_name,
        'instance_id': instance_id,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/', methods=['GET'])
def index():
    """Main page"""
    return jsonify({
        'message': f'Hello from {service_name}',
        'instance_id': instance_id,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/data', methods=['GET'])
def get_data():
    """API endpoint to return sample data"""
    # Simulate processing time
    time.sleep(random.uniform(0.1, 0.3))
    
    return jsonify({
        'data': [1, 2, 3, 4, 5],
        'count': 5,
        'service': service_name,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/heavy', methods=['GET'])
def heavy_process():
    """Endpoint that simulates heavy CPU work"""
    # Simulate heavy processing
    start = time.time()
    while time.time() - start < 2:
        _ = sum([i**2 for i in range(1000)])
    
    return jsonify({
        'message': 'Heavy processing completed',
        'service': service_name,
        'duration': time.time() - start
    }), 200


@app.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus metrics endpoint"""
    return generate_latest(registry), 200


@app.route('/info', methods=['GET'])
def info():
    """Get service information"""
    return jsonify({
        'service': service_name,
        'instance_id': instance_id,
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    }), 200


# ===== Error Handlers =====

@app.errorhandler(404)
def not_found(error):
    logger.warning(f"404 Not Found: {request.path}")
    return jsonify({'error': 'Not found', 'path': request.path}), 404


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"500 Internal Server Error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info(f"Starting Flask app on 0.0.0.0:3000 ({service_name})")
    app.run(host='0.0.0.0', port=3000, debug=False)
