# 故障排除指南

## Cursor扩展问题解决方案

### 问题：无法安装扩展anyshpere.cursor-deeplink因为找不到它

这是一个常见的Cursor扩展问题，以下是几种解决方案：

#### 方案一：手动在Cursor中打开项目
1. 打开Cursor应用
2. 使用 `File` → `Open Folder` 或 `Ctrl/Cmd + O`
3. 选择项目文件夹：`/workspace` 或你下载的项目文件夹

#### 方案二：使用命令行打开
如果你已经安装了Cursor，可以在终端中运行：
```bash
cursor /workspace
```

#### 方案三：重新安装Cursor扩展
1. 打开Cursor
2. 进入扩展市场 (Extensions)
3. 搜索并重新安装相关扩展

#### 方案四：直接运行项目
你可以直接在任何代码编辑器中打开项目：

1. **使用VS Code**：
   ```bash
   code /workspace
   ```

2. **使用PyCharm**：
   - File → Open → 选择项目文件夹

3. **使用任何文本编辑器**：
   - 直接打开项目文件夹

## 项目运行指南

无论使用什么编辑器，都可以按以下步骤运行项目：

### 1. 安装Python依赖
```bash
cd /workspace
pip install -r requirements.txt
```

### 2. 配置环境变量
复制环境变量模板：
```bash
cp .env.example .env
```

编辑 `.env` 文件，设置必要的配置：
```
SECRET_KEY=your-secret-key-here-12345
DEBUG=True
HOST=0.0.0.0
PORT=5000
```

### 3. 运行项目
有三种方式启动项目：

**方式一：使用启动脚本（推荐）**
```bash
python run.py
```

**方式二：直接运行Flask应用**
```bash
python app.py
```

**方式三：使用Flask命令**
```bash
export FLASK_APP=app.py
export FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000
```

### 4. 访问应用
打开浏览器访问：`http://localhost:5000`

## 常见问题解决

### 问题1：ModuleNotFoundError
**错误**：`ModuleNotFoundError: No module named 'xxx'`

**解决方案**：
```bash
pip install -r requirements.txt
```

### 问题2：端口被占用
**错误**：`Address already in use`

**解决方案**：
1. 更改端口：
   ```bash
   python app.py
   # 然后修改app.py中的端口号
   ```

2. 或者终止占用端口的进程：
   ```bash
   # Linux/Mac
   lsof -ti:5000 | xargs kill -9
   
   # Windows
   netstat -ano | findstr :5000
   taskkill /PID <PID> /F
   ```

### 问题3：权限问题
**错误**：Permission denied

**解决方案**：
```bash
chmod +x run.py
# 或者使用
python run.py
```

### 问题4：中文显示问题
如果中文显示有问题，确保：
1. 浏览器编码设置为UTF-8
2. 系统支持中文字符集

## 开发环境建议

### 推荐的代码编辑器
1. **Cursor** - AI增强的代码编辑器
2. **VS Code** - 微软开发的免费编辑器
3. **PyCharm** - JetBrains的Python IDE
4. **Sublime Text** - 轻量级编辑器

### 推荐的浏览器
- Chrome/Chromium
- Firefox
- Safari
- Edge

### Python版本要求
- Python 3.8 或更高版本
- 推荐使用 Python 3.9-3.11

## 部署相关问题

### 生产环境部署
如果要部署到生产环境：

1. **使用Gunicorn**：
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

2. **使用uWSGI**：
   ```bash
   pip install uwsgi
   uwsgi --http :8000 --wsgi-file app.py --callable app
   ```

3. **使用Docker**：
   ```bash
   # 创建Dockerfile（已包含在项目中）
   docker build -t science-assistant .
   docker run -p 5000:5000 science-assistant
   ```

### 性能优化
1. 启用Gzip压缩
2. 使用CDN加速静态资源
3. 配置缓存策略
4. 使用负载均衡

## 获取帮助

如果以上方案都无法解决问题，请：

1. **检查系统要求**：确保Python版本符合要求
2. **查看错误日志**：运行时的完整错误信息
3. **环境信息**：操作系统、Python版本、Cursor版本
4. **重新下载项目**：确保项目文件完整

## 联系支持

如果问题仍然存在，可以：
1. 查看项目GitHub Issues
2. 提交新的Issue并附上详细的错误信息
3. 联系开发团队

---
**记住：即使Cursor扩展有问题，项目依然可以在任何代码编辑器中正常运行！**