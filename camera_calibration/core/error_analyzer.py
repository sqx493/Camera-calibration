"""
误差分析模块
负责计算重投影误差和标定结果验证
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional


class ErrorAnalyzer:
    
    def __init__(self, logger=None):
        """
        初始化
        
        Args:
            logger: 日志记录器
        """
        self.logger = logger
        self.reprojection_error = None
        self.per_image_errors = None
        
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def calculate_reprojection_error(self, objpoints: list, imgpoints: list,
                                      rvecs: list, tvecs: list,
                                      camera_matrix: np.ndarray,
                                      dist_coeffs: np.ndarray) -> float:
        """
        计算重投影误差
        
        Args:
            objpoints: 三维坐标点列表
            imgpoints: 二维角点坐标列表
            rvecs: 旋转向量列表
            tvecs: 平移向量列表
            camera_matrix: 相机内参矩阵
            dist_coeffs: 畸变系数
            
        Returns:
            平均重投影误差（像素）
        """
        total_error = 0
        total_points = 0
        self.per_image_errors = []
        
        for i, (objp, imgp, rvec, tvec) in enumerate(zip(objpoints, imgpoints, rvecs, tvecs)):
            projected, _ = cv2.projectPoints(objp, rvec, tvec, camera_matrix, dist_coeffs)
            error = cv2.norm(imgp, projected, cv2.NORM_L2)
            error_squared = error * error
            total_error += error_squared
            total_points += len(objp)
            
            # 计算每张图片的平均误差
            per_image_error = np.sqrt(error_squared / len(objp))
            self.per_image_errors.append(per_image_error)
        
        self.reprojection_error = np.sqrt(total_error / total_points)
        
        self._log(f"重投影误差计算完成: {self.reprojection_error:.6f} pixels")
        return self.reprojection_error
    
    def get_reprojection_error(self) -> Optional[float]:
        """获取整体重投影误差"""
        return self.reprojection_error
    
    def get_per_image_errors(self) -> Optional[List[float]]:
        """获取每张图片的重投影误差"""
        return self.per_image_errors
    
    def get_error_statistics(self) -> Optional[dict]:
        """
        获取误差统计信息
        
        Returns:
            {
                'mean': 平均误差,
                'min': 最小误差,
                'max': 最大误差,
                'std': 标准差
            }
        """
        if self.per_image_errors is None:
            return None
        
        errors = np.array(self.per_image_errors)
        return {
            'mean': float(np.mean(errors)),
            'min': float(np.min(errors)),
            'max': float(np.max(errors)),
            'std': float(np.std(errors))
        }
    
    def validate_calibration(self, camera_matrix: np.ndarray,
                             max_reprojection_error: float = 1.0) -> Tuple[bool, str]:
        """
        验证标定结果的有效性
        
        Args:
            camera_matrix: 相机内参矩阵
            max_reprojection_error: 最大允许的重投影误差
            
        Returns:
            (是否有效, 消息)
        """
        if camera_matrix is None:
            return False, "尚未进行标定"
        
        # 检查内参矩阵
        fx = camera_matrix[0, 0]
        fy = camera_matrix[1, 1]
        
        if fx <= 0 or fy <= 0:
            return False, "焦距值无效"
        
        if fx / fy < 0.5 or fx / fy > 2.0:
            self._log("警告: fx/fy 比例异常", 'warning')
        
        # 检查重投影误差
        if self.reprojection_error is not None:
            if self.reprojection_error > max_reprojection_error:
                return False, f"重投影误差过大: {self.reprojection_error:.2f} > {max_reprojection_error}"
        
        return True, "标定结果有效"

