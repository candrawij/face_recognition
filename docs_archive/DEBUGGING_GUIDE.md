# Face Recognition - Enhanced Debugging & Optimization Guide

## 🚀 Quick Start with Debugging

### Running the Server
```bash
python run_server.py
```

### Running the Main Application
```bash
python run_main.py
```

## 📊 Performance Monitoring

### Real-time Metrics
The system now provides detailed performance metrics:

```
[TIMER] [REQ_123456] Image Decode: 0.023s
[TIMER] [REQ_123456] Face Recognition Pipeline: 0.456s
[DETECTION] Faces detected: 2
[SYSTEM] CPU: 45.2%, Memory: 67.8% (4.23GB used)
```

### Performance Thresholds
- **Decode Time**: < 0.1s ⚠️ Warning if > 0.1s
- **Detection Time**: < 0.5s ⚠️ Warning if > 0.5s
- **Encoding Time**: < 0.8s ⚠️ Warning if > 0.8s
- **Compare Time**: < 0.1s ⚠️ Warning if > 0.1s
- **Total Time**: < 1.0s ⚠️ Warning if > 1.0s

## 🔍 Debugging Features

### 1. Structured Logging
All logs are now structured with timestamps, levels, and context:

```
2024-01-15 10:30:15,123 [INFO] FaceRecognition: [REQ_123456] Processing detection request
2024-01-15 10:30:15,145 [INFO] FaceRecognition.FaceRecog: Face detection: 2 faces in 0.234s
2024-01-15 10:30:15,167 [WARNING] FaceRecognition: [DETECTION] Many faces detected (5) - may impact performance
```

### 2. Face Detection Analysis
- **0 faces**: Detection might be failing (check lighting/camera)
- **1-3 faces**: Optimal performance
- **4+ faces**: May impact performance, consider limiting

### 3. CPU & Memory Monitoring
- CPU > 90%: Likely bottleneck in face processing
- CPU 30-50%: Possible I/O or network issues
- Memory usage logged with each request

## ⚡ Optimizations Applied

### 1. Frame Rate Limiting
- Processes every 3rd frame by default
- Reduces CPU load while maintaining responsiveness
- Configurable via `FRAME_SKIP` variable

### 2. Face Count Limiting
- Limits to 3 faces per frame maximum
- Prevents performance degradation with crowds
- Configurable via `MAX_FACES_PER_FRAME`

### 3. Image Resizing
- Automatically resizes to 40% of original size
- Reduces processing time significantly
- Maintains accuracy for face recognition

### 4. Model Selection
- Uses HOG model for CPU efficiency
- Faster than CNN but still accurate
- Can be changed in `face_recog.py`

## 🎯 Target Performance

### Ideal Metrics
- **Detection**: < 0.2s
- **Encoding**: < 0.3s
- **Total**: < 0.5s
- **CPU Usage**: < 50%
- **Memory**: < 2GB

### Current Optimizations
- ✅ Image resizing (fx=0.4)
- ✅ Frame skipping (every 3rd frame)
- ✅ Face limiting (max 3 per frame)
- ✅ HOG model usage
- ✅ Structured logging
- ✅ Performance timing
- ✅ System monitoring

## 🔧 Configuration

### Debug Settings (`config.py`)
```python
DEBUG_CONFIG = {
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'log_file': 'logs/debug.log',
    'enable_performance_timing': True,
    'enable_cpu_monitoring': True,
    'performance_thresholds': {
        'decode_time': 0.1,
        'detection_time': 0.5,
        'encoding_time': 0.8,
        'compare_time': 0.1,
        'total_time': 1.0
    }
}
```

### Application Settings
```python
MAIN_CONFIG = {
    'MAX_NAMED_FACES': 15,
    'COOLDOWN': 300,      # 5 minutes between greetings
    'SPEAK_DELAY': 2,     # 2 seconds between speech
    'DISAPPEAR_TIME': 300 # 5 minutes to forget faces
}
```

## 📈 Monitoring Commands

### Check Logs
```bash
# View recent logs
tail -f logs/debug.log

# Search for errors
grep "ERROR" logs/debug.log

# Search for performance warnings
grep "WARNING.*TIMER" logs/debug.log
```

### System Monitoring
```python
# In Python console
import psutil
print(f"CPU: {psutil.cpu_percent()}%")
print(f"Memory: {psutil.virtual_memory().percent}%")
```

## 🚨 Troubleshooting

### Common Issues

1. **No faces detected**
   - Check camera/lighting
   - Verify image format
   - Check log: `[DETECTION] Faces detected: 0`

2. **Slow performance**
   - Check CPU usage > 90%
   - Reduce `FRAME_SKIP` or increase `MAX_FACES_PER_FRAME`
   - Consider smaller resize factor

3. **High memory usage**
   - Monitor with system logs
   - Check for memory leaks in anime prediction
   - Reduce face processing limits

4. **Network delays (for IP cameras)**
   - Check connection stability
   - Monitor stream buffering
   - Consider local cameras for better performance

### Quick Fixes

1. **Immediate performance boost**:
   ```python
   # In main.py
   FRAME_SKIP = 4  # Process every 5th frame
   MAX_FACES_PER_FRAME = 2  # Max 2 faces
   ```

2. **Better accuracy**:
   ```python
   # In face_recog.py
   small_frame = cv2.resize(frame, (0, 0), fx=0.6, fy=0.6)  # Increase from 0.4
   ```

3. **Debug mode**:
   ```python
   # In config.py
   DEBUG_CONFIG['log_level'] = 'DEBUG'
   ```

## 📋 API Response Format

### Success Response
```json
{
  "status": "success",
  "faces": [
    {
      "name": "JOHN",
      "box": {"x1": 100, "y1": 50, "x2": 200, "y2": 150}
    }
  ],
  "performance": {
    "total_time": 0.456,
    "faces_detected": 1
  }
}
```

### Error Response
```json
{
  "error": "Invalid image",
  "performance": {
    "total_time": 0.023,
    "error": true
  }
}
```

## 🎉 Next Steps

1. **Monitor performance** with the new logging system
2. **Adjust thresholds** based on your hardware
3. **Fine-tune optimizations** for your specific use case
4. **Add more monitoring** if needed (GPU, network, etc.)

The system is now much more transparent and easier to debug! 🎯