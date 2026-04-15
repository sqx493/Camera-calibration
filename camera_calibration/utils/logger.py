"""
日志记录模块
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path


class Logger:
    """日志记录类"""
    
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, log_dir='logs', log_level=logging.INFO):
        """
        初始化日志记录器
        
        Args:
            log_dir: 日志文件存放目录
            log_level: 日志级别
        """
        # 避免重复初始化
        if hasattr(self, 'initialized'):
            return
        
        self.log_dir = log_dir
        self.log_level = log_level
        self.logger = None
        self.log_file = None
        self.gui_callback = None  # GUI回调函数
        
        self._setup_logger()
        self.initialized = True
    
    def _setup_logger(self):
        """设置日志记录器"""
        # 创建日志目录
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 生成日志文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.log_file = os.path.join(self.log_dir, f'calibration_{timestamp}.log')
        
        # 创建日志记录器
        self.logger = logging.getLogger('CameraCalibration')
        self.logger.setLevel(self.log_level)
        
        # 清除已有的处理器
        self.logger.handlers.clear()
        
        # 文件处理器
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(self.log_level)
        file_format = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # 控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)
        console_format = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_format)
        
        # 添加处理器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        self.info(f"日志记录开始 - 日志文件: {self.log_file}")
    
    def set_gui_callback(self, callback):
        """
        设置GUI回调函数，用于在界面上显示日志
        
        Args:
            callback: 回调函数，接收(level, message)参数
        """
        self.gui_callback = callback
    
    def _log(self, level, message):
        """内部日志记录方法"""
        if self.logger:
            if level == 'debug':
                self.logger.debug(message)
            elif level == 'info':
                self.logger.info(message)
            elif level == 'warning':
                self.logger.warning(message)
            elif level == 'error':
                self.logger.error(message)
            elif level == 'critical':
                self.logger.critical(message)
        
        # 调用GUI回调
        if self.gui_callback:
            try:
                self.gui_callback(level, message)
            except Exception:
                pass
    
    def debug(self, message):
        """记录调试信息"""
        self._log('debug', message)
    
    def info(self, message):
        """记录普通信息"""
        self._log('info', message)
    
    def warning(self, message):
        """记录警告信息"""
        self._log('warning', message)
    
    def error(self, message):
        """记录错误信息"""
        self._log('error', message)
    
    def critical(self, message):
        """记录严重错误信息"""
        self._log('critical', message)
    
    def get_log_file(self):
        """获取当前日志文件路径"""
        return self.log_file
    
    def section(self, title):
        """
        记录章节分隔线
        
        Args:
            title: 章节标题
        """
        separator = "=" * 50
        self.info("")
        self.info(separator)
        self.info(f"  {title}")
        self.info(separator)
