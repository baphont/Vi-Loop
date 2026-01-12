import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
from PIL import Image, ImageTk
import cv2
import moviepy.editor as mp
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.video.io.VideoFileClip import VideoFileClip
import threading
import tempfile
from tkinter import font as tkfont
import sys
import ctypes
from ctypes import wintypes

class VideoCreatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Vi-Loop 影音合成器")
        self.root.geometry("900x700")
        self.root.configure(bg='#000000')
        
        self.audio_file = None
        self.image_files = []
        self.preview_thread = None
        self.stop_preview = False
        
        # 時間軸相關變數
        self.audio_segments = []  # 音訊片段列表 [(start_time, end_time), ...]
        self.audio_duration = 0
        self.timeline_canvas = None
        self.selected_segment = None
        self.playback_position = 0
        
        self.setup_ui()
        
        # 延遲設置深色標題列，確保視窗完全創建
        self.root.after(100, self.set_dark_title_bar)
    
    def set_dark_title_bar(self):
        """設置深色標題列 (Windows 10/11)"""
        if sys.platform == "win32":
            try:
                # 確保視窗已經顯示
                self.root.update()
                
                # Windows API 常數
                DWMWA_USE_IMMERSIVE_DARK_MODE = 20
                DWMWA_MICA_EFFECT = 1029
                
                # 獲取視窗句柄
                hwnd = self.root.winfo_id()
                print(f"視窗句柄: {hwnd}")
                
                if hwnd == 0:
                    print("無法獲取視窗句柄")
                    return
                
                # 設置深色模式
                dwmapi = ctypes.windll.dwmapi
                
                # 嘗試設置深色模式
                result = dwmapi.DwmSetWindowAttribute(
                    hwnd,
                    DWMWA_USE_IMMERSIVE_DARK_MODE,
                    ctypes.byref(ctypes.c_int(1)),  # 1 = 啟用深色模式
                    ctypes.sizeof(ctypes.c_int)
                )
                
                print(f"DWM設置結果: {result}")
                
                # 嘗試啟用 Mica 效果 (Windows 11)
                try:
                    mica_result = dwmapi.DwmSetWindowAttribute(
                        hwnd,
                        DWMWA_MICA_EFFECT,
                        ctypes.byref(ctypes.c_int(1)),
                        ctypes.sizeof(ctypes.c_int)
                    )
                    print(f"Mica效果設置結果: {mica_result}")
                except Exception as e:
                    print(f"Mica效果不支持: {e}")
                    
            except Exception as e:
                print(f"設置深色標題列失敗: {e}")
                # 如果API方法失敗，嘗試替代方案
                self.try_alternative_dark_mode()
    
    def try_alternative_dark_mode(self):
        """嘗試替代的深色模式設置方法"""
        try:
            # 方法1: 使用註冊表設置 (需要管理員權限)
            import winreg
            
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                  r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
                                  0, winreg.KEY_READ) as key:
                    # 檢查系統是否已經是深色模式
                    apps_use_light_theme, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                    system_use_light_theme, _ = winreg.QueryValueEx(key, "SystemUsesLightTheme")
                    
                    print(f"系統主題 - Apps: {apps_use_light_theme}, System: {system_use_light_theme}")
                    
                    if apps_use_light_theme == 0 and system_use_light_theme == 0:
                        print("系統已經是深色模式，標題列應該是深色的")
                    else:
                        print("系統不是深色模式，建議手動設置系統深色主題")
            except:
                print("無法讀取系統主題設置")
                
        except ImportError:
            print("winreg 模組不可用")
        except Exception as e:
            print(f"替代方法失敗: {e}")
    
    def setup_ui(self):
        # 設置深色主題樣式
        self.setup_dark_theme()
        
        # 主框架
        main_frame = tk.Frame(self.root, bg='#000000')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 頂部連結欄
        top_bar = tk.Frame(self.root, bg='#000000', height=25)
        top_bar.pack(fill=tk.X)
        top_bar.pack_propagate(False)
        
        link_label = tk.Label(top_bar, text="https://linktr.ee/tori.kira", 
                            bg='#000000', fg='#FFFFFF', cursor="hand2",
                            font=('Microsoft JhengHei', 9))
        link_label.pack(side=tk.RIGHT, padx=12, pady=2)
        
        # 為連結添加點擊事件
        def open_link(event):
            import webbrowser
            webbrowser.open("https://linktr.ee/tori.kira")
        
        link_label.bind("<Button-1>", open_link)
        
        # 添加底部邊框線
        separator = tk.Frame(self.root, bg='#333333', height=1)
        separator.pack(fill=tk.X)
        
        # 音訊載入區域
        audio_frame = tk.Frame(main_frame, bg='#1a1a1a', relief=tk.RIDGE, bd=1)
        audio_frame.pack(fill=tk.X, pady=(0, 10))
        
        audio_title = tk.Label(audio_frame, text="🎵 音訊檔案", bg='#1a1a1a', fg='#FFFFFF', 
                              font=('Microsoft JhengHei', 12, 'bold'))
        audio_title.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        audio_content = tk.Frame(audio_frame, bg='#1a1a1a')
        audio_content.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.audio_label = tk.Label(audio_content, text="尚未選擇音訊檔案", bg='#1a1a1a', fg='#cccccc',
                                   font=('Microsoft JhengHei', 10))
        self.audio_label.pack(side=tk.LEFT, anchor=tk.W)
        
        audio_btn = tk.Button(audio_content, text="📁 選擇音訊檔案", command=self.load_audio,
                           bg='#333333', fg='#FFFFFF', activebackground='#555555',
                           relief=tk.FLAT, bd=0, padx=15, pady=8,
                           font=('Microsoft JhengHei', 10))
        audio_btn.pack(side=tk.RIGHT, padx=5)
        
        # 圖片載入區域
        image_frame = tk.Frame(main_frame, bg='#1a1a1a', relief=tk.RIDGE, bd=1)
        image_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        image_title = tk.Label(image_frame, text="🖼️ 圖片檔案 (5-8張)", bg='#1a1a1a', fg='#FFFFFF',
                              font=('Microsoft JhengHei', 12, 'bold'))
        image_title.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # 圖片列表框架
        list_container = tk.Frame(image_frame, bg='#1a1a1a')
        list_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # 滾動條框架
        list_frame = tk.Frame(list_container, bg='#1a1a1a')
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 滾動條
        scrollbar = tk.Scrollbar(list_frame, bg='#333333', troughcolor='#1a1a1a',
                               activebackground='#555555', highlightthickness=0)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.image_listbox = tk.Listbox(list_frame, height=6, 
                                       bg='#333333', fg='#FFFFFF',
                                       selectbackground='#4CAF50',
                                       selectforeground='#FFFFFF',
                                       relief=tk.FLAT, bd=0,
                                       font=('Microsoft JhengHei', 10),
                                       yscrollcommand=scrollbar.set)
        self.image_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.image_listbox.yview)
        
        # 按鈕框架
        button_frame = tk.Frame(image_frame, bg='#1a1a1a')
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        add_btn = tk.Button(button_frame, text="➕ 新增圖片", command=self.add_images,
                          bg='#333333', fg='#FFFFFF', activebackground='#555555',
                          relief=tk.FLAT, bd=0, padx=15, pady=8,
                          font=('Microsoft JhengHei', 10))
        add_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        remove_btn = tk.Button(button_frame, text="❌ 清除選中", command=self.remove_selected_image,
                             bg='#333333', fg='#FFFFFF', activebackground='#555555',
                             relief=tk.FLAT, bd=0, padx=15, pady=8,
                             font=('Microsoft JhengHei', 10))
        remove_btn.pack(side=tk.LEFT)
        
        # 設定區域
        settings_frame = tk.Frame(main_frame, bg='#1a1a1a', relief=tk.RIDGE, bd=1)
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        settings_title = tk.Label(settings_frame, text="⚙️ 設定", bg='#1a1a1a', fg='#FFFFFF',
                                font=('Microsoft JhengHei', 12, 'bold'))
        settings_title.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        settings_content = tk.Frame(settings_frame, bg='#1a1a1a')
        settings_content.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Label(settings_content, text="每張圖片顯示時間:", bg='#1a1a1a', fg='#FFFFFF',
                font=('Microsoft JhengHei', 10)).pack(side=tk.LEFT)
        
        self.duration_var = tk.StringVar(value="10")
        duration_entry = tk.Entry(settings_content, textvariable=self.duration_var, width=5,
                                bg='#333333', fg='#FFFFFF', insertbackground='#FFFFFF',
                                relief=tk.FLAT, bd=0, font=('Microsoft JhengHei', 10))
        duration_entry.pack(side=tk.LEFT, padx=(10, 5))
        
        tk.Label(settings_content, text="秒", bg='#1a1a1a', fg='#FFFFFF',
                font=('Microsoft JhengHei', 10)).pack(side=tk.LEFT)
        
        # 控制按鈕區域
        control_frame = tk.Frame(main_frame, bg='#1a1a1a', relief=tk.RIDGE, bd=1)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        control_title = tk.Label(control_frame, text="🎬 控制面板", bg='#1a1a1a', fg='#FFFFFF',
                                font=('Microsoft JhengHei', 12, 'bold'))
        control_title.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        button_container = tk.Frame(control_frame, bg='#1a1a1a')
        button_container.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        preview_btn = tk.Button(button_container, text="👁️ 預覽影片", command=self.preview_video,
                              bg='#4CAF50', fg='#FFFFFF', activebackground='#45a049',
                              relief=tk.FLAT, bd=0, padx=20, pady=10,
                              font=('Microsoft JhengHei', 11, 'bold'))
        preview_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        stop_btn = tk.Button(button_container, text="⏹️ 停止預覽", command=self.stop_preview_func,
                           bg='#f44336', fg='#FFFFFF', activebackground='#da190b',
                           relief=tk.FLAT, bd=0, padx=20, pady=10,
                           font=('Microsoft JhengHei', 11, 'bold'))
        stop_btn.pack(side=tk.LEFT, padx=5)
        
        export_btn = tk.Button(button_container, text="💾 輸出MP4", command=self.export_video,
                             bg='#2196F3', fg='#FFFFFF', activebackground='#0976d2',
                             relief=tk.FLAT, bd=0, padx=20, pady=10,
                             font=('Microsoft JhengHei', 11, 'bold'))
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # 狀態欄
        status_frame = tk.Frame(main_frame, bg='#1a1a1a', relief=tk.RIDGE, bd=1)
        status_frame.pack(fill=tk.X)
        
        self.status_var = tk.StringVar(value="🚀 準備就緒")
        status_bar = tk.Label(status_frame, textvariable=self.status_var, 
                             bg='#1a1a1a', fg='#4CAF50',
                             font=('Microsoft JhengHei', 10),
                             anchor=tk.W, padx=10, pady=5)
        status_bar.pack(fill=tk.X)
        
        # 時間軸編輯區域
        timeline_frame = tk.Frame(main_frame, bg='#1a1a1a', relief=tk.RIDGE, bd=1)
        timeline_frame.pack(fill=tk.X, pady=(10, 0))
        
        timeline_title = tk.Label(timeline_frame, text="🎵 音軌時間軸編輯", bg='#1a1a1a', fg='#FFFFFF',
                                 font=('Microsoft JhengHei', 12, 'bold'))
        timeline_title.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # 時間軸畫布
        timeline_canvas_frame = tk.Frame(timeline_frame, bg='#1a1a1a')
        timeline_canvas_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.timeline_canvas = tk.Canvas(timeline_canvas_frame, height=80, 
                                       bg='#333333', highlightthickness=0)
        self.timeline_canvas.pack(fill=tk.X)
        
        # 時間軸控制按鈕
        timeline_controls = tk.Frame(timeline_frame, bg='#1a1a1a')
        timeline_controls.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # 播放控制
        play_controls = tk.Frame(timeline_controls, bg='#1a1a1a')
        play_controls.pack(side=tk.LEFT)
        
        self.play_btn = tk.Button(play_controls, text="▶️ 播放", command=self.play_audio,
                                bg='#4CAF50', fg='#FFFFFF', activebackground='#45a049',
                                relief=tk.FLAT, bd=0, padx=15, pady=8,
                                font=('Microsoft JhengHei', 9))
        self.play_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.stop_audio_btn = tk.Button(play_controls, text="⏹️ 停止", command=self.stop_audio,
                                       bg='#f44336', fg='#FFFFFF', activebackground='#da190b',
                                       relief=tk.FLAT, bd=0, padx=15, pady=8,
                                       font=('Microsoft JhengHei', 9))
        self.stop_audio_btn.pack(side=tk.LEFT, padx=5)
        
        # 剪輯控制
        edit_controls = tk.Frame(timeline_controls, bg='#1a1a1a')
        edit_controls.pack(side=tk.LEFT, padx=(20, 0))
        
        self.cut_btn = tk.Button(edit_controls, text="✂️ 剪斷", command=self.cut_at_position,
                               bg='#FF9800', fg='#FFFFFF', activebackground='#F57C00',
                               relief=tk.FLAT, bd=0, padx=15, pady=8,
                               font=('Microsoft JhengHei', 9))
        self.cut_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.delete_btn = tk.Button(edit_controls, text="🗑️ 刪除選中", command=self.delete_selected_segment,
                                   bg='#f44336', fg='#FFFFFF', activebackground='#da190b',
                                   relief=tk.FLAT, bd=0, padx=15, pady=8,
                                   font=('Microsoft JhengHei', 9))
        self.delete_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = tk.Button(edit_controls, text="🔄 重置", command=self.reset_timeline,
                                  bg='#2196F3', fg='#FFFFFF', activebackground='#0976d2',
                                  relief=tk.FLAT, bd=0, padx=15, pady=8,
                                  font=('Microsoft JhengHei', 9))
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        # 時間顯示
        time_info = tk.Frame(timeline_controls, bg='#1a1a1a')
        time_info.pack(side=tk.RIGHT)
        
        self.time_label = tk.Label(time_info, text="00:00 / 00:00", bg='#1a1a1a', fg='#FFFFFF',
                                  font=('Microsoft JhengHei', 9))
        self.time_label.pack()
        
        # 綁定時間軸事件
        self.timeline_canvas.bind("<Button-1>", self.on_timeline_click)
        self.timeline_canvas.bind("<B1-Motion>", self.on_timeline_drag)
        self.timeline_canvas.bind("<ButtonRelease-1>", self.on_timeline_release)
        
        # 預覽視窗
        self.preview_window = None
    
    def setup_dark_theme(self):
        """設置深色主題樣式"""
        self.root.option_add('*Toplevel*background', '#000000')
        self.root.option_add('*Toplevel*foreground', '#FFFFFF')
        self.root.option_add('*Dialog*background', '#1a1a1a')
        self.root.option_add('*Dialog*foreground', '#FFFFFF')
    
    def load_audio(self):
        file_types = [
            ("音訊檔案", "*.mp3 *.wav *.m4a *.aac *.flac"),
            ("所有檔案", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="選擇音訊檔案",
            filetypes=file_types
        )
        
        if filename:
            self.audio_file = filename
            self.audio_label.config(text=f"已選擇: {os.path.basename(filename)}")
            self.status_var.set(f"已載入音訊: {os.path.basename(filename)}")
            
            # 載入音訊並初始化時間軸
            self.initialize_timeline()
    
    def initialize_timeline(self):
        """初始化時間軸"""
        try:
            # 獲取音訊長度
            audio_clip = AudioFileClip(self.audio_file)
            self.audio_duration = audio_clip.duration
            audio_clip.close()
            
            # 初始化為單一完整片段
            self.audio_segments = [(0, self.audio_duration)]
            self.selected_segment = 0
            
            # 更新時間軸顯示
            self.update_timeline_display()
            self.update_time_display()
            
            self.status_var.set(f"音訊載入完成，時長: {self.format_time(self.audio_duration)}")
            
        except Exception as e:
            messagebox.showerror("錯誤", f"載入音訊失敗: {e}")
    
    def update_timeline_display(self):
        """更新時間軸顯示"""
        if not self.timeline_canvas:
            return
            
        self.timeline_canvas.delete("all")
        
        canvas_width = self.timeline_canvas.winfo_width()
        if canvas_width <= 1:
            self.root.after(100, self.update_timeline_display)
            return
        
        # 繪製背景網格
        for i in range(0, canvas_width, 50):
            x = i
            self.timeline_canvas.create_line(x, 0, x, 80, fill='#555555', width=1)
        
        # 繪製音訊片段
        for i, (start, end) in enumerate(self.audio_segments):
            x1 = (start / self.audio_duration) * canvas_width
            x2 = (end / self.audio_duration) * canvas_width
            
            # 選中的片段用不同顏色
            color = '#4CAF50' if i == self.selected_segment else '#2196F3'
            
            self.timeline_canvas.create_rectangle(
                x1, 20, x2, 60,
                fill=color, outline='#FFFFFF', width=1,
                tags=f"segment_{i}"
            )
            
            # 顯示片段時間
            mid_x = (x1 + x2) / 2
            time_text = f"{self.format_time(start)} - {self.format_time(end)}"
            self.timeline_canvas.create_text(
                mid_x, 40, text=time_text,
                fill='#FFFFFF', font=('Microsoft JhengHei', 8)
            )
        
        # 繪製播放位置標記
        if self.playback_position > 0:
            x = (self.playback_position / self.audio_duration) * canvas_width
            self.timeline_canvas.create_line(
                x, 0, x, 80, fill='#FF5722', width=2,
                tags="playhead"
            )
    
    def update_time_display(self):
        """更新時間顯示"""
        current_time = self.format_time(self.playback_position)
        total_time = self.format_time(self.audio_duration)
        self.time_label.config(text=f"{current_time} / {total_time}")
    
    def format_time(self, seconds):
        """格式化時間顯示"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"
    
    def on_timeline_click(self, event):
        """時間軸點擊事件"""
        if not self.audio_segments:
            return
            
        canvas_width = self.timeline_canvas.winfo_width()
        click_time = (event.x / canvas_width) * self.audio_duration
        
        # 找到點擊的片段
        for i, (start, end) in enumerate(self.audio_segments):
            if start <= click_time <= end:
                self.selected_segment = i
                self.playback_position = click_time
                self.update_timeline_display()
                self.update_time_display()
                break
    
    def on_timeline_drag(self, event):
        """時間軸拖拽事件"""
        if not self.audio_segments:
            return
            
        canvas_width = self.timeline_canvas.winfo_width()
        drag_time = (event.x / canvas_width) * self.audio_duration
        drag_time = max(0, min(drag_time, self.audio_duration))
        
        self.playback_position = drag_time
        self.update_timeline_display()
        self.update_time_display()
    
    def on_timeline_release(self, event):
        """時間軸釋放事件"""
        pass
    
    def play_audio(self):
        """播放音訊"""
        if not self.audio_file or not self.audio_segments:
            messagebox.showerror("錯誤", "請先載入音訊檔案")
            return
        
        # 在新線程中播放音訊
        threading.Thread(target=self._play_audio_worker, daemon=True).start()
    
    def _play_audio_worker(self):
        """音訊播放工作線程"""
        try:
            import pygame
            
            # 初始化pygame mixer
            pygame.mixer.init()
            
            # 載入音訊
            pygame.mixer.music.load(self.audio_file)
            
            # 設置播放位置
            pygame.mixer.music.play(start=self.playback_position)
            
            # 更新播放狀態
            self.root.after(0, lambda: self.status_var.set("正在播放..."))
            
            # 播放循環
            start_time = self.playback_position
            while pygame.mixer.music.get_busy() and self.playback_position < self.audio_duration:
                self.playback_position = min(start_time + pygame.mixer.music.get_pos() / 1000.0, 
                                          self.audio_duration)
                
                # 更新顯示
                self.root.after(0, self.update_timeline_display)
                self.root.after(0, self.update_time_display)
                
                threading.Event().wait(0.1)
            
            # 播放結束
            self.root.after(0, lambda: self.status_var.set("播放完成"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("錯誤", f"播放失敗: {e}"))
    
    def stop_audio(self):
        """停止播放"""
        try:
            import pygame
            pygame.mixer.music.stop()
            self.playback_position = 0
            self.update_timeline_display()
            self.update_time_display()
            self.status_var.set("已停止播放")
        except:
            pass
    
    def cut_at_position(self):
        """在當前位置剪斷音訊"""
        if not self.audio_segments:
            messagebox.showerror("錯誤", "請先載入音訊檔案")
            return
        
        if self.playback_position <= 0 or self.playback_position >= self.audio_duration:
            messagebox.showerror("錯誤", "請在有效時間範圍內剪斷")
            return
        
        # 找到當前位置所在的片段
        for i, (start, end) in enumerate(self.audio_segments):
            if start < self.playback_position < end:
                # 分割片段
                new_segments = self.audio_segments[:i] + [
                    (start, self.playback_position),
                    (self.playback_position, end)
                ] + self.audio_segments[i+1:]
                
                self.audio_segments = new_segments
                self.selected_segment = i + 1  # 選中新片段的開始
                
                self.update_timeline_display()
                self.status_var.set(f"已在 {self.format_time(self.playback_position)} 處剪斷")
                break
    
    def delete_selected_segment(self):
        """刪除選中的片段"""
        if not self.audio_segments or self.selected_segment is None:
            messagebox.showerror("錯誤", "請先選擇要刪除的片段")
            return
        
        if len(self.audio_segments) == 1:
            messagebox.showerror("錯誤", "不能刪除最後一個片段")
            return
        
        # 刪除選中的片段
        del self.audio_segments[self.selected_segment]
        
        # 調整選中索引
        if self.selected_segment >= len(self.audio_segments):
            self.selected_segment = len(self.audio_segments) - 1
        
        self.update_timeline_display()
        self.status_var.set("已刪除選中片段")
    
    def reset_timeline(self):
        """重置時間軸"""
        if not self.audio_file:
            messagebox.showerror("錯誤", "請先載入音訊檔案")
            return
        
        # 重新初始化
        self.initialize_timeline()
        self.status_var.set("時間軸已重置")
    
    def add_images(self):
        file_types = [
            ("圖片檔案", "*.jpg *.jpeg *.png *.bmp *.gif"),
            ("所有檔案", "*.*")
        ]
        
        filenames = filedialog.askopenfilenames(
            title="選擇圖片檔案",
            filetypes=file_types
        )
        
        if filenames:
            for filename in filenames:
                if filename not in self.image_files:
                    self.image_files.append(filename)
                    self.image_listbox.insert(tk.END, os.path.basename(filename))
            
            self.status_var.set(f"已新增 {len(filenames)} 張圖片，總共 {len(self.image_files)} 張")
    
    def remove_selected_image(self):
        selection = self.image_listbox.curselection()
        if selection:
            index = selection[0]
            self.image_listbox.delete(index)
            del self.image_files[index]
            self.status_var.set(f"已移除圖片，剩餘 {len(self.image_files)} 張")
    
    def preview_video(self):
        if not self.audio_file:
            messagebox.showerror("錯誤", "請先選擇音訊檔案")
            return
        
        if len(self.image_files) < 5:
            messagebox.showerror("錯誤", "請至少選擇5張圖片")
            return
        
        if len(self.image_files) > 8:
            messagebox.showerror("錯誤", "最多只能選擇8張圖片")
            return
        
        try:
            duration = float(self.duration_var.get())
            if duration <= 0:
                raise ValueError("時間必須大於0")
        except ValueError as e:
            messagebox.showerror("錯誤", f"時間設定錯誤: {e}")
            return
        
        self.stop_preview = False
        self.status_var.set("正在預覽...")
        
        # 在新線程中運行預覽
        self.preview_thread = threading.Thread(target=self._preview_worker)
        self.preview_thread.daemon = True
        self.preview_thread.start()
    
    def _preview_worker(self):
        try:
            # 獲取音訊長度
            audio_clip = AudioFileClip(self.audio_file)
            audio_duration = audio_clip.duration
            audio_clip.close()
            
            # 創建預覽視窗
            self.root.after(0, self._create_preview_window)
            
            # 計算每張圖片的顯示時間
            duration = float(self.duration_var.get())
            
            # 循環播放圖片
            current_time = 0
            image_index = 0
            
            while current_time < audio_duration and not self.stop_preview:
                # 載入當前圖片
                image_path = self.image_files[image_index]
                image = Image.open(image_path)
                
                # 調整圖片大小以適應預覽視窗
                image = image.resize((400, 300), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                
                # 更新預覽視窗
                if self.preview_window and not self.stop_preview:
                    self.root.after(0, lambda p=photo: self._update_preview_image(p))
                
                # 等待指定時間
                for _ in range(int(duration * 10)):  # 每0.1秒檢查一次
                    if self.stop_preview:
                        break
                    threading.Event().wait(0.1)
                
                # 切換到下一張圖片
                image_index = (image_index + 1) % len(self.image_files)
                current_time += duration
            
            if not self.stop_preview:
                self.root.after(0, lambda: self.status_var.set("預覽完成"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("錯誤", f"預覽失敗: {e}"))
            self.root.after(0, lambda: self.status_var.set("預覽失敗"))
    
    def _create_preview_window(self):
        if self.preview_window is None or not self.preview_window.winfo_exists():
            self.preview_window = tk.Toplevel(self.root)
            self.preview_window.title("🎬 影片預覽")
            self.preview_window.geometry("400x300")
            self.preview_window.configure(bg='#000000')
            
            # 設置預覽視窗的深色標題列
            self.set_dark_title_bar_for_window(self.preview_window)
            
            self.preview_label = tk.Label(self.preview_window, bg='#000000', fg='#FFFFFF',
                                        font=('Microsoft JhengHei', 10))
            self.preview_label.pack(expand=True, fill=tk.BOTH)
    
    def set_dark_title_bar_for_window(self, window):
        """為指定視窗設置深色標題列"""
        if sys.platform == "win32":
            try:
                # Windows API 常數
                DWMWA_USE_IMMERSIVE_DARK_MODE = 20
                
                # 獲取視窗句柄 - 使用正確的方法
                hwnd = window.winfo_id()
                
                # 設置深色模式
                dwmapi = ctypes.windll.dwmapi
                dwmapi.DwmSetWindowAttribute(
                    hwnd,
                    DWMWA_USE_IMMERSIVE_DARK_MODE,
                    ctypes.byref(ctypes.c_int(1)),  # 1 = 啟用深色模式
                    ctypes.sizeof(ctypes.c_int)
                )
                    
            except Exception as e:
                # 如果失敗，靜默處理
                print(f"設置預覽視窗深色標題列失敗: {e}")
                pass
    
    def _update_preview_image(self, photo):
        try:
            if self.preview_window and self.preview_label and self.preview_window.winfo_exists():
                self.preview_label.config(image=photo)
                self.preview_label.image = photo  # 保持引用
        except tk.TclError:
            # 視窗已被關閉，忽略錯誤
            pass
    
    def stop_preview_func(self):
        self.stop_preview = True
        self.status_var.set("已停止預覽")
    
    def export_video(self):
        if not self.audio_file:
            messagebox.showerror("錯誤", "請先選擇音訊檔案")
            return
        
        if len(self.image_files) < 5:
            messagebox.showerror("錯誤", "請至少選擇5張圖片")
            return
        
        if len(self.image_files) > 8:
            messagebox.showerror("錯誤", "最多只能選擇8張圖片")
            return
        
        try:
            duration = float(self.duration_var.get())
            if duration <= 0:
                raise ValueError("時間必須大於0")
        except ValueError as e:
            messagebox.showerror("錯誤", f"時間設定錯誤: {e}")
            return
        
        # 選擇輸出檔案
        output_file = filedialog.asksaveasfilename(
            title="儲存影片",
            defaultextension=".mp4",
            filetypes=[("MP4檔案", "*.mp4"), ("所有檔案", "*.*")]
        )
        
        if not output_file:
            return
        
        self.status_var.set("正在製作影片...")
        
        # 在新線程中運行影片製作
        threading.Thread(target=self._export_worker, args=(output_file, duration), daemon=True).start()
    
    def _export_worker(self, output_file, image_duration):
        try:
            if not self.audio_segments:
                # 如果沒有剪輯片段，使用原始音訊
                audio_clip = AudioFileClip(self.audio_file)
                audio_duration = audio_clip.duration
                image_clips = []
                current_time = 0
                
                while current_time < audio_duration:
                    for image_path in self.image_files:
                        if current_time >= audio_duration:
                            break
                        
                        actual_duration = min(image_duration, audio_duration - current_time)
                        img_clip = mp.ImageClip(image_path, duration=actual_duration)
                        img_clip = img_clip.resize((1920, 1080))
                        image_clips.append(img_clip)
                        current_time += actual_duration
                
                video_clip = mp.concatenate_videoclips(image_clips)
                video_clip = video_clip.set_audio(audio_clip)
            else:
                # 使用剪輯後的音訊片段
                audio_clips = []
                for start, end in self.audio_segments:
                    segment_clip = AudioFileClip(self.audio_file).subclip(start, end)
                    audio_clips.append(segment_clip)
                
                # 串接音訊片段
                final_audio = mp.concatenate_audioclips(audio_clips)
                audio_duration = final_audio.duration
                
                # 創建圖片片段
                image_clips = []
                current_time = 0
                
                while current_time < audio_duration:
                    for image_path in self.image_files:
                        if current_time >= audio_duration:
                            break
                        
                        actual_duration = min(image_duration, audio_duration - current_time)
                        img_clip = mp.ImageClip(image_path, duration=actual_duration)
                        img_clip = img_clip.resize((1920, 1080))
                        image_clips.append(img_clip)
                        current_time += actual_duration
                
                video_clip = mp.concatenate_videoclips(image_clips)
                video_clip = video_clip.set_audio(final_audio)
            
            # 輸出影片
            video_clip.write_videofile(
                output_file,
                fps=24,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            
            # 清理資源
            video_clip.close()
            if 'audio_clip' in locals():
                audio_clip.close()
            if 'final_audio' in locals():
                final_audio.close()
            if 'audio_clips' in locals():
                for clip in audio_clips:
                    clip.close()
            for clip in image_clips:
                clip.close()
            
            self.root.after(0, lambda: self.status_var.set(f"影片已儲存: {os.path.basename(output_file)}"))
            self.root.after(0, lambda: messagebox.showinfo("完成", f"影片已成功儲存至:\n{output_file}"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("錯誤", f"影片製作失敗: {e}"))
            self.root.after(0, lambda: self.status_var.set("影片製作失敗"))

if __name__ == "__main__":
    root = tk.Tk()
    app = VideoCreatorApp(root)
    root.mainloop()
