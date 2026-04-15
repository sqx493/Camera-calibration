"""
三维点生成模块
负责生成棋盘格的三维世界坐标点
"""

import numpy as np
from typing import Tuple


class PointGenerator:
    
    def __init__(self, chessboard_size: Tuple[int, int], square_size: float, logger=None):
        """
        初始化
        
        Args:
            chessboard_size: (宽度, 高度) 内角点数量
            square_size: 方格边长（毫米）
            logger: 日志记录器
        """
        self.chessboard_width = chessboard_size[0]
        self.chessboard_height = chessboard_size[1]
        self.square_size = square_size
        self.logger = logger
        
        # 预先生成棋盘格的三维坐标点
        self._object_points = self._generate_object_points()
        
        self._log(f"初始化三维点生成器: {chessboard_size[0]}x{chessboard_size[1]}, "
                 f"方格大小 {square_size}mm, 总点数 {len(self._object_points)}")
    
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def _generate_object_points(self) -> np.ndarray:
        """
        生成棋盘格的三维坐标点
        
        Returns:
            Nx3 的三维坐标数组，Z坐标为0
        """
        # 创建网格点 (0,0,0), (1,0,0), (2,0,0), ...
        objp = np.zeros((self.chessboard_width * self.chessboard_height, 3), np.float32)
        objp[:, :2] = np.mgrid[0:self.chessboard_width, 0:self.chessboard_height].T.reshape(-1, 2)
        # 转换为实际尺寸
        objp *= self.square_size
        return objp
    
    def get_object_points(self) -> np.ndarray:
        """
        获取棋盘格三维坐标点
        
        Returns:
            Nx3 的三维坐标数组
        """
        return self._object_points.copy()
    
    def get_points_count(self) -> int:
        """获取角点总数"""
        return self.chessboard_width * self.chessboard_height
    
    def get_chessboard_size(self) -> Tuple[int, int]:
        """获取棋盘格尺寸"""
        return (self.chessboard_width, self.chessboard_height)
    
    def get_square_size(self) -> float:
        """获取方格大小"""
        return self.square_size
