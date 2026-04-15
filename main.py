# -*- coding: utf-8 -*-
"""
相机标定工具 - 主程序入口
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_dependencies():
    """检查必要的依赖库"""
    missing = []
    
    try:
        import cv2
    except ImportError:
        missing.append("opencv-python")
    
    try:
        import numpy
    except ImportError:
        missing.append("numpy")
    
    try:
        import scipy
    except ImportError:
        missing.append("scipy")
    
    return missing

def main():
    """主函数"""
    
    # 启动GUI
    try:
        from camera_calibration.gui.main_window import MainWindow
        
        app = MainWindow()
        app.run()
        
    except ImportError as e:
        sys.exit(1)
    except Exception as e:
        sys.exit(1)

if __name__ == '__main__':
    main()
