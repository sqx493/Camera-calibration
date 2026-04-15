"""
主窗口模块
提供图形化用户界面
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
from pathlib import Path
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class MainWindow:
    """主窗口类"""
    
    def __init__(self):
        """初始化主窗口"""
        # 延迟导入大型库以加快启动速度
        from camera_calibration.utils.logger import Logger
        from camera_calibration.utils.file_handler import FileHandler
        from camera_calibration.config.settings import Settings
        
        # 创建主窗口（先显示窗口再初始化其他组件）
        self.root = tk.Tk()
        self.root.title("相机内参标定工具")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        # 立即显示窗口，提高感知启动速度
        self.root.update()
        
        # 初始化组件
        self.settings = Settings()
        self.logger = Logger()
        self.file_handler = FileHandler(self.logger)
        self.calibrator = None
        
        # 数据存储
        self.image_files = []
        
        # 设置GUI样式
        self._setup_styles()
        
        # 创建界面
        self._create_widgets()
        
        # 设置日志回调
        self.logger.set_gui_callback(self._on_log_message)
        
        # 加载默认路径
        self._load_default_paths()
        
        self.logger.section("程序启动")
        self.logger.info("相机标定工具已启动")
    
    def _setup_styles(self):
        """设置界面样式 - 橙白配色"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # 橙白配色方案
        self.bg_color = '#ffffff'           # 纯白背景
        self.card_bg = '#FFF5F0'            # 淡橙卡片背景
        self.primary_color = '#FF6600'      # 主橙色 (255,102,0)
        self.accent_color = '#FF7700'       # 强调橙
        self.light_orange = '#FFEFE6'       # 浅橙背景
        self.border_color = '#FFCCB3'       # 边框橙
        self.text_color = '#212121'         # 主文字色
        self.text_secondary = '#666666'     # 次要文字
        self.success_color = '#2E7D32'      # 成功绿
        self.warning_color = '#FF9800'      # 警告橙
        self.error_color = '#C62828'        # 错误红
        
        # 配置ttk样式
        # 标签样式
        self.style.configure('Title.TLabel', 
                            font=('Microsoft YaHei', 18, 'bold'),
                            foreground=self.primary_color,
                            background=self.bg_color)
        self.style.configure('Subtitle.TLabel',
                            font=('Microsoft YaHei', 10),
                            foreground=self.text_secondary,
                            background=self.bg_color)
        self.style.configure('Header.TLabel', 
                            font=('Microsoft YaHei', 11, 'bold'),
                            foreground=self.text_color,
                            background=self.bg_color)
        self.style.configure('Info.TLabel', 
                            font=('Microsoft YaHei', 9),
                            foreground=self.text_color,
                            background=self.bg_color)
        
        # 按钮样式 - 橙色主题
        self.style.configure('Accent.TButton', 
                            font=('Microsoft YaHei', 10, 'bold'),
                            foreground='white',
                            background=self.accent_color)
        self.style.map('Accent.TButton',
                      background=[('active', '#E55A00'), ('pressed', '#CC4D00')])
        
        self.style.configure('Secondary.TButton',
                            font=('Microsoft YaHei', 9),
                            foreground=self.text_color,
                            background=self.light_orange)
        
        # 框架样式
        self.style.configure('Card.TFrame', 
                            background=self.card_bg,
                            relief='flat')
        
        # 标签框架样式
        self.style.configure('Orange.TLabelframe', 
                            background=self.bg_color,
                            foreground=self.primary_color,
                            font=('Microsoft YaHei', 10, 'bold'),
                            borderwidth=2)
        self.style.configure('Orange.TLabelframe.Label',
                            background=self.bg_color,
                            foreground=self.primary_color,
                            font=('Microsoft YaHei', 10, 'bold'))
        
        # 输入框样式
        self.style.configure('Orange.TEntry',
                            fieldbackground='white',
                            foreground=self.text_color,
                            borderwidth=1)
        
        # Notebook样式
        self.style.configure('Orange.TNotebook', 
                            background=self.bg_color,
                            tabmargins=[2, 5, 2, 0])
        self.style.configure('Orange.TNotebook.Tab',
                            font=('Microsoft YaHei', 10),
                            padding=[15, 5],
                            background=self.light_orange,
                            foreground=self.text_color)
        self.style.map('Orange.TNotebook.Tab',
                      background=[('selected', self.bg_color), ('active', '#FFD9C2')],
                      foreground=[('selected', self.primary_color)])
        
        # 进度条样式
        self.style.configure('Orange.Horizontal.TProgressbar',
                            background=self.accent_color,
                            troughcolor=self.light_orange,
                            borderwidth=0)
    
    def _create_widgets(self):
        """创建界面组件"""
        # 主容器
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 标题区域 - 橙白效果，加入logo
        title_frame = tk.Frame(main_container, bg=self.bg_color)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        title_frame.grid_columnconfigure(0, weight=0)
        title_frame.grid_columnconfigure(1, weight=0)
        title_frame.grid_columnconfigure(2, weight=1)
        
        # 加载并显示logo
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'logo.png')
        if os.path.exists(logo_path):
            try:
                logo_img = tk.PhotoImage(file=logo_path)
                # 按比例缩小logo（高度约50px）
                logo_img = logo_img.subsample(4, 4)
                self.logo_image = logo_img  # 保持引用
                logo_label = tk.Label(title_frame, image=logo_img, bg=self.bg_color)
                logo_label.grid(row=0, column=0, sticky='w')
            except Exception:
                pass
        
        title_label = tk.Label(title_frame, 
                              text="相机内参标定工具", 
                              font=('Microsoft YaHei', 20, 'bold'),
                              fg=self.primary_color,
                              bg=self.bg_color)
        title_label.grid(row=0, column=1, sticky='w', padx=(180, 0))
        

        
        # 分隔线
        separator = tk.Frame(main_container, height=2, bg=self.border_color)
        separator.pack(fill=tk.X, pady=(0, 15))
        
        # 创建Notebook（选项卡）- 使用橙白样式
        self.notebook = ttk.Notebook(main_container, style='Orange.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 标定页面 - 白色背景
        self.calibration_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.calibration_frame, text="  标定  ")
        self._create_calibration_tab()
        
        # 设置页面 - 白色背景
        self.settings_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.settings_frame, text="  设置  ")
        self._create_settings_tab()
        
        # 日志页面 - 白色背景
        self.log_frame = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(self.log_frame, text="  日志  ")
        self._create_log_tab()
        
        # 状态栏 - 橙色背景
        self.status_bar = tk.Label(main_container, text="就绪", 
                                  anchor=tk.W, 
                                  font=('Microsoft YaHei', 9),
                                  bg=self.primary_color,
                                  fg='white',
                                  padx=10, pady=5)
        self.status_bar.pack(fill=tk.X, pady=(15, 0))
    
    def _create_calibration_tab(self):
        """创建标定选项卡"""
        frame = self.calibration_frame
        frame.config(bg=self.bg_color)
        
        # 创建画布和滚动条
        canvas = tk.Canvas(frame, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.bg_color)
        
        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=860)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定鼠标滚轮事件 - 只在鼠标在canvas上时响应
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"
        
        def on_mousewheel_linux_up(event):
            canvas.yview_scroll(-3, "units")
            return "break"
        
        def on_mousewheel_linux_down(event):
            canvas.yview_scroll(3, "units")
            return "break"
        
        # 绑定到canvas和scroll_frame
        for widget in [canvas, scroll_frame]:
            widget.bind("<MouseWheel>", on_mousewheel)
            widget.bind("<Button-4>", on_mousewheel_linux_up)
            widget.bind("<Button-5>", on_mousewheel_linux_down)
        
        # 为scroll_frame内所有子控件绑定滚轮事件
        def bind_all_children(parent):
            for child in parent.winfo_children():
                child.bind("<MouseWheel>", on_mousewheel)
                child.bind("<Button-4>", on_mousewheel_linux_up)
                child.bind("<Button-5>", on_mousewheel_linux_down)
                bind_all_children(child)
        
        # 延迟绑定子控件（等待界面创建完成）
        def delayed_bind():
            bind_all_children(scroll_frame)
        
        frame.after(100, delayed_bind)
        
        # 输入区域 - 蓝色边框标签框架
        input_frame = tk.LabelFrame(scroll_frame, text=" 输入数据 ", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg=self.primary_color,
                                   bg=self.bg_color,
                                   bd=2, relief='solid',
                                   highlightbackground=self.border_color)
        input_frame.pack(fill=tk.X, padx=15, pady=15, ipadx=5, ipady=5)
        
        # 图片文件夹选择
        img_row = tk.Frame(input_frame, bg=self.bg_color)
        img_row.pack(fill=tk.X, pady=8)
        
        tk.Label(img_row, text="📁 图片文件夹:", width=12, 
                font=('Microsoft YaHei', 10),
                fg=self.text_color, bg=self.bg_color).pack(side=tk.LEFT)
        self.img_folder_var = tk.StringVar()
        self.img_entry = tk.Entry(img_row, textvariable=self.img_folder_var,
                                 font=('Microsoft YaHei', 9),
                                 relief='solid', bd=1,
                                 highlightcolor=self.accent_color,
                                 highlightthickness=1)
        self.img_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        tk.Button(img_row, text="浏览...", command=self._browse_image_folder,
                 font=('Microsoft YaHei', 9),
                 bg=self.light_orange, fg=self.text_color,
                 activebackground=self.border_color,
                 relief='flat', padx=10).pack(side=tk.LEFT)
        tk.Button(img_row, text="加载", command=self._load_images,
                 font=('Microsoft YaHei', 9, 'bold'),
                 bg=self.accent_color, fg='white',
                 activebackground=self.primary_color,
                 relief='flat', padx=15).pack(side=tk.LEFT, padx=(8, 0))
        
        # 数据信息 - 卡片式设计
        info_frame = tk.Frame(input_frame, bg=self.card_bg, bd=1, relief='solid')
        info_frame.pack(fill=tk.X, pady=15, padx=5)
        
        # 添加内边距
        inner_pad = tk.Frame(info_frame, bg=self.card_bg)
        inner_pad.pack(fill=tk.X, padx=15, pady=12)
        
        self.img_count_label = tk.Label(inner_pad, text="📷 图片数量: 0", 
                                       font=('Microsoft YaHei', 10, 'bold'),
                                       fg=self.text_color, bg=self.card_bg)
        self.img_count_label.pack(side=tk.LEFT, padx=25)
        
        self.validation_label = tk.Label(inner_pad, text="⏳ 状态: 待加载数据",
                                        font=('Microsoft YaHei', 10, 'bold'),
                                        fg=self.text_secondary, bg=self.card_bg)
        self.validation_label.pack(side=tk.LEFT, padx=25)
        
        # 参数设置 - 蓝色主题
        param_frame = tk.LabelFrame(scroll_frame, text=" 棋盘格参数 ", 
                                   font=('Microsoft YaHei', 10, 'bold'),
                                   fg=self.primary_color,
                                   bg=self.bg_color,
                                   bd=2, relief='solid')
        param_frame.pack(fill=tk.X, padx=15, pady=10, ipadx=5, ipady=5)
        
        # 参数输入 - 使用网格布局
        param_grid = tk.Frame(param_frame, bg=self.bg_color)
        param_grid.pack(fill=tk.X, padx=10, pady=10)
        
        # 宽度
        tk.Label(param_grid, text="宽度 (角点数):", 
                font=('Microsoft YaHei', 10),
                fg=self.text_color, bg=self.bg_color).grid(row=0, column=0, sticky=tk.W, padx=10, pady=8)
        self.width_var = tk.IntVar(value=8)
        tk.Spinbox(param_grid, from_=3, to=20, textvariable=self.width_var, width=12,
                  font=('Microsoft YaHei', 10), relief='solid', bd=1).grid(row=0, column=1, padx=10, pady=8)
        
        # 高度
        tk.Label(param_grid, text="高度 (角点数):", 
                font=('Microsoft YaHei', 10),
                fg=self.text_color, bg=self.bg_color).grid(row=0, column=2, sticky=tk.W, padx=10, pady=8)
        self.height_var = tk.IntVar(value=11)
        tk.Spinbox(param_grid, from_=3, to=20, textvariable=self.height_var, width=12,
                  font=('Microsoft YaHei', 10), relief='solid', bd=1).grid(row=0, column=3, padx=10, pady=8)
        
        # 方格大小
        tk.Label(param_grid, text="方格大小 (mm):", 
                font=('Microsoft YaHei', 10),
                fg=self.text_color, bg=self.bg_color).grid(row=0, column=4, sticky=tk.W, padx=10, pady=8)
        self.square_size_var = tk.DoubleVar(value=6.0)
        tk.Entry(param_grid, textvariable=self.square_size_var, width=12,
                font=('Microsoft YaHei', 10), relief='solid', bd=1).grid(row=0, column=5, padx=10, pady=8)
        
        # 操作按钮 - 蓝色主题大按钮
        btn_frame = tk.Frame(scroll_frame, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, padx=15, pady=20)
        
        self.calibrate_btn = tk.Button(btn_frame, text="▶ 开始标定", 
                                      command=self._start_calibration,
                                      font=('Microsoft YaHei', 12, 'bold'),
                                      bg=self.accent_color, fg='white',
                                      activebackground=self.primary_color,
                                      activeforeground='white',
                                      relief='flat', padx=30, pady=10,
                                      cursor='hand2')
        self.calibrate_btn.pack(side=tk.LEFT, padx=8)
        
        tk.Button(btn_frame, text="🔄 重置", command=self._reset,
                 font=('Microsoft YaHei', 11),
                 bg=self.light_orange, fg=self.text_color,
                 activebackground=self.border_color,
                 relief='flat', padx=25, pady=10,
                 cursor='hand2').pack(side=tk.LEFT, padx=8)
        
        # 进度条 - 蓝色样式
        self.progress = ttk.Progressbar(scroll_frame, mode='indeterminate',
                                       style='Orange.Horizontal.TProgressbar')
        
        # 结果显示区域 - 代码风格显示
        result_frame = tk.LabelFrame(scroll_frame, text=" 标定结果 ", 
                                    font=('Microsoft YaHei', 10, 'bold'),
                                    fg=self.primary_color,
                                    bg=self.bg_color,
                                    bd=2, relief='solid')
        result_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD,
                                                      font=('Consolas', 10),
                                                      bg='#FAFAFA',
                                                      fg=self.text_color,
                                                      padx=10, pady=10,
                                                      relief='flat')
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.result_text.insert(tk.END, "标定结果将显示在这里...\n\n")
        self.result_text.insert(tk.END, "使用说明:\n")
        self.result_text.insert(tk.END, "1. 选择图片文件夹，点击加载\n")
        self.result_text.insert(tk.END, "2. 确认棋盘格参数设置正确\n")
        self.result_text.insert(tk.END, "3. 点击\"开始标定\"执行计算\n")
        self.result_text.config(state=tk.DISABLED)
        
        # 为结果框绑定鼠标滚轮事件
        def on_result_mousewheel(event):
            # 直接让Text控件处理滚轮事件
            self.result_text.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"  # 阻止事件冒泡到父级
        
        def on_result_mousewheel_linux_up(event):
            self.result_text.yview_scroll(-3, "units")
            return "break"
        
        def on_result_mousewheel_linux_down(event):
            self.result_text.yview_scroll(3, "units")
            return "break"
        
        # 绑定到结果框及其所有子控件
        for widget in [self.result_text, result_frame]:
            widget.bind("<MouseWheel>", on_result_mousewheel)
            widget.bind("<Button-4>", on_result_mousewheel_linux_up)
            widget.bind("<Button-5>", on_result_mousewheel_linux_down)
    
    def _create_settings_tab(self):
        """创建设置选项卡"""
        frame = self.settings_frame
        frame.config(bg=self.bg_color)
        
        # 创建画布和滚动条
        canvas = tk.Canvas(frame, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.bg_color)
        
        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=860)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定鼠标滚轮事件
        def on_mousewheel_settings(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel_settings)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
        
        # 默认路径设置
        path_frame = tk.LabelFrame(scroll_frame, text=" 默认路径设置 ", 
                                  font=('Microsoft YaHei', 11, 'bold'),
                                  fg=self.primary_color,
                                  bg=self.bg_color,
                                  bd=2, relief='solid')
        path_frame.pack(fill=tk.X, padx=20, pady=20, ipadx=5, ipady=5)
        
        # 默认输入图片文件夹
        row1 = tk.Frame(path_frame, bg=self.bg_color)
        row1.pack(fill=tk.X, pady=10)
        tk.Label(row1, text="📁 默认图片文件夹:", width=16,
                font=('Microsoft YaHei', 10),
                fg=self.text_color, bg=self.bg_color).pack(side=tk.LEFT)
        self.default_img_var = tk.StringVar()
        tk.Entry(row1, textvariable=self.default_img_var,
                font=('Microsoft YaHei', 9),
                relief='solid', bd=1, highlightcolor=self.accent_color).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        tk.Button(row1, text="浏览...", command=self._set_default_img_folder,
                 font=('Microsoft YaHei', 9),
                 bg=self.light_orange, fg=self.text_color,
                 relief='flat', padx=12).pack(side=tk.LEFT)
        
        # 默认输出文件夹
        row3 = tk.Frame(path_frame, bg=self.bg_color)
        row3.pack(fill=tk.X, pady=10)
        tk.Label(row3, text="📂 默认输出文件夹:", width=16,
                font=('Microsoft YaHei', 10),
                fg=self.text_color, bg=self.bg_color).pack(side=tk.LEFT)
        self.default_output_var = tk.StringVar()
        tk.Entry(row3, textvariable=self.default_output_var,
                font=('Microsoft YaHei', 9),
                relief='solid', bd=1, highlightcolor=self.accent_color).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        tk.Button(row3, text="浏览...", command=self._set_default_output_folder,
                 font=('Microsoft YaHei', 9),
                 bg=self.light_orange, fg=self.text_color,
                 relief='flat', padx=12).pack(side=tk.LEFT)
        
        # 保存按钮
        tk.Button(path_frame, text="💾 保存设置", command=self._save_settings,
                 font=('Microsoft YaHei', 11, 'bold'),
                 bg=self.accent_color, fg='white',
                 activebackground=self.primary_color,
                 relief='flat', padx=30, pady=8).pack(pady=20)
    
    def _create_log_tab(self):
        """创建日志选项卡"""
        frame = self.log_frame
        frame.config(bg=self.bg_color)
        
        # 日志标题
        log_header = tk.Frame(frame, bg=self.bg_color)
        log_header.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(log_header, text="📋 执行日志", 
                font=('Microsoft YaHei', 12, 'bold'),
                fg=self.primary_color, bg=self.bg_color).pack(side=tk.LEFT)
        
        # 按钮栏
        btn_frame = tk.Frame(log_header, bg=self.bg_color)
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(btn_frame, text="🔄 刷新", command=self._refresh_log,
                 font=('Microsoft YaHei', 9),
                 bg=self.light_orange, fg=self.text_color,
                 relief='flat', padx=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="🗑️ 清空", command=self._clear_log,
                 font=('Microsoft YaHei', 9),
                 bg=self.light_orange, fg=self.text_color,
                 relief='flat', padx=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="📂 打开日志文件", command=self._open_log_file,
                 font=('Microsoft YaHei', 9),
                 bg=self.accent_color, fg='white',
                 relief='flat', padx=12).pack(side=tk.LEFT, padx=5)
        
        # 日志文本框 - 代码风格
        self.log_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD,
                                                   font=('Consolas', 9),
                                                   bg='#1E1E1E',
                                                   fg='#D4D4D4',
                                                   insertbackground='white',
                                                   padx=10, pady=10)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
    
    def _load_default_paths(self):
        """加载默认路径"""
        self.img_folder_var.set(self.settings.get_image_folder())
        
        self.default_img_var.set(self.settings.get_image_folder())
        self.default_output_var.set(self.settings.get_output_folder())
    
    # ========== 事件处理 ==========
    
    def _browse_image_folder(self):
        """浏览图片文件夹"""
        folder = filedialog.askdirectory(initialdir=self.img_folder_var.get() or 'C:/')
        if folder:
            self.img_folder_var.set(folder)
            self._load_images()
    
    def _load_images(self):
        """加载图片"""
        folder = self.img_folder_var.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("错误", "请选择有效的图片文件夹")
            return
        
        self.image_files = self.file_handler.get_image_files(folder)
        self.img_count_label.config(text=f"图片数量: {len(self.image_files)}")
        self._validate_data()
        
        if self.image_files:
            self.logger.info(f"已加载 {len(self.image_files)} 张图片")
        else:
            messagebox.showwarning("警告", "未找到有效的图片文件")
    
    def _validate_data(self):
        """验证数据"""
        if not self.image_files:
            self.validation_label.config(text="⏳ 状态: 待加载数据", fg=self.text_secondary)
            return
        
        valid, msg = self.file_handler.validate_input_data(self.image_files)
        if valid:
            self.validation_label.config(text="✓ 状态: 数据有效", fg=self.success_color)
        else:
            self.validation_label.config(text=f"✗ 状态: {msg}", fg=self.error_color)
    
    def _start_calibration(self):
        """开始标定"""
        # 验证数据
        if not self.image_files:
            messagebox.showerror("错误", "请先加载图片数据")
            return
        
        valid, msg = self.file_handler.validate_input_data(self.image_files)
        if not valid:
            messagebox.showerror("错误", msg)
            return
        
        # 在后台线程中执行标定
        thread = threading.Thread(target=self._run_calibration)
        thread.daemon = True
        thread.start()
    
    def _run_calibration(self):
        """执行标定（在后台线程中）"""
        try:
            # 延迟导入CameraCalibrator
            from camera_calibration.core.calibrator import CameraCalibrator
            
            # 更新UI状态
            self.root.after(0, self._set_calibrating_state, True)
            
            # 创建标定器
            chessboard_size = (self.width_var.get(), self.height_var.get())
            square_size = self.square_size_var.get()
            
            self.calibrator = CameraCalibrator(chessboard_size, square_size, self.logger)
            
            # 执行标定
            success, msg = self.calibrator.calibrate(self.image_files)
            
            if success:
                # 更新结果显示
                self.root.after(0, self._update_result_display)
                # 自动保存结果
                self.root.after(0, self._auto_save_results)
                self.root.after(0, lambda: messagebox.showinfo("成功", "标定完成！结果已自动保存到默认目录。"))
            else:
                self.root.after(0, lambda: messagebox.showerror("错误", msg))
                
        except Exception as e:
            self.logger.error(f"标定过程出错: {e}")
            self.root.after(0, lambda: messagebox.showerror("错误", f"标定失败: {e}"))
        finally:
            self.root.after(0, self._set_calibrating_state, False)
    
    def _set_calibrating_state(self, is_calibrating):
        """设置标定状态"""
        if is_calibrating:
            self.calibrate_btn.config(state=tk.DISABLED, text="⏳ 标定中...")
            self.progress.pack(fill=tk.X, padx=10, pady=5, before=self.result_text.master)
            self.progress.start()
            self.status_bar.config(text="正在标定...")
        else:
            self.calibrate_btn.config(state=tk.NORMAL, text="▶ 开始标定")
            self.progress.stop()
            self.progress.pack_forget()
            self.status_bar.config(text="标定完成")
    
    def _update_result_display(self):
        """更新结果显示"""
        if not self.calibrator:
            return
        
        results = self.calibrator.get_results()
        
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        # 格式化输出
        output = []
        output.append("=" * 50)
        output.append("标定成功！")
        output.append("=" * 50)
        output.append("")
        
        # 相机内参
        cm = results['camera_matrix']
        output.append("【相机内参矩阵】")
        for row in cm:
            output.append(f"  [{row[0]:12.4f}  {row[1]:12.4f}  {row[2]:12.4f}]")
        output.append("")
        output.append(f"焦距: fx={cm[0,0]:.4f}, fy={cm[1,1]:.4f}")
        output.append(f"主点: cx={cm[0,2]:.4f}, cy={cm[1,2]:.4f}")
        output.append("")
        
        # 畸变系数
        dc = results['dist_coeffs'].flatten()
        output.append("【畸变系数】")
        dist_names = ['k1', 'k2', 'p1', 'p2', 'k3']
        for name, val in zip(dist_names, dc[:5]):
            output.append(f"  {name} = {val:.8f}")
        output.append("")
        
        # 重投影误差
        output.append(f"【重投影误差】: {results['reprojection_error']:.6f} pixels")
        
        self.result_text.insert(tk.END, "\n".join(output))
        self.result_text.config(state=tk.DISABLED)
    
    def _auto_save_results(self):
        """自动保存标定结果到默认目录"""
        if not self.calibrator:
            return
        
        # 生成文件名: result + 时间戳
        file_path = os.path.join(
            self.settings.get_output_folder(),
            f"result{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        # 确保输出目录存在
        os.makedirs(self.settings.get_output_folder(), exist_ok=True)
        
        # 保存结果
        results = self.calibrator.get_results()
        success = self.file_handler.save_results(
            file_path,
            results['camera_matrix'],
            results['dist_coeffs'],
            results['reprojection_error']
        )
        
        if success:
            self.logger.info(f"标定结果已自动保存: {file_path}")
            # 在结果显示框底部添加保存信息
            self.result_text.config(state=tk.NORMAL)
            self.result_text.insert(tk.END, f"\n\n{'='*50}\n")
            self.result_text.insert(tk.END, f"结果已自动保存至: {file_path}\n")
            self.result_text.config(state=tk.DISABLED)
        else:
            self.logger.error("自动保存结果失败")
    
    def _reset(self):
        """重置"""
        self.image_files = []
        self.calibrator = None
        
        self.img_folder_var.set(self.settings.get_image_folder())
        
        self.img_count_label.config(text="图片数量: 0")
        self.validation_label.config(text="状态: 待加载数据", foreground='gray')
        
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "标定结果将显示在这里...\n\n")
        self.result_text.insert(tk.END, "使用说明:\n")
        self.result_text.insert(tk.END, "1. 选择图片文件夹\n")
        self.result_text.insert(tk.END, "2. 确认棋盘格参数设置正确\n")
        self.result_text.insert(tk.END, "3. 点击\"开始标定\"执行计算\n")
        self.result_text.config(state=tk.DISABLED)
        
        self.logger.info("已重置所有数据")
    
    def _set_default_img_folder(self):
        """设置默认图片文件夹"""
        folder = filedialog.askdirectory()
        if folder:
            self.default_img_var.set(folder)
    
    def _set_default_output_folder(self):
        """设置默认输出文件夹"""
        folder = filedialog.askdirectory()
        if folder:
            self.default_output_var.set(folder)
    
    def _save_settings(self):
        """保存设置"""
        self.settings.set_image_folder(self.default_img_var.get())
        self.settings.set_output_folder(self.default_output_var.get())
        
        if self.settings.save():
            messagebox.showinfo("成功", "设置已保存")
            self.logger.info("设置已保存")
        else:
            messagebox.showerror("错误", "保存设置失败")
    
    def _on_log_message(self, level, message):
        """日志消息回调"""
        # 在UI中显示日志
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        # 根据级别设置颜色
        color_map = {
            'debug': 'gray',
            'info': 'black',
            'warning': self.warning_color,
            'error': self.error_color,
            'critical': self.error_color
        }
        color = color_map.get(level, 'black')
        
        log_line = f"[{timestamp}] [{level.upper()}] {message}\n"
        
        # 在主线程中更新UI
        def update():
            self.log_text.insert(tk.END, log_line)
            self.log_text.see(tk.END)
        
        self.root.after(0, update)
    
    def _refresh_log(self):
        """刷新日志显示"""
        # 重新读取日志文件
        log_file = self.logger.get_log_file()
        if log_file and os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.log_text.delete(1.0, tk.END)
                self.log_text.insert(tk.END, content)
                self.log_text.see(tk.END)
            except Exception as e:
                self.log_text.insert(tk.END, f"读取日志文件失败: {e}\n")
    
    def _clear_log(self):
        """清空日志显示"""
        self.log_text.delete(1.0, tk.END)
    
    def _open_log_file(self):
        """打开日志文件所在文件夹"""
        log_file = self.logger.get_log_file()
        if log_file and os.path.exists(log_file):
            import subprocess
            subprocess.run(['explorer', '/select,', os.path.normpath(log_file)])
        else:
            messagebox.showwarning("警告", "日志文件不存在")
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()


def main():
    """主函数"""
    app = MainWindow()
    app.run()


if __name__ == '__main__':
    main()
