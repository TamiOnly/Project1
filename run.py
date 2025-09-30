#!/usr/bin/env python3
"""
高中科创课智能助手启动脚本
"""

import os
from app import app

if __name__ == '__main__':
    # 从环境变量获取配置，如果没有则使用默认值
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    
    print("=" * 60)
    print("🧪 高中科创课智能助手")
    print("=" * 60)
    print(f"🌐 服务地址: http://{host}:{port}")
    print(f"🔧 调试模式: {'开启' if debug else '关闭'}")
    print("=" * 60)
    print("功能介绍:")
    print("📊 1. 实验方案可行性评估")
    print("💬 2. 智能交互问答助手")
    print("📈 3. 实验结果综合评价")
    print("=" * 60)
    print("正在启动服务器...")
    
    try:
        app.run(debug=debug, host=host, port=port)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        print("请检查端口是否被占用或配置是否正确")