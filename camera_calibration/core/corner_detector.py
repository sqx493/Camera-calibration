"""
角点检测模块
负责棋盘格角点的检测和亚像素精确化
"""

import cv2
import numpy as np
from typing import Tuple, Optional, List
import os

from .point_generator import PointGenerator


def _imread_unicode(path: str) -> Optional[np.ndarray]:
    """支持中文路径的 cv2.imread 替代方案"""
    try:
        buf = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None


class CornerDetector:
    
    def __init__(self, point_generator: PointGenerator, logger=None):
        """
        初始化
        
        Args:
            point_generator: 三维点生成器
            logger: 日志记录器
        """
        self.point_generator = point_generator
        self.logger = logger
        
        # 亚像素精确化标准
        self.criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
        
        # 获取棋盘格尺寸
        self.chessboard_size = point_generator.get_chessboard_size()
        
        self._log(f"初始化角点检测器: 棋盘格 {self.chessboard_size[0]}x{self.chessboard_size[1]}")
    
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def detect_single(self, image_path: str) -> Optional[Tuple[np.ndarray, np.ndarray]]:
        """
        在单张图片中检测棋盘格角点
        
        Args:
            image_path: 图片路径
            
        Returns:
            (objpoints, imgpoints) 或 None（检测失败）
            - objpoints: 三维坐标点 (Nx3)
            - imgpoints: 二维角点坐标 (Nx1x2)
        """
        try:
            # 读取图片（支持中文路径）
            img = _imread_unicode(image_path)
            if img is None:
                self._log(f"无法读取图片: {image_path}", 'error')
                return None
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # 查找棋盘格角点
            ret, corners = cv2.findChessboardCorners(
                gray, 
                self.chessboard_size,
                cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE + cv2.CALIB_CB_FAST_CHECK
            )
            
            if ret:
                # 亚像素精确化
                corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), self.criteria)
                objpoints = self.point_generator.get_object_points()
                return objpoints, corners2
            else:
                self._log(f"未检测到棋盘格: {os.path.basename(image_path)}", 'warning')
                return None
                
        except Exception as e:
            self._log(f"处理图片失败 {os.path.basename(image_path)}: {e}", 'error')
            return None
    
    def detect_batch(self, image_files: List[str]) -> Tuple[List, List, List[int]]:
        """
        批量检测多张图片的角点
        
        Args:
            image_files: 图片文件路径列表
            
        Returns:
            (objpoints_list, imgpoints_list, valid_indices)
        """
        self._log("开始批量检测棋盘格角点...")
        
        objpoints = []
        imgpoints = []
        valid_indices = []
        success_count = 0
        
        for idx, image_path in enumerate(image_files):
            result = self.detect_single(image_path)
            if result is not None:
                objp, corners = result
                objpoints.append(objp)
                imgpoints.append(corners)
                valid_indices.append(idx)
                success_count += 1
                self._log(f"  [{idx+1}/{len(image_files)}] OK {os.path.basename(image_path)}")
            else:
                self._log(f"  [{idx+1}/{len(image_files)}] FAIL {os.path.basename(image_path)}")
        
        self._log(f"角点检测完成: {success_count}/{len(image_files)} 张图片成功")
        
        return objpoints, imgpoints, valid_indices
