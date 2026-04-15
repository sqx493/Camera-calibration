"""
文件处理模块
处理图片和坐标文件的读取
"""

import os
import re
from pathlib import Path
from typing import List, Tuple, Optional
import numpy as np


class FileHandler:
    """文件处理类"""
    
    # 支持的图片格式
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.webp'}
    
    def __init__(self, logger=None):
        """
        初始化文件处理器
        
        Args:
            logger: 日志记录器实例
        """
        self.logger = logger
    
    def _log(self, message, level='info'):
        """记录日志"""
        if self.logger:
            getattr(self.logger, level)(message)
    
    def get_image_files(self, folder_path: str, extensions: List[str] = None) -> List[str]:
        """
        获取文件夹中的图片文件，只读取p加序号命名的图片，按编号排序
        
        Args:
            folder_path: 图片文件夹路径
            extensions: 指定的图片格式列表，None则使用所有支持的格式
            
        Returns:
            按图片编号排序的图片文件路径列表
        """
        self._log(f"开始扫描图片文件夹: {folder_path}")
        
        if not os.path.exists(folder_path):
            self._log(f"文件夹不存在: {folder_path}", 'error')
            return []
        
        # 确定要搜索的扩展名
        if extensions is None:
            extensions = self.IMAGE_EXTENSIONS
        else:
            extensions = set(ext.lower() if ext.startswith('.') else f'.{ext.lower()}' 
                           for ext in extensions)
        
        self._log(f"支持的图片格式: {extensions}")
        
        # 收集符合 p+序号 命名的图片文件
        image_files = []
        pattern = re.compile(r'^p(\d+)', re.IGNORECASE)
        for filename in os.listdir(folder_path):
            file_path = os.path.join(folder_path, filename)
            if os.path.isfile(file_path):
                ext = os.path.splitext(filename)[1].lower()
                name_without_ext = os.path.splitext(filename)[0]
                if ext in extensions:
                    match = pattern.match(name_without_ext)
                    if match:
                        index = int(match.group(1))
                        image_files.append((file_path, index))
                    else:
                        self._log(f"跳过不符合命名规则的文件: {filename}", 'debug')
        
        # 按图片编号从小到大排序
        image_files.sort(key=lambda x: x[1])
        sorted_files = [f[0] for f in image_files]
        
        self._log(f"找到 {len(sorted_files)} 张图片")
        for i, f in enumerate(sorted_files[:5], 1):  # 只显示前5个
            self._log(f"  [{i}] {os.path.basename(f)}")
        if len(sorted_files) > 5:
            self._log(f"  ... 还有 {len(sorted_files) - 5} 张图片")
        
        return sorted_files
    
    def read_robot_coordinates(self, file_path: str) -> Optional[np.ndarray]:
        """
        读取机器人坐标文件
        
        Args:
            file_path: 坐标文件路径
            
        Returns:
            Nx6 的numpy数组，每行包含 [tx, ty, tz, rx, ry, rz,]
            失败返回 None
        """
        self._log(f"开始读取坐标文件: {file_path}")
        
        if not os.path.exists(file_path):
            self._log(f"坐标文件不存在: {file_path}", 'error')
            return None
        
        coordinates = []
        line_num = 0
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line_num += 1
                    line = line.strip()
                    
                    # 跳过空行
                    if not line:
                        continue
                    
                    # 解析数值
                    values = [v.strip() for v in line.split(',') if v.strip()]
                    
                    if len(values) != 6:
                        self._log(f"第 {line_num} 行格式错误，期望6个数值，实际有 {len(values)} 个", 'warning')
                        continue
                    
                    try:
                        coords = [float(v) for v in values]
                        coordinates.append(coords)
                    except ValueError as e:
                        self._log(f"第 {line_num} 行数值解析失败: {e}", 'warning')
            
            if not coordinates:
                self._log("坐标文件为空或没有有效数据", 'error')
                return None
            
            result = np.array(coordinates, dtype=np.float32)
            self._log(f"成功读取 {len(coordinates)} 组坐标数据")
            self._log(f"坐标数据范围: rx={result[:,0].min():.2f}~{result[:,0].max():.2f}, "
                     f"ry={result[:,1].min():.2f}~{result[:,1].max():.2f}, "
                     f"rz={result[:,2].min():.2f}~{result[:,2].max():.2f}")
            
            return result
            
        except Exception as e:
            self._log(f"读取坐标文件失败: {e}", 'error')
            return None
    
    def validate_input_data(self, image_files: List[str], coordinates: np.ndarray = None) -> Tuple[bool, str]:
        """
        验证输入数据是否匹配
        
        Args:
            image_files: 图片文件路径列表
            coordinates: 坐标数组（可选）
            
        Returns:
            (是否有效, 错误信息)
        """
        self._log("验证输入数据...")
        
        if len(image_files) < 9:
            msg = f"图片数量不足，至少需要9张，当前只有 {len(image_files)} 张"
            self._log(msg, 'error')
            return False, msg
        
        if coordinates is not None:
            if len(coordinates) == 0:
                msg = "坐标数据为空"
                self._log(msg, 'error')
                return False, msg
            
            if len(image_files) != len(coordinates):
                msg = f"图片数量 ({len(image_files)}) 与坐标数量 ({len(coordinates)}) 不匹配"
                self._log(msg, 'error')
                return False, msg
            
            self._log(f"验证通过：{len(image_files)} 张图片与 {len(coordinates)} 组坐标匹配")
        else:
            self._log(f"验证通过：{len(image_files)} 张图片")
        return True, "验证通过"
    
    def save_results(self, output_path: str, camera_matrix: np.ndarray, 
                     dist_coeffs: np.ndarray, reprojection_error: float) -> bool:
        """
        保存标定结果到 JSON 文件
        
        Args:
            output_path: 输出文件路径
            camera_matrix: 相机内参矩阵
            dist_coeffs: 畸变系数
            reprojection_error: 重投影误差
            
        Returns:
            是否保存成功
        """
        import json
        
        try:
            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            
            fx, fy = camera_matrix[0, 0], camera_matrix[1, 1]
            cx, cy = camera_matrix[0, 2], camera_matrix[1, 2]
            
            dist_names = ['k1', 'k2', 'p1', 'p2', 'k3', 'k4', 'k5', 'k6']
            dist_coeffs_dict = {}
            for i, (name, val) in enumerate(zip(dist_names, dist_coeffs.flatten())):
                dist_coeffs_dict[name] = float(val)
            
            result = {
                "camera_matrix": camera_matrix.tolist(),
                "focal_length": {
                    "fx": float(fx),
                    "fy": float(fy)
                },
                "principal_point": {
                    "cx": float(cx),
                    "cy": float(cy)
                },
                "distortion_coefficients": dist_coeffs_dict,
                "reprojection_error": float(reprojection_error)
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=4)
            
            self._log(f"标定结果已保存: {output_path}")
            return True
            
        except Exception as e:
            self._log(f"保存结果失败: {e}", 'error')
            return False
