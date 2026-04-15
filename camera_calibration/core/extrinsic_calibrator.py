"""
外参处理
负责每张图片外参（旋转矩阵和平移向量）的处理
"""

import cv2
import numpy as np
from typing import List, Optional, Tuple


class ExtrinsicCalibrator:
    
    def __init__(self, logger=None):
        """
        初始化
        
        Args:
            logger: 日志记录器
        """
        self.logger = logger
        
        # 外参结果
        self.rvecs = None  # 旋转向量列表
        self.tvecs = None  # 平移向量列表
        self.rotation_matrices = None  # 旋转矩阵列表
        
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def set_extrinsics(self, rvecs: list, tvecs: list):
        """
        设置外参数据并计算旋转矩阵
        
        Args:
            rvecs: 旋转向量列表
            tvecs: 平移向量列表
        """
        self.rvecs = rvecs
        self.tvecs = tvecs
        
        # 将旋转向量转换为旋转矩阵
        self.rotation_matrices = []
        for rvec in rvecs:
            R, _ = cv2.Rodrigues(rvec)
            self.rotation_matrices.append(R)
        
        self._log(f"外参设置完成: {len(rvecs)} 组位姿")


