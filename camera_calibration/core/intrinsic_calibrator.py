"""
内参计算模块
负责相机内参矩阵和畸变系数的计算
"""

import cv2
import numpy as np
from typing import Tuple, Optional


class IntrinsicCalibrator:
    
    def __init__(self, image_size: Tuple[int, int], logger=None):
        """
        初始化
        
        Args:
            image_size: (宽度, 高度) 图像尺寸
            logger: 日志记录器
        """
        self.image_size = image_size
        self.logger = logger
        
        # 内参结果
        self.camera_matrix = None
        self.dist_coeffs = None
        
        self._log(f"初始化内参标定器，图像尺寸: {image_size[0]}x{image_size[1]}")
    
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def calibrate(self, objpoints: list, imgpoints: list,
                  flags: int = None) -> Tuple[bool, str]:
        """
        计算相机内参
        
        Args:
            objpoints: 三维坐标点列表
            imgpoints: 二维角点坐标列表
            flags: OpenCV标定标志
            
        Returns:
            (是否成功, 消息, 旋转向量列表,平移向量列表)
        """
        self._log("开始计算相机内参...")
        
        try:
            # 设置默认标定标志
            if flags is None:
                flags = cv2.CALIB_FIX_K4 + cv2.CALIB_FIX_K5 + cv2.CALIB_FIX_K6
            
            # 执行标定
            ret, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
                objpoints, imgpoints, self.image_size, None, None, flags=flags
            )
            
            if not ret:
                return False, "内参计算失败"
            
            self.camera_matrix = camera_matrix
            self.dist_coeffs = dist_coeffs
            
            self._log("内参计算成功")
            self._log(f"焦距: fx={camera_matrix[0,0]:.4f}, fy={camera_matrix[1,1]:.4f}")
            self._log(f"主点: cx={camera_matrix[0,2]:.4f}, cy={camera_matrix[1,2]:.4f}")
            
            return True, "内参计算成功", rvecs, tvecs
            
        except Exception as e:
            return False, f"内参计算出错: {str(e)}"
    
    def get_camera_matrix(self) -> Optional[np.ndarray]:
        """获取相机内参矩阵"""
        return self.camera_matrix
    
    def get_dist_coeffs(self) -> Optional[np.ndarray]:
        """获取畸变系数"""
        return self.dist_coeffs
    
    def get_intrinsics_dict(self) -> Optional[dict]:
        """
        获取内参字典
        
        Returns:
            {
                'camera_matrix': 相机内参矩阵
                'dist_coeffs': 畸变系数
                'fx', 'fy', 'cx', 'cy': 焦距和主点
            }
        """
        if self.camera_matrix is None:
            return None
        
        return {
            'camera_matrix': self.camera_matrix,
            'dist_coeffs': self.dist_coeffs,
            'fx': self.camera_matrix[0, 0],
            'fy': self.camera_matrix[1, 1],
            'cx': self.camera_matrix[0, 2],
            'cy': self.camera_matrix[1, 2]
        }
