"""
配置管理模块
管理软件的配置信息，包括默认路径等
"""

import os
import json
from pathlib import Path


class Settings:
    """配置管理类"""
    
    # 默认配置
    DEFAULT_CONFIG = {
        'input_image_folder': r'C:\project\input\images',
        'input_coord_file': r'C:\project\input\robot_coords.txt',
        'output_folder': r'C:\project\output',
        'chessboard_width': 8,      # 棋盘格内角点宽度（方格数-1）
        'chessboard_height': 11,     # 棋盘格内角点高度（方格数-1）
        'square_size': 6.0,        # 棋盘格方格大小（mm）
        'image_extensions': ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'],
    }
    
    CONFIG_FILE = 'calibration_config.json'
    
    def __init__(self):
        """初始化配置"""
        self.config = self.DEFAULT_CONFIG.copy()
        self.load()
    
    def load(self):
        """从文件加载配置"""
        config_path = self._get_config_path()
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
            except Exception as e:
                print(f"加载配置文件失败: {e}，使用默认配置")
    
    def save(self):
        """保存配置到文件"""
        config_path = self._get_config_path()
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(config_path) or '.', exist_ok=True)
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def _get_config_path(self):
        """获取配置文件路径"""
        # 放在程序运行目录下
        return os.path.join(os.path.dirname(os.path.dirname(__file__)), self.CONFIG_FILE)
    
    def get(self, key, default=None):
        """获取配置项"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """设置配置项"""
        self.config[key] = value
    
    def get_image_folder(self):
        """获取图片输入文件夹"""
        return self.get('input_image_folder')
    
    def set_image_folder(self, path):
        """设置图片输入文件夹"""
        self.set('input_image_folder', path)
    
    def get_coord_file(self):
        """获取坐标文件路径"""
        return self.get('input_coord_file')
    
    def set_coord_file(self, path):
        """设置坐标文件路径"""
        self.set('input_coord_file', path)
    
    def get_output_folder(self):
        """获取输出文件夹"""
        return self.get('output_folder')
    
    def set_output_folder(self, path):
        """设置输出文件夹"""
        self.set('output_folder', path)
    
    def reset_to_default(self):
        """重置为默认配置"""
        self.config = self.DEFAULT_CONFIG.copy()
