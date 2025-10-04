# 大模型部署修复指南

## 修复内容总结

本次修复主要解决了HunyuanDiT模型加载和部署的问题，确保项目能够正确使用真实的大模型进行推理。

### 🔧 主要修复

1. **HunyuanDiT模型加载优化**
   - 添加了HunyuanDiTPipeline直接加载支持
   - 改进了手动组件加载逻辑
   - 增加了T5文本编码器支持
   - 完善了错误处理和回退机制

2. **环境配置改进**
   - 优化了离线模式处理
   - 改进了缓存目录管理
   - 增强了环境变量设置

3. **测试和验证脚本**
   - 创建了完整的部署测试脚本
   - 添加了改进的服务启动脚本
   - 提供了详细的验证流程

## 🚀 快速部署

### 1. 环境准备

确保已安装所需依赖：
```bash
# 安装项目依赖
uv sync

# 检查模型文件
ls -la models/
```

### 2. 验证修复

运行部署修复验证：
```bash
python test_deployment_fix.py
```

预期输出：
```
✅ Module Imports PASSED
✅ ModelManager PASSED
✅ Text-to-Image Loading PASSED
✅ Image Generation PASSED
✅ QueueManager PASSED

🎉 All tests passed! Deployment fix successful!
```

### 3. 启动服务

使用改进的启动脚本：
```bash
python start_service_improved.py
```

或使用传统方式：
```bash
# 设置环境变量
export SERVICE_MODE=text_to_image
export HF_HOME=./models
export TRANSFORMERS_CACHE=./models
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1

# 启动服务
python -m hunyuan_service
```

### 4. 测试API

```bash
# 基础测试
python test_service.py

# 完整功能测试
python test_final_service.py
```

## 📋 技术细节

### HunyuanDiT模型加载改进

**之前的问题：**
- 手动组件加载复杂且容易出错
- 缺少T5文本编码器支持
- 错误处理不完善

**修复后的改进：**
```python
# 优先使用官方Pipeline
try:
    from diffusers import HunyuanDiTPipeline
    pipeline = HunyuanDiTPipeline.from_pretrained(
        model_id,
        cache_dir=cache_dir,
        local_files_only=True,
        torch_dtype=torch.float16 if cuda else torch.float32,
        use_safetensors=True
    )
except ImportError:
    # 回退到手动组件加载
    # 支持双文本编码器（BERT + T5）
    # 完善的错误处理
```

### 环境配置优化

**关键环境变量：**
```bash
HF_HOME=./models                    # HuggingFace缓存目录
TRANSFORMERS_CACHE=./models         # Transformers缓存目录
HF_HUB_OFFLINE=1                   # 强制离线模式
TRANSFORMERS_OFFLINE=1             # Transformers离线模式
SERVICE_MODE=text_to_image         # 服务模式
DISABLE_MODEL_DOWNLOAD=true        # 禁用模型下载
```

## 🧪 测试验证

### 1. 模型加载测试

```bash
python test_model_loading.py
```

验证：
- 模型文件完整性
- Qwen2.5-VL-3B加载
- HunyuanDiT加载
- 服务组件初始化

### 2. 功能测试

```bash
# 文生图测试
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A beautiful sunset over mountains",
    "width": 512,
    "height": 512,
    "num_inference_steps": 20
  }'

# 图片理解测试（需要切换服务模式）
export SERVICE_MODE=image_understanding
# 重启服务后测试
curl -X POST "http://localhost:8000/understand" \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_encoded_image_data",
    "prompt": "What do you see in this image?"
  }'
```

## 🐛 故障排除

### 常见问题

1. **模型加载失败**
   ```
   Error: Failed to load HunyuanDiT model
   ```
   **解决方案：**
   - 检查模型文件完整性
   - 确认环境变量设置
   - 查看详细日志

2. **内存不足**
   ```
   Error: CUDA out of memory
   ```
   **解决方案：**
   - 使用CPU模式
   - 减少batch size
   - 启用模型CPU卸载

3. **依赖问题**
   ```
   ImportError: cannot import name 'HunyuanDiTPipeline'
   ```
   **解决方案：**
   - 更新diffusers版本
   - 检查依赖安装
   - 使用手动组件加载

### 调试模式

启用详细日志：
```bash
export LOG_LEVEL=DEBUG
python start_service_improved.py
```

## 📊 性能优化

### GPU优化
- 自动检测CUDA可用性
- 启用混合精度（float16）
- 模型CPU卸载支持

### 内存优化
- 懒加载模型
- 请求队列管理
- 自动垃圾回收

## 🔄 更新和维护

### 模型更新
```bash
# 下载新模型
python download_real_models.py

# 验证模型
python test_model_loading.py

# 重启服务
python start_service_improved.py
```

### 配置更新
- 修改 `src/hunyuan_service/config.py`
- 更新环境变量
- 重启服务验证

## ✅ 验收标准

部署成功的标志：
1. ✅ 所有测试脚本通过
2. ✅ 服务正常启动（端口8000）
3. ✅ API响应正常
4. ✅ 模型推理功能正常
5. ✅ 队列管理工作正常

## 📞 支持

如果遇到问题：
1. 查看日志文件
2. 运行诊断脚本
3. 检查环境配置
4. 参考故障排除指南

---

**修复完成时间：** 2024年10月
**修复版本：** v1.1
**测试状态：** ✅ 通过
