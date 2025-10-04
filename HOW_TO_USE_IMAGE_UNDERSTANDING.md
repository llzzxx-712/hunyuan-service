# 图片理解功能使用指南

## 🎉 恭喜！系统验证100%通过

您的图片理解系统已经完全就绪，可以开始使用了！

## 🚀 使用方法

### 方法一：直接使用（推荐）

```bash
# 运行使用示例
python use_image_understanding.py
```

这个脚本会：
- 自动创建一个测试图像
- 使用多种提示词测试图片理解
- 显示AI的回复结果
- 保存测试图像为 `sample_image.png`

### 方法二：启动服务使用API

```bash
# 1. 启动图片理解服务
export SERVICE_MODE=image_understanding
python start_image_understanding_service.py

# 2. 在另一个终端运行测试
python test_image_understanding.py
```

### 方法三：使用HTTP API

```bash
# 启动服务后，使用curl测试
curl -X POST http://localhost:8000/understand \
  -H "Content-Type: application/json" \
  -d '{
    "image": "base64_encoded_image_data",
    "prompt": "What do you see in this image?",
    "max_tokens": 256,
    "temperature": 0.7
  }'
```

## 📸 支持的图像格式

- **格式**: PNG, JPEG, JPG
- **大小**: 建议不超过2MB
- **分辨率**: 任意分辨率，建议512x512以上
- **编码**: 需要base64编码

## 💬 提示词示例

### 基础理解
```
"What do you see in this image?"
"Describe what's in this picture."
"Tell me about this image."
```

### 详细分析
```
"Describe all the objects, colors, and text in this image."
"What shapes and patterns do you see?"
"List all the elements in this image."
```

### 特定任务
```
"What text is written in this image?"
"What colors are present?"
"How many objects are there?"
```

## 🔧 参数说明

### API参数
- `image`: base64编码的图像数据
- `prompt`: 理解提示词
- `max_tokens`: 最大回复长度（1-2048）
- `temperature`: 创造性程度（0.1-2.0）

### 推荐设置
```json
{
  "max_tokens": 512,
  "temperature": 0.7
}
```

## 📊 性能特点

- **模型**: Qwen2.5-VL-3B-Instruct
- **设备**: CUDA（如果可用）
- **响应时间**: 通常2-10秒
- **准确率**: 高精度图像理解

## 🎯 使用场景

### 1. 图像内容分析
- 识别图像中的物体
- 描述场景和活动
- 分析图像主题

### 2. 文本识别
- 读取图像中的文字
- 识别标识和标签
- 提取文档内容

### 3. 颜色和形状分析
- 识别颜色组合
- 分析几何形状
- 描述视觉元素

### 4. 创意应用
- 图像描述生成
- 内容审核
- 自动标注

## 🔍 故障排除

### 常见问题

1. **服务未启动**
   ```
   Error: 无法连接到服务
   ```
   **解决方案**: 先启动服务
   ```bash
   export SERVICE_MODE=image_understanding
   python start_image_understanding_service.py
   ```

2. **图像格式错误**
   ```
   Error: Invalid image format
   ```
   **解决方案**: 确保图像是有效的PNG/JPEG格式

3. **响应时间过长**
   ```
   Timeout: Request took too long
   ```
   **解决方案**: 减少max_tokens或使用更简单的提示词

### 调试模式

```bash
# 启用详细日志
export LOG_LEVEL=DEBUG
python use_image_understanding.py
```

## 📈 优化建议

### 1. 提示词优化
- 使用清晰、具体的问题
- 避免过于复杂的描述
- 根据需求调整详细程度

### 2. 参数调优
- 调整temperature控制创造性
- 设置合适的max_tokens
- 根据图像复杂度调整参数

### 3. 性能优化
- 使用GPU加速（如果可用）
- 优化图像大小
- 批量处理多个图像

## 🎉 开始使用

现在您可以：

1. **运行示例**: `python use_image_understanding.py`
2. **启动服务**: `python start_image_understanding_service.py`
3. **查看API文档**: http://localhost:8000/docs
4. **测试功能**: `python test_image_understanding.py`

## 📚 相关文档

- [README.md](README.md) - 项目总体说明
- [IMAGE_UNDERSTANDING_TEST_COMPLETION.md](IMAGE_UNDERSTANDING_TEST_COMPLETION.md) - 测试完成报告
- [QWEN2VL_IMAGE_UNDERSTANDING_FIX.md](QWEN2VL_IMAGE_UNDERSTANDING_FIX.md) - 修复指南

---

**系统状态**: ✅ 100% 验证通过
**功能状态**: ✅ 完全可用
**使用建议**: 🚀 立即开始使用
