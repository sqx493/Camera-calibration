"""
相机标定主模块
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional

from .point_generator import PointGenerator


def _imread_unicode(path: str) -> Optional[np.ndarray]:
    """支持中文路径的 cv2.imread 替代方案"""
    try:
        buf = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(buf, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None
from .corner_detector import CornerDetector
from .intrinsic_calibrator import IntrinsicCalibrator
from .extrinsic_calibrator import ExtrinsicCalibrator
from .error_analyzer import ErrorAnalyzer


class CameraCalibrator:

    def __init__(self, chessboard_size: Tuple[int, int], square_size: float, logger=None):
        """
        初始化
        
        Args:
            chessboard_size: (宽度, 高度) 内角点数量
            square_size: 方格边长（毫米）
            logger: 日志记录器
        """
        self.logger = logger
        
        # 初始化各子模块
        self.point_generator = PointGenerator(chessboard_size, square_size, logger)
        self.corner_detector = CornerDetector(self.point_generator, logger)
        self.intrinsic_calibrator = None
        self.extrinsic_calibrator = ExtrinsicCalibrator(logger)
        self.error_analyzer = ErrorAnalyzer(logger)
        
        # 数据存储
        self.image_files = []
        self.valid_indices = []
        self.image_size = None
        
        self._log(f"初始化相机标定器: 棋盘格 {chessboard_size[0]}x{chessboard_size[1]}, "
                 f"方格大小 {square_size}mm")
    
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def calibrate(self, image_files: List[str], 
                  robot_poses: np.ndarray = None) -> Tuple[bool, str]:
        """
        执行完整的相机标定流程
        
        Args:
            image_files: 图片文件路径列表
            robot_poses: 机器人位姿数据
            
        Returns:
            (是否成功, 消息)
        """
        self._log("=" * 50)
        self._log("开始相机标定")
        self._log("=" * 50)
        
        self.image_files = image_files
        
        if len(image_files) < 9:
            msg = f"图片数量不足，至少需要9张，当前只有 {len(image_files)} 张"
            self._log(msg, 'error')
            return False, msg
        
        # 步骤1: 角点检测
        objpoints, imgpoints, self.valid_indices = self.corner_detector.detect_batch(image_files)
        
        if len(objpoints) < 9:
            msg = f"成功检测角点的图片数量不足，至少需要9张，当前只有 {len(objpoints)} 张"
            self._log(msg, 'error')
            return False, msg
        
        # 步骤2: 获取图像尺寸（支持中文路径）
        img = _imread_unicode(image_files[self.valid_indices[0]])
        if img is None:
            msg = f"无法读取图片: {image_files[self.valid_indices[0]]}"
            self._log(msg, 'error')
            return False, msg
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        self.image_size = gray.shape[::-1]
        
        self._log(f"图像尺寸: {self.image_size[0]}x{self.image_size[1]}")
        
        # 步骤3: 内参计算
        self.intrinsic_calibrator = IntrinsicCalibrator(self.image_size, self.logger)
        success, msg, rvecs, tvecs = self.intrinsic_calibrator.calibrate(objpoints, imgpoints)
        
        if not success:
            return False, msg
        
        # 步骤4: 外参设置
        self.extrinsic_calibrator.set_extrinsics(rvecs, tvecs)
        
        # 步骤5: 误差分析
        camera_matrix = self.intrinsic_calibrator.get_camera_matrix()
        dist_coeffs = self.intrinsic_calibrator.get_dist_coeffs()
        
        self.error_analyzer.calculate_reprojection_error(
            objpoints, imgpoints, rvecs, tvecs, camera_matrix, dist_coeffs
        )
        
        # 步骤6: 验证结果
        valid, msg = self.error_analyzer.validate_calibration(camera_matrix)
        if not valid:
            self._log(f"标定验证警告: {msg}", 'warning')
        
        self._log("标定完成！")
        return True, "标定成功"
    
    def get_results(self) -> dict:
        """
        获取完整的标定结果
        
        Returns:
            包含所有标定结果的字典
        """
        if self.intrinsic_calibrator is None:
            return None
        
        intrinsics = self.intrinsic_calibrator.get_intrinsics_dict()
        
        return {
            'camera_matrix': intrinsics['camera_matrix'] if intrinsics else None,
            'dist_coeffs': intrinsics['dist_coeffs'] if intrinsics else None,
            'fx': intrinsics['fx'] if intrinsics else None,
            'fy': intrinsics['fy'] if intrinsics else None,
            'cx': intrinsics['cx'] if intrinsics else None,
            'cy': intrinsics['cy'] if intrinsics else None,
            'rvecs': self.extrinsic_calibrator.rvecs,
            'tvecs': self.extrinsic_calibrator.tvecs,
            'rotation_matrices': self.extrinsic_calibrator.rotation_matrices,
            'reprojection_error': self.error_analyzer.get_reprojection_error(),
            'image_size': self.image_size
        }
    
    def get_valid_image_files(self) -> List[str]:
        """获取成功检测角点的图片文件列表"""
        return [self.image_files[i] for i in self.valid_indices]
    
    def get_camera_matrix(self) -> Optional[np.ndarray]:
        """获取相机内参矩阵"""
        if self.intrinsic_calibrator is None:
            return None
        return self.intrinsic_calibrator.get_camera_matrix()
    
    def get_distortion_coeffs(self) -> Optional[np.ndarray]:
        """获取畸变系数"""
        if self.intrinsic_calibrator is None:
            return None
        return self.intrinsic_calibrator.get_dist_coeffs()
    
    def get_reprojection_error(self) -> Optional[float]:
        """获取重投影误差"""
        return self.error_analyzer.get_reprojection_error()
    
    def get_rotation_matrices(self) -> Optional[List[np.ndarray]]:
        """获取所有旋转矩阵"""
        return self.extrinsic_calibrator.rotation_matrices
    
    def get_translation_vectors(self) -> Optional[List[np.ndarray]]:
        """获取所有平移向量"""
        return self.extrinsic_calibrator.tvecs
    
    def get_error_statistics(self) -> Optional[dict]:
        """获取误差统计信息"""
        return self.error_analyzer.get_error_statistics()
