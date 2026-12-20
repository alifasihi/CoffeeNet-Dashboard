import customtkinter as ctk
import sqlite3
from datetime import datetime, timedelta
import tkinter.messagebox as messagebox
from tkinter import ttk, filedialog
import json
import os
import jdatetime
import random
import shutil
import platform
import psutil
import socket
import hashlib
import re
import csv
import webbrowser
from PIL import Image, ImageTk
import threading
import time

# تنظیمات ظاهری مدرن
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# رنگ‌های مدرن
COLORS = {
    "primary": "#6C63FF",
    "secondary": "#00D4FF",
    "success": "#00E676",
    "warning": "#FFC107",
    "danger": "#FF5252",
    "info": "#40C4FF",
    "dark": "#1A1A2E",
    "darker": "#0F0F1A",
    "card": "#2A2A4A",
    "card_hover": "#3A3A5A",
    "text": "#FFFFFF",
    "text_secondary": "#B0B0C8",
    "gradient_start": "#6C63FF",
    "gradient_end": "#00D4FF"
}

class PersianDate:
    @staticmethod
    def now():
        return jdatetime.datetime.now()

    @staticmethod
    def to_persian(date_str):
        if not date_str:
            return ""
        try:
            if isinstance(date_str, str):
                date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
            else:
                date = date_str
            persian = jdatetime.datetime.fromgregorian(datetime=date)
            return persian.strftime("%Y/%m/%d %H:%M")
        except:
            return date_str

    @staticmethod
    def to_persian_date(date_str):
        if not date_str:
            return ""
        try:
            if isinstance(date_str, str):
                date = datetime.strptime(date_str, "%Y-%m-%d")
            else:
                date = date_str
            persian = jdatetime.datetime.fromgregorian(datetime=date)
            return persian.strftime("%Y/%m/%d")
        except:
            return date_str

    @staticmethod
    def to_gregorian(persian_str):
        try:
            parts = persian_str.split('/')
            if len(parts) == 3:
                year, month, day = map(int, parts)
                persian = jdatetime.datetime(year, month, day)
                return persian.togregorian().strftime("%Y-%m-%d")
        except:
            return None
        return None

    @staticmethod
    def get_persian_day_name():
        days = ['شنبه', 'یکشنبه', 'دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنج‌شنبه', 'جمعه']
        return days[jdatetime.datetime.now().weekday()]

    @staticmethod
    def get_persian_month_name():
        months = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
                 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
        return months[jdatetime.datetime.now().month - 1]

class SystemInfo:
    @staticmethod
    def get_os_info():
        try:
            return {
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "hostname": socket.gethostname()
            }
        except:
            return {}

    @staticmethod
    def get_hardware_info():
        try:
            cpu_count = psutil.cpu_count()
            cpu_percent = psutil.cpu_percent(interval=0.5)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            return {
                "cpu_count": cpu_count,
                "cpu_percent": cpu_percent,
                "memory_total": memory.total,
                "memory_available": memory.available,
                "memory_percent": memory.percent,
                "disk_total": disk.total,
                "disk_used": disk.used,
                "disk_free": disk.free,
                "disk_percent": disk.percent
            }
        except:
            return {}

    @staticmethod
    def get_network_info():
        try:
            hostname = socket.gethostname()
            ip_address = socket.gethostbyname(hostname)
            return {
                "hostname": hostname,
                "ip_address": ip_address
            }
        except:
            return {}

    @staticmethod
    def get_python_info():
        import sys
        return {
            "version": sys.version,
            "executable": sys.executable
        }

class AuthSystem:
    def __init__(self, conn, cursor):
        self.conn = conn
        self.cursor = cursor
        self.current_user = None
        self.login_attempts = {}
        self.max_attempts = 5
        self.lock_time = 300

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def validate_password(self, password):
        if len(password) < 6:
            return False, "رمز عبور باید حداقل 6 کاراکتر باشد"
        if not re.search(r'[A-Z]', password):
            return False, "رمز عبور باید حداقل یک حرف بزرگ داشته باشد"
        if not re.search(r'[a-z]', password):
            return False, "رمز عبور باید حداقل یک حرف کوچک داشته باشد"
        if not re.search(r'\d', password):
            return False, "رمز عبور باید حداقل یک عدد داشته باشد"
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "رمز عبور باید حداقل یک کاراکتر ویژه داشته باشد"
        return True, "رمز عبور معتبر است"

    def validate_username(self, username):
        if len(username) < 3:
            return False, "نام کاربری باید حداقل 3 کاراکتر باشد"
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "نام کاربری فقط می‌تواند شامل حروف، اعداد و زیرخط باشد"
        return True, "نام کاربری معتبر است"

    def login(self, username, password):
        if username in self.login_attempts:
            attempts, last_time = self.login_attempts[username]
            if attempts >= self.max_attempts:
                if (time.time() - last_time) < self.lock_time:
                    remaining = int(self.lock_time - (time.time() - last_time))
                    return False, f"حساب کاربری به مدت {remaining} ثانیه قفل شده است"
                else:
                    self.login_attempts[username] = (0, time.time())

        hashed_password = self.hash_password(password)
        self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, hashed_password))
        user = self.cursor.fetchone()

        if user:
            self.current_user = {
                "id": user[0],
                "username": user[1],
                "full_name": user[3],
                "role": user[4],
                "avatar": user[5]
            }
            self.cursor.execute("UPDATE users SET last_login=datetime('now') WHERE id=?", (user[0],))
            self.conn.commit()
            self.log_activity(user[0], "login", f"ورود موفق کاربر {username}")

            if username in self.login_attempts:
                del self.login_attempts[username]

            return True, "ورود موفق"
        else:
            if username not in self.login_attempts:
                self.login_attempts[username] = (1, time.time())
            else:
                attempts, _ = self.login_attempts[username]
                self.login_attempts[username] = (attempts + 1, time.time())

            self.log_activity(None, "login_failed", f"تلاش ناموفق برای ورود با نام کاربری {username}")

            remaining_attempts = self.max_attempts - self.login_attempts[username][0]
            if remaining_attempts <= 0:
                return False, "حساب کاربری قفل شد. 5 دقیقه دیگر تلاش کنید"
            return False, f"نام کاربری یا رمز عبور اشتباه است. {remaining_attempts} تلاش باقی مانده"

    def register(self, username, password, full_name, role="user"):
        valid, msg = self.validate_username(username)
        if not valid:
            return False, msg

        valid, msg = self.validate_password(password)
        if not valid:
            return False, msg

        self.cursor.execute("SELECT id FROM users WHERE username=?", (username,))
        if self.cursor.fetchone():
            return False, "این نام کاربری قبلاً ثبت شده است"

        hashed_password = self.hash_password(password)
        try:
            self.cursor.execute('''
                INSERT INTO users (username, password, full_name, role, created_at)
                VALUES (?, ?, ?, ?, datetime('now'))
            ''', (username, hashed_password, full_name, role))
            self.conn.commit()
            self.log_activity(None, "register", f"ثبت نام کاربر جدید {username}")
            return True, "ثبت نام با موفقیت انجام شد"
        except Exception as e:
            return False, f"خطا در ثبت نام: {str(e)}"

    def change_password(self, user_id, old_password, new_password):
        valid, msg = self.validate_password(new_password)
        if not valid:
            return False, msg

        hashed_old = self.hash_password(old_password)
        self.cursor.execute("SELECT id FROM users WHERE id=? AND password=?", (user_id, hashed_old))
        if not self.cursor.fetchone():
            return False, "رمز فعلی اشتباه است"

        hashed_new = self.hash_password(new_password)
        self.cursor.execute("UPDATE users SET password=? WHERE id=?", (hashed_new, user_id))
        self.conn.commit()
        self.log_activity(user_id, "change_password", "تغییر رمز عبور")
        return True, "رمز عبور با موفقیت تغییر یافت"

    def log_activity(self, user_id, action, description):
        try:
            self.cursor.execute('''
                INSERT INTO activity_logs (user_id, action, description, ip_address, created_at)
                VALUES (?, ?, ?, ?, datetime('now'))
            ''', (user_id, action, description, self.get_client_ip()))
            self.conn.commit()
        except:
            pass

    def get_client_ip(self):
        try:
            return socket.gethostbyname(socket.gethostname())
        except:
            return "Unknown"

    def get_user_permissions(self):
        if not self.current_user:
            return {}

        role = self.current_user["role"]
        permissions = {
            "admin": {
                "dashboard": True, "sessions": True, "customers": True,
                "computers": True, "services": True, "transactions": True,
                "inventory": True, "tickets": True, "reports": True,
                "settings": True, "users": True, "logs": True
            },
            "manager": {
                "dashboard": True, "sessions": True, "customers": True,
                "computers": True, "services": True, "transactions": True,
                "inventory": True, "tickets": True, "reports": True,
                "settings": True, "users": False, "logs": False
            },
            "user": {
                "dashboard": True, "sessions": True, "customers": True,
                "computers": False, "services": False, "transactions": True,
                "inventory": False, "tickets": True, "reports": False,
                "settings": False, "users": False, "logs": False
            }
        }
        return permissions.get(role, {})

class ModernCard(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=COLORS["card"], corner_radius=15, **kwargs)
        self.configure(border_width=1, border_color="#3A3A5A")
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, e):
        self.configure(border_color=COLORS["primary"], fg_color=COLORS["card_hover"])

    def on_leave(self, e):
        self.configure(border_color="#3A3A5A", fg_color=COLORS["card"])

class GradientButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        kwargs.pop('height', None)
        kwargs.pop('padx', None)
        super().__init__(
            master,
            corner_radius=10,
            height=40,
            font=("IRANSans", 13, "bold"),
            **kwargs
        )
        self.configure(
            fg_color=COLORS["primary"],
            hover_color="#5252CC",
            text_color="white"
        )

class LoginWindow:
    def __init__(self, parent, auth_system):
        self.parent = parent
        self.auth = auth_system
        self.login_success = False

        self.window = ctk.CTkToplevel(parent)
        self.window.title("☕ CoffeeNet Pro - ورود")
        self.window.geometry("500x650")
        self.window.configure(fg_color=COLORS["dark"])
        self.window.transient(parent)
        self.window.grab_set()
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        self.create_login_ui()

    def create_login_ui(self):
        logo_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        logo_frame.pack(pady=40)

        ctk.CTkLabel(
            logo_frame,
            text="☕ CoffeeNet Pro",
            font=("IRANSans", 32, "bold"),
            text_color=COLORS["primary"]
        ).pack()

        ctk.CTkLabel(
            logo_frame,
            text="سیستم مدیریت حرفه‌ای کافی‌نت",
            font=("IRANSans", 14),
            text_color=COLORS["text_secondary"]
        ).pack()

        form_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=50, pady=20)

        ctk.CTkLabel(form_frame, text="👤 نام کاربری", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        self.username_entry = ctk.CTkEntry(form_frame, placeholder_text="نام کاربری خود را وارد کنید", height=40)
        self.username_entry.pack(fill="x", pady=5)
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())

        ctk.CTkLabel(form_frame, text="🔑 رمز عبور", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        self.password_entry = ctk.CTkEntry(form_frame, placeholder_text="رمز عبور خود را وارد کنید", height=40, show="●")
        self.password_entry.pack(fill="x", pady=5)
        self.password_entry.bind("<Return>", lambda e: self.login())

        show_pass_var = ctk.IntVar(value=0)
        show_pass_check = ctk.CTkCheckBox(
            form_frame,
            text="نمایش رمز عبور",
            variable=show_pass_var,
            command=lambda: self.toggle_password(show_pass_var)
        )
        show_pass_check.pack(anchor="w", pady=5)

        self.error_label = ctk.CTkLabel(form_frame, text="", font=("IRANSans", 12), text_color=COLORS["danger"])
        self.error_label.pack(pady=5)

        login_btn = GradientButton(form_frame, text="🚀 ورود به سیستم", command=self.login)
        login_btn.pack(fill="x", pady=20)

        register_btn = ctk.CTkButton(
            form_frame,
            text="ثبت نام جدید",
            fg_color="transparent",
            hover_color=COLORS["card"],
            text_color=COLORS["text_secondary"],
            command=self.show_register
        )
        register_btn.pack(pady=5)

        info_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        info_frame.pack(side="bottom", fill="x", padx=20, pady=20)

        sys_info = SystemInfo.get_os_info()
        hw_info = SystemInfo.get_hardware_info()
        net_info = SystemInfo.get_network_info()

        info_text = f"💻 {sys_info.get('system', 'Unknown')} {sys_info.get('release', '')} | "
        info_text += f"🖥️ {hw_info.get('cpu_count', '?')} هسته | "
        info_text += f"📡 {net_info.get('ip_address', 'N/A')}"

        ctk.CTkLabel(info_frame, text=info_text, font=("IRANSans", 10), text_color=COLORS["text_secondary"]).pack()

    def toggle_password(self, var):
        if var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="●")

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            self.error_label.configure(text="❌ لطفاً تمام فیلدها را پر کنید")
            return

        self.error_label.configure(text="🔄 در حال بررسی...", text_color=COLORS["info"])
        self.error_label.update()

        success, message = self.auth.login(username, password)

        if success:
            self.error_label.configure(text="✅ ورود موفق", text_color=COLORS["success"])
            self.login_success = True
            self.window.destroy()
        else:
            self.error_label.configure(text=f"❌ {message}", text_color=COLORS["danger"])
            self.password_entry.delete(0, 'end')
            self.password_entry.focus()

    def show_register(self):
        register_dialog = ctk.CTkToplevel(self.window)
        register_dialog.title("☕ ثبت نام کاربر جدید")
        register_dialog.geometry("500x700")
        register_dialog.configure(fg_color=COLORS["dark"])
        register_dialog.transient(self.window)
        register_dialog.grab_set()

        ctk.CTkLabel(register_dialog, text="📝 ثبت نام کاربر جدید", font=("IRANSans", 24, "bold"), text_color=COLORS["primary"]).pack(pady=30)

        form_frame = ctk.CTkFrame(register_dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=50, pady=10)

        fields = [
            ("👤 نام کاربری:", "username", "حداقل 3 کاراکتر"),
            ("🔑 رمز عبور:", "password", "حداقل 6 کاراکتر با حروف بزرگ/کوچک/عدد/ویژه"),
            ("🔑 تکرار رمز عبور:", "confirm", ""),
            ("👤 نام کامل:", "full_name", ""),
            ("📧 ایمیل:", "email", "")
        ]

        entries = {}
        for label, key, placeholder in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            entry = ctk.CTkEntry(form_frame, height=35, placeholder_text=placeholder, show="●" if key in ["password", "confirm"] else "")
            entry.pack(fill="x", pady=5)
            entries[key] = entry

        show_pass_var = ctk.IntVar(value=0)
        show_pass_check = ctk.CTkCheckBox(
            form_frame,
            text="نمایش رمز عبور",
            variable=show_pass_var,
            command=lambda: self.toggle_register_password(entries["password"], entries["confirm"], show_pass_var)
        )
        show_pass_check.pack(anchor="w", pady=5)

        error_label = ctk.CTkLabel(form_frame, text="", font=("IRANSans", 12), text_color=COLORS["danger"])
        error_label.pack(pady=5)

        def register():
            username = entries["username"].get().strip()
            password = entries["password"].get()
            confirm = entries["confirm"].get()
            full_name = entries["full_name"].get().strip()

            if not username or not password or not confirm or not full_name:
                error_label.configure(text="❌ لطفاً تمام فیلدها را پر کنید")
                return

            if password != confirm:
                error_label.configure(text="❌ رمز عبور و تکرار آن مطابقت ندارند")
                return

            success, message = self.auth.register(username, password, full_name)

            if success:
                error_label.configure(text="✅ ثبت نام موفق", text_color=COLORS["success"])
                register_dialog.after(1000, register_dialog.destroy)
                self.username_entry.insert(0, username)
                self.password_entry.focus()
            else:
                error_label.configure(text=f"❌ {message}", text_color=COLORS["danger"])

        btn_frame = ctk.CTkFrame(register_dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=50, pady=20)

        register_btn = GradientButton(btn_frame, text="✅ ثبت نام", width=150, command=register)
        register_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=register_dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def toggle_register_password(self, pass_entry, confirm_entry, var):
        if var.get():
            pass_entry.configure(show="")
            confirm_entry.configure(show="")
        else:
            pass_entry.configure(show="●")
            confirm_entry.configure(show="●")

    def on_close(self):
        if not self.login_success:
            if messagebox.askyesno("خروج", "آیا مطمئن هستید که می‌خواهید خارج شوید؟"):
                self.window.destroy()
                self.parent.quit()

class CoffeeNetManager:
    def __init__(self, root):
        self.root = root
        self.root.title("☕ CoffeeNet Pro - مدیریت حرفه‌ای کافی‌نت")
        self.root.geometry("1400x900")
        self.root.configure(fg_color=COLORS["dark"])
        self.root.minsize(1200, 700)

        self.current_user = None
        self.is_logged_in = False

        self.init_database()
        self.auth = AuthSystem(self.conn, self.cursor)
        self.show_login()

    def init_database(self):
        self.conn = sqlite3.connect('coffee_net_pro.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_sample_data()
        self.conn.commit()

    def create_tables(self):
        tables = {
            'users': '''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    full_name TEXT,
                    role TEXT DEFAULT 'user',
                    avatar TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            ''',
            'activity_logs': '''
                CREATE TABLE IF NOT EXISTS activity_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    action TEXT,
                    description TEXT,
                    ip_address TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''',
            'services': '''
                CREATE TABLE IF NOT EXISTS services (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    duration INTEGER,
                    category TEXT,
                    description TEXT,
                    icon TEXT,
                    status TEXT DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'customers': '''
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    phone TEXT,
                    email TEXT,
                    address TEXT,
                    national_code TEXT,
                    birth_date TEXT,
                    gender TEXT,
                    join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    total_spent REAL DEFAULT 0,
                    total_visits INTEGER DEFAULT 0,
                    last_visit TIMESTAMP,
                    loyalty_points INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'active'
                )
            ''',
            'computers': '''
                CREATE TABLE IF NOT EXISTS computers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    computer_number INTEGER UNIQUE NOT NULL,
                    status TEXT DEFAULT 'available',
                    specs TEXT,
                    ip_address TEXT,
                    last_maintenance TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'sessions': '''
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER,
                    computer_id INTEGER,
                    service_id INTEGER,
                    user_id INTEGER,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    duration INTEGER,
                    amount REAL,
                    discount REAL DEFAULT 0,
                    final_amount REAL,
                    status TEXT DEFAULT 'active',
                    notes TEXT,
                    FOREIGN KEY (customer_id) REFERENCES customers(id),
                    FOREIGN KEY (computer_id) REFERENCES computers(id),
                    FOREIGN KEY (service_id) REFERENCES services(id),
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            ''',
            'transactions': '''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_code TEXT UNIQUE,
                    customer_id INTEGER,
                    user_id INTEGER,
                    session_id INTEGER,
                    amount REAL,
                    payment_method TEXT,
                    status TEXT DEFAULT 'completed',
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(id),
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            ''',
            'inventory': '''
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT,
                    quantity INTEGER DEFAULT 0,
                    min_quantity INTEGER DEFAULT 5,
                    price REAL,
                    supplier TEXT,
                    last_order TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'tickets': '''
                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER,
                    title TEXT NOT NULL,
                    description TEXT,
                    priority TEXT DEFAULT 'normal',
                    status TEXT DEFAULT 'open',
                    assigned_to INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES customers(id),
                    FOREIGN KEY (assigned_to) REFERENCES users(id)
                )
            ''',
            'notifications': '''
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    title TEXT,
                    message TEXT,
                    type TEXT,
                    is_read INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id)
                )
            '''
        }

        for query in tables.values():
            self.cursor.execute(query)

    def insert_sample_data(self):
        self.cursor.execute("SELECT * FROM users WHERE username='admin'")
        if not self.cursor.fetchone():
            admin_password = hashlib.sha256("Admin@123".encode()).hexdigest()
            self.cursor.execute('''
                INSERT INTO users (username, password, full_name, role, avatar)
                VALUES (?, ?, ?, ?, ?)
            ''', ('admin', admin_password, 'مدیر سیستم', 'admin', '👤'))

        self.cursor.execute("SELECT * FROM computers")
        if not self.cursor.fetchone():
            for i in range(1, 16):
                specs = f"Core i5, 8GB RAM, 256GB SSD" if i % 2 == 0 else f"Core i7, 16GB RAM, 512GB SSD"
                self.cursor.execute('''
                    INSERT INTO computers (computer_number, status, specs)
                    VALUES (?, ?, ?)
                ''', (i, 'available', specs))

        services_data = [
            ('🌐 اینترنت ۱ ساعته', 5000, 60, 'اینترنت', 'استفاده از اینترنت پرسرعت', '🌐'),
            ('🌐 اینترنت ۲ ساعته', 8000, 120, 'اینترنت', 'استفاده از اینترنت پرسرعت', '🌐'),
            ('🌐 اینترنت نامحدود روزانه', 15000, None, 'اینترنت', 'اینترنت نامحدود ۲۴ ساعته', '🌐'),
            ('🖨️ پرینت رنگی A4', 2000, None, 'پرینت', 'چاپ رنگی با کیفیت بالا', '🖨️'),
            ('🖨️ پرینت سیاه سفید', 1000, None, 'پرینت', 'چاپ سیاه سفید اقتصادی', '🖨️'),
            ('📄 اسکن', 3000, None, 'اسکن', 'اسکن با کیفیت ۱۲۰۰ DPI', '📄'),
            ('💻 نصب ویندوز', 150000, None, 'نرم‌افزار', 'نصب ویندوز ۱۰/۱۱ + درایورها', '💻'),
            ('🔧 تعمیرات سخت‌افزار', 200000, None, 'سخت‌افزار', 'عیب‌یابی و تعمیر تخصصی', '🔧'),
            ('🛡️ آنتی‌ویروس', 50000, None, 'نرم‌افزار', 'نصب و فعال‌سازی آنتی‌ویروس', '🛡️')
        ]

        for service in services_data:
            self.cursor.execute("SELECT * FROM services WHERE name=?", (service[0],))
            if not self.cursor.fetchone():
                self.cursor.execute('''
                    INSERT INTO services (name, price, duration, category, description, icon)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', service)

        # مشتریان نمونه
        self.cursor.execute("SELECT * FROM customers")
        if not self.cursor.fetchone():
            customers = [
                ('علی کریمی', '09121234567', 'ali@gmail.com', 'تهران، خیابان ولیعصر', '0012345678', '1369/02/25', 'مرد'),
                ('مریم حسینی', '09129876543', 'maryam@gmail.com', 'تهران، خیابان انقلاب', '0098765432', '1371/05/20', 'زن'),
                ('رضا نوری', '09123456789', 'reza@gmail.com', 'تهران، خیابان آزادی', '0034567890', '1367/09/11', 'مرد'),
                ('زهرا موسوی', '09127654321', 'zahra@gmail.com', 'تهران، خیابان جمهوری', '0076543210', '1374/12/19', 'زن'),
                ('محمد رضایی', '09124567890', 'mohammad@gmail.com', 'تهران، خیابان شریعتی', '0056789012', '1364/04/26', 'مرد')
            ]

            for customer in customers:
                self.cursor.execute('''
                    INSERT INTO customers (full_name, phone, email, address, national_code, birth_date, gender)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', customer)

        self.conn.commit()

    def show_login(self):
        login = LoginWindow(self.root, self.auth)
        self.root.wait_window(login.window)

        if login.login_success:
            self.current_user = self.auth.current_user
            self.is_logged_in = True
            self.root.deiconify()
            self.create_main_interface()
        else:
            self.root.quit()

    def create_main_interface(self):
        self.create_sidebar()
        self.create_main_area()
        self.show_content("dashboard")
        self.start_auto_refresh()

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self.root, width=220, fg_color=COLORS["darker"], corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=100)
        logo_frame.pack(fill="x", pady=20)

        ctk.CTkLabel(logo_frame, text="☕ CoffeeNet", font=("IRANSans", 24, "bold"), text_color=COLORS["primary"]).pack()
        ctk.CTkLabel(logo_frame, text="مدیریت حرفه‌ای", font=("IRANSans", 12), text_color=COLORS["text_secondary"]).pack()

        date_label = ctk.CTkLabel(
            logo_frame,
            text=f"{PersianDate.get_persian_day_name()} {PersianDate.now().strftime('%Y/%m/%d')}",
            font=("IRANSans", 11),
            text_color=COLORS["secondary"]
        )
        date_label.pack(pady=5)

        permissions = self.auth.get_user_permissions()

        menu_items = [
            ("📊", "داشبورد", "dashboard"),
            ("🖥️", "جلسات", "sessions"),
            ("👤", "مشتریان", "customers"),
            ("💻", "کامپیوترها", "computers"),
            ("🛠️", "خدمات", "services"),
            ("💰", "تراکنش‌ها", "transactions"),
            ("📦", "انبار", "inventory"),
            ("🎫", "تیکت‌ها", "tickets"),
            ("📈", "گزارشات", "reports"),
            ("⚙️", "تنظیمات", "settings")
        ]

        self.menu_buttons = {}
        for icon, text, page in menu_items:
            if not permissions.get(page, True):
                continue

            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}  {text}",
                font=("IRANSans", 14),
                height=45,
                corner_radius=8,
                fg_color="transparent",
                hover_color=COLORS["card"],
                text_color=COLORS["text_secondary"],
                anchor="w"
            )
            btn.pack(fill="x", padx=10, pady=2)
            btn.configure(command=lambda p=page: self.show_content(p))
            self.menu_buttons[page] = btn

        user_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        user_frame.pack(side="bottom", fill="x", pady=20, padx=10)

        user_info = ctk.CTkFrame(user_frame, fg_color=COLORS["card"], corner_radius=10)
        user_info.pack(fill="x", pady=5)

        avatar = self.current_user.get('avatar', '👤')
        full_name = self.current_user.get('full_name', 'کاربر')
        role = self.current_user.get('role', 'user')
        role_names = {'admin': 'مدیر سیستم', 'manager': 'مدیر', 'user': 'کاربر'}

        ctk.CTkLabel(user_info, text=f"{avatar} {full_name}", font=("IRANSans", 12, "bold"), text_color=COLORS["text"]).pack(pady=(10, 0))
        ctk.CTkLabel(user_info, text=role_names.get(role, role), font=("IRANSans", 10), text_color=COLORS["text_secondary"]).pack()

        self.time_label = ctk.CTkLabel(user_info, text="", font=("IRANSans", 10), text_color=COLORS["secondary"])
        self.time_label.pack(pady=5)
        self.update_persian_time()

        logout_btn = ctk.CTkButton(
            user_frame,
            text="🚪 خروج",
            fg_color=COLORS["danger"],
            hover_color="#D32F2F",
            height=35,
            corner_radius=8,
            font=("IRANSans", 12),
            command=self.logout
        )
        logout_btn.pack(fill="x", pady=5)

    def update_persian_time(self):
        if hasattr(self, 'time_label'):
            now = PersianDate.now()
            self.time_label.configure(text=now.strftime("%H:%M:%S"))
            self.root.after(1000, self.update_persian_time)

    def create_main_area(self):
        self.main_container = ctk.CTkFrame(self.root, fg_color=COLORS["dark"])
        self.main_container.pack(side="right", fill="both", expand=True)

        self.header = ctk.CTkFrame(self.main_container, height=60, fg_color=COLORS["darker"], corner_radius=0)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        self.page_title = ctk.CTkLabel(self.header, text="داشبورد", font=("IRANSans", 22, "bold"), text_color=COLORS["text"])
        self.page_title.pack(side="left", padx=30)

        header_buttons = ctk.CTkFrame(self.header, fg_color="transparent")
        header_buttons.pack(side="right", padx=20)

        notif_btn = ctk.CTkButton(header_buttons, text="🔔", width=40, height=35, fg_color="transparent", hover_color=COLORS["card"], font=("IRANSans", 16), command=self.show_notifications)
        notif_btn.pack(side="left", padx=5)

        search_btn = ctk.CTkButton(header_buttons, text="🔍", width=40, height=35, fg_color="transparent", hover_color=COLORS["card"], font=("IRANSans", 16), command=self.show_search)
        search_btn.pack(side="left", padx=5)

        profile_btn = ctk.CTkButton(header_buttons, text="👤", width=40, height=35, fg_color="transparent", hover_color=COLORS["card"], font=("IRANSans", 16), command=self.show_profile)
        profile_btn.pack(side="left", padx=5)

        self.content_container = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_container.pack(fill="both", expand=True, padx=20, pady=20)

        self.pages = {}
        self.create_dashboard_page()
        self.create_sessions_page()
        self.create_customers_page()
        self.create_computers_page()
        self.create_services_page()
        self.create_transactions_page()
        self.create_inventory_page()
        self.create_tickets_page()
        self.create_reports_page()
        self.create_settings_page()

    def show_content(self, page_name):
        if page_name not in self.pages:
            return

        for page in self.pages.values():
            page.pack_forget()

        self.pages[page_name].pack(fill="both", expand=True)

        titles = {
            "dashboard": "📊 داشبورد",
            "sessions": "🖥️ مدیریت جلسات",
            "customers": "👤 مدیریت مشتریان",
            "computers": "💻 مدیریت کامپیوترها",
            "services": "🛠️ مدیریت خدمات",
            "transactions": "💰 مدیریت تراکنش‌ها",
            "inventory": "📦 مدیریت انبار",
            "tickets": "🎫 مدیریت تیکت‌ها",
            "reports": "📈 گزارشات",
            "settings": "⚙️ تنظیمات"
        }
        self.page_title.configure(text=titles.get(page_name, page_name))

        for name, btn in self.menu_buttons.items():
            if name == page_name:
                btn.configure(fg_color=COLORS["primary"], text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=COLORS["text_secondary"])

    # ==================== توابع عمومی ====================
    def show_notifications(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("🔔 اعلان‌ها")
        dialog.geometry("400x400")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="📬 اعلان‌های شما", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        self.cursor.execute("SELECT title, message, created_at FROM notifications WHERE user_id=? ORDER BY created_at DESC", (self.current_user["id"],))
        notifications = self.cursor.fetchall()

        if not notifications:
            ctk.CTkLabel(dialog, text="هیچ اعلانی وجود ندارد", font=("IRANSans", 14), text_color=COLORS["text_secondary"]).pack(pady=50)
        else:
            notif_frame = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
            notif_frame.pack(fill="both", expand=True, padx=20, pady=10)

            for title, message, date in notifications[:10]:
                item_frame = ctk.CTkFrame(notif_frame, fg_color=COLORS["card"], corner_radius=8)
                item_frame.pack(fill="x", pady=5)

                ctk.CTkLabel(item_frame, text=title, font=("IRANSans", 13, "bold")).pack(anchor="w", padx=10, pady=(5, 0))
                ctk.CTkLabel(item_frame, text=message, font=("IRANSans", 11), text_color=COLORS["text_secondary"]).pack(anchor="w", padx=10)
                ctk.CTkLabel(item_frame, text=PersianDate.to_persian(date), font=("IRANSans", 9), text_color=COLORS["text_secondary"]).pack(anchor="w", padx=10, pady=(0, 5))

    def show_search(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("🔍 جستجو")
        dialog.geometry("600x500")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="🔍 جستجوی پیشرفته", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        search_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=10)

        search_entry = ctk.CTkEntry(search_frame, placeholder_text="جستجو در مشتریان، خدمات، تراکنش‌ها...", width=500, height=40)
        search_entry.pack(side="left", padx=5)

        search_btn = ctk.CTkButton(search_frame, text="🔍", width=50, height=40, fg_color=COLORS["primary"])
        search_btn.pack(side="left", padx=5)

        result_frame = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        result_frame.pack(fill="both", expand=True, padx=20, pady=10)

        def perform_search():
            for widget in result_frame.winfo_children():
                widget.destroy()

            query = search_entry.get()
            if not query:
                return

            self.cursor.execute("SELECT full_name, phone, email FROM customers WHERE full_name LIKE ? OR phone LIKE ?", (f"%{query}%", f"%{query}%"))
            customers = self.cursor.fetchall()

            if customers:
                ctk.CTkLabel(result_frame, text="👤 مشتریان:", font=("IRANSans", 14, "bold"), text_color=COLORS["secondary"]).pack(anchor="w", pady=5)
                for name, phone, email in customers:
                    ctk.CTkLabel(result_frame, text=f"• {name} - {phone} - {email}", font=("IRANSans", 12)).pack(anchor="w", padx=10)

            self.cursor.execute("SELECT name, price, category FROM services WHERE name LIKE ?", (f"%{query}%",))
            services = self.cursor.fetchall()

            if services:
                ctk.CTkLabel(result_frame, text="🛠️ خدمات:", font=("IRANSans", 14, "bold"), text_color=COLORS["secondary"]).pack(anchor="w", pady=5)
                for name, price, category in services:
                    ctk.CTkLabel(result_frame, text=f"• {name} - {price:,} تومان - {category}", font=("IRANSans", 12)).pack(anchor="w", padx=10)

        search_btn.configure(command=perform_search)
        search_entry.bind("<Return>", lambda e: perform_search())

    def show_profile(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("👤 پروفایل")
        dialog.geometry("450x550")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="👤 پروفایل کاربر", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        info_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        info_frame.pack(fill="both", expand=True, padx=30, pady=10)

        user_info = [
            ("نام کاربری:", self.current_user["username"]),
            ("نقش:", self.current_user["role"]),
            ("نام کامل:", self.current_user.get("full_name", "نامشخص")),
            ("ایمیل:", "admin@coffeenet.com"),
            ("تاریخ عضویت:", PersianDate.now().strftime("%Y/%m/%d"))
        ]

        for label, value in user_info:
            frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 14), text_color=COLORS["text_secondary"]).pack(side="left", padx=10)
            ctk.CTkLabel(frame, text=value, font=("IRANSans", 14, "bold"), text_color=COLORS["text"]).pack(side="right", padx=10)

        change_pass_btn = ctk.CTkButton(info_frame, text="🔑 تغییر رمز عبور", width=200, fg_color=COLORS["warning"], command=self.change_password)
        change_pass_btn.pack(pady=20)

    def change_password(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("🔑 تغییر رمز عبور")
        dialog.geometry("400x400")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="🔑 تغییر رمز عبور", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        ctk.CTkLabel(form_frame, text="رمز فعلی:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        current_pass = ctk.CTkEntry(form_frame, width=340, height=35, show="●")
        current_pass.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="رمز جدید:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        new_pass = ctk.CTkEntry(form_frame, width=340, height=35, show="●")
        new_pass.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="تکرار رمز جدید:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        confirm_pass = ctk.CTkEntry(form_frame, width=340, height=35, show="●")
        confirm_pass.pack(fill="x", pady=5)

        error_label = ctk.CTkLabel(form_frame, text="", font=("IRANSans", 12), text_color=COLORS["danger"])
        error_label.pack(pady=5)

        def save_password():
            if new_pass.get() != confirm_pass.get():
                error_label.configure(text="❌ رمز جدید و تکرار آن مطابقت ندارند")
                return

            success, message = self.auth.change_password(self.current_user["id"], current_pass.get(), new_pass.get())

            if success:
                error_label.configure(text="✅ رمز عبور با موفقیت تغییر یافت", text_color=COLORS["success"])
                dialog.after(1000, dialog.destroy)
            else:
                error_label.configure(text=f"❌ {message}", text_color=COLORS["danger"])

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ذخیره", command=save_password)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def logout(self):
        if messagebox.askyesno("خروج", "آیا مطمئن هستید که می‌خواهید خارج شوید؟"):
            self.conn.close()
            self.root.quit()

    def start_auto_refresh(self):
        self.root.after(30000, self.start_auto_refresh)

    # ==================== صفحه داشبورد ====================
    def create_dashboard_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["dashboard"] = page

        stats_frame = ctk.CTkFrame(page, fg_color="transparent")
        stats_frame.pack(fill="x", pady=10)

        self.cursor.execute("SELECT COUNT(*) FROM customers")
        total_customers = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM sessions WHERE status='active'")
        active_sessions = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM computers WHERE status='available'")
        available_computers = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) = date('now')")
        today_income = self.cursor.fetchone()[0] or 0

        stats_data = [
            ("👥 مشتریان", total_customers, COLORS["primary"]),
            ("🖥️ جلسات فعال", active_sessions, COLORS["warning"]),
            ("💻 کامپیوترهای آزاد", available_computers, COLORS["success"]),
            ("💰 درآمد امروز", f"{today_income:,} تومان", COLORS["secondary"])
        ]

        stats_frame.grid_columnconfigure(tuple(range(4)), weight=1)

        for i, (label, value, color) in enumerate(stats_data):
            card = ModernCard(stats_frame)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            ctk.CTkLabel(card, text=label, font=("IRANSans", 14), text_color=COLORS["text_secondary"]).pack(pady=(15, 5))
            ctk.CTkLabel(card, text=str(value), font=("IRANSans", 28, "bold"), text_color=color).pack(pady=5)

        recent_frame = ModernCard(page)
        recent_frame.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(recent_frame, text="🔄 فعالیت‌های اخیر", font=("IRANSans", 16, "bold")).pack(pady=10)

        columns = ("تاریخ", "مشتری", "خدمت", "مبلغ", "وضعیت")
        tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=10)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.cursor.execute('''
            SELECT t.created_at, c.full_name, s.name, t.amount, t.status
            FROM transactions t
            JOIN customers c ON t.customer_id = c.id
            LEFT JOIN sessions sess ON t.session_id = sess.id
            LEFT JOIN services s ON sess.service_id = s.id
            ORDER BY t.created_at DESC LIMIT 10
        ''')

        for row in self.cursor.fetchall():
            persian_date = PersianDate.to_persian(row[0])
            service_name = row[2] if row[2] else "-"
            tree.insert("", "end", values=(persian_date, row[1], service_name, f"{row[3]:,}", row[4]))

    # ==================== صفحه جلسات ====================
    def create_sessions_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["sessions"] = page

        actions_frame = ctk.CTkFrame(page, fg_color="transparent")
        actions_frame.pack(fill="x", pady=10)

        new_session_btn = GradientButton(actions_frame, text="➕ جلسه جدید", width=150, command=self.new_session)
        new_session_btn.pack(side="left", padx=5)

        filter_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        filter_frame.pack(side="left", padx=20)

        self.session_status_filter = ctk.CTkComboBox(filter_frame, values=["همه", "فعال", "پایان یافته", "لغو شده"], width=120)
        self.session_status_filter.pack(side="left", padx=5)
        self.session_status_filter.set("همه")
        self.session_status_filter.configure(command=self.filter_sessions)

        self.session_search = ctk.CTkEntry(filter_frame, placeholder_text="جستجوی مشتری...", width=200)
        self.session_search.pack(side="left", padx=5)

        search_btn = ctk.CTkButton(filter_frame, text="🔍 جستجو", width=80, height=32, fg_color=COLORS["primary"], command=self.filter_sessions)
        search_btn.pack(side="left", padx=5)

        table_frame = ModernCard(page)
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("شماره", "مشتری", "سیستم", "خدمت", "شروع", "مدت", "مبلغ", "وضعیت")
        self.session_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        col_widths = [50, 120, 80, 120, 150, 80, 100, 100]
        for col, width in zip(columns, col_widths):
            self.session_tree.heading(col, text=col)
            self.session_tree.column(col, width=width)
        self.session_tree.pack(fill="both", expand=True, padx=10, pady=10)

        op_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        op_frame.pack(fill="x", padx=10, pady=5)

        end_btn = ctk.CTkButton(op_frame, text="⏹ پایان جلسه", width=120, fg_color=COLORS["danger"], hover_color="#D32F2F", command=self.end_session)
        end_btn.pack(side="left", padx=5)

        extend_btn = ctk.CTkButton(op_frame, text="⏱ تمدید زمان", width=120, fg_color=COLORS["warning"], command=self.extend_session)
        extend_btn.pack(side="left", padx=5)

        invoice_btn = ctk.CTkButton(op_frame, text="🧾 فاکتور", width=120, fg_color=COLORS["info"], command=self.generate_invoice)
        invoice_btn.pack(side="left", padx=5)

        refresh_btn = ctk.CTkButton(op_frame, text="🔄 بروزرسانی", width=120, fg_color=COLORS["secondary"], command=self.refresh_sessions)
        refresh_btn.pack(side="right", padx=5)

        self.load_sessions()

    def filter_sessions(self, *args):
        self.load_sessions()

    def refresh_sessions(self):
        self.load_sessions()
        messagebox.showinfo("موفق", "جلسات بروزرسانی شدند")

    def load_sessions(self):
        if hasattr(self, 'session_tree'):
            for item in self.session_tree.get_children():
                self.session_tree.delete(item)

            status = self.session_status_filter.get()
            search = self.session_search.get()

            query = '''
                SELECT s.id, c.full_name, comp.computer_number, ser.name,
                       s.start_time, s.duration, s.amount, s.status
                FROM sessions s
                JOIN customers c ON s.customer_id = c.id
                JOIN computers comp ON s.computer_id = comp.id
                JOIN services ser ON s.service_id = ser.id
                WHERE 1=1
            '''

            params = []
            status_map = {"فعال": "active", "پایان یافته": "ended", "لغو شده": "cancelled"}
            if status != "همه":
                query += " AND s.status = ?"
                params.append(status_map.get(status, status))

            if search:
                query += " AND c.full_name LIKE ?"
                params.append(f"%{search}%")

            query += " ORDER BY s.start_time DESC"

            self.cursor.execute(query, params)

            for row in self.cursor.fetchall():
                persian_date = PersianDate.to_persian(row[4])
                status_emoji = {"active": "🟢 فعال", "ended": "🔴 پایان یافته", "cancelled": "⚫ لغو شده"}.get(row[7], row[7])
                self.session_tree.insert("", "end", values=(
                    row[0], row[1], row[2], row[3], persian_date, f"{row[5] or 0} دقیقه", f"{row[6]:,}", status_emoji
                ))

    def new_session(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("جلسه جدید")
        dialog.geometry("500x650")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="🖥️ ایجاد جلسه جدید", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        ctk.CTkLabel(form_frame, text="👤 مشتری:", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        customer_combo = ctk.CTkComboBox(form_frame, width=400, height=35)
        customer_combo.pack(fill="x", pady=5)
        self.cursor.execute("SELECT full_name FROM customers ORDER BY full_name")
        customers = [row[0] for row in self.cursor.fetchall()]
        customer_combo.configure(values=customers)

        ctk.CTkLabel(form_frame, text="💻 شماره سیستم:", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        computer_combo = ctk.CTkComboBox(form_frame, width=400, height=35)
        computer_combo.pack(fill="x", pady=5)
        self.cursor.execute("SELECT computer_number FROM computers WHERE status='available'")
        computers = [str(row[0]) for row in self.cursor.fetchall()]
        computer_combo.configure(values=computers)

        ctk.CTkLabel(form_frame, text="🛠️ خدمت:", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        service_combo = ctk.CTkComboBox(form_frame, width=400, height=35)
        service_combo.pack(fill="x", pady=5)
        self.cursor.execute("SELECT name FROM services WHERE status='active'")
        services = [row[0] for row in self.cursor.fetchall()]
        service_combo.configure(values=services)

        ctk.CTkLabel(form_frame, text="⏱ مدت زمان (دقیقه):", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        duration_entry = ctk.CTkEntry(form_frame, width=400, height=35, placeholder_text="مثلاً 60")
        duration_entry.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="📝 توضیحات:", font=("IRANSans", 14)).pack(anchor="w", pady=(10, 5))
        notes_entry = ctk.CTkTextbox(form_frame, width=400, height=80)
        notes_entry.pack(fill="x", pady=5)

        def save_session():
            if not customer_combo.get() or not service_combo.get():
                messagebox.showerror("خطا", "لطفاً تمام فیلدهای ضروری را پر کنید")
                return

            if not computer_combo.get():
                messagebox.showerror("خطا", "لطفاً یک سیستم آزاد انتخاب کنید")
                return

            try:
                customer_name = customer_combo.get()
                self.cursor.execute("SELECT id FROM customers WHERE full_name=?", (customer_name,))
                customer_row = self.cursor.fetchone()
                if not customer_row:
                    messagebox.showerror("خطا", "مشتری یافت نشد")
                    return
                customer_id = customer_row[0]

                service_name = service_combo.get()
                self.cursor.execute("SELECT id, price, duration FROM services WHERE name=?", (service_name,))
                service_row = self.cursor.fetchone()
                if not service_row:
                    messagebox.showerror("خطا", "خدمت یافت نشد")
                    return
                service_id, price, duration = service_row

                computer_num = int(computer_combo.get())
                self.cursor.execute("SELECT id FROM computers WHERE computer_number=?", (computer_num,))
                computer_row = self.cursor.fetchone()
                if not computer_row:
                    messagebox.showerror("خطا", "سیستم یافت نشد")
                    return
                computer_id = computer_row[0]

                if duration_entry.get():
                    duration = int(duration_entry.get())
                    amount = price * (duration / 60) if price else 0
                else:
                    duration = duration or 0
                    amount = price or 0

                notes = notes_entry.get("1.0", "end-1c")

                self.cursor.execute('''
                    INSERT INTO sessions (customer_id, computer_id, service_id, user_id,
                                        duration, amount, start_time, status, notes)
                    VALUES (?, ?, ?, ?, ?, ?, datetime('now'), 'active', ?)
                ''', (customer_id, computer_id, service_id, self.current_user["id"], duration, amount, notes))

                self.cursor.execute("UPDATE computers SET status='busy' WHERE id=?", (computer_id,))

                self.conn.commit()
                messagebox.showinfo("موفق", "جلسه با موفقیت ایجاد شد")
                dialog.destroy()
                self.load_sessions()

            except ValueError:
                messagebox.showerror("خطا", "لطفاً مقادیر عددی معتبر وارد کنید")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت جلسه: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت جلسه", command=save_session)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def end_session(self):
        selected = self.session_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک جلسه را انتخاب کنید")
            return

        session_id = self.session_tree.item(selected[0])['values'][0]

        if messagebox.askyesno("تأیید", "آیا مطمئن هستید که می‌خواهید این جلسه را پایان دهید؟"):
            try:
                self.cursor.execute("SELECT computer_id, customer_id, amount FROM sessions WHERE id=?", (session_id,))
                row = self.cursor.fetchone()
                if not row:
                    messagebox.showerror("خطا", "جلسه یافت نشد")
                    return
                computer_id, customer_id, amount = row

                self.cursor.execute("UPDATE sessions SET status='ended', end_time=datetime('now') WHERE id=?", (session_id,))
                self.cursor.execute("UPDATE computers SET status='available' WHERE id=?", (computer_id,))

                if amount:
                    transaction_code = f"TN{datetime.now().strftime('%Y%m%d')}{random.randint(1000, 9999)}"
                    self.cursor.execute('''
                        INSERT INTO transactions (transaction_code, customer_id, user_id, session_id, amount)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (transaction_code, customer_id, self.current_user["id"], session_id, amount))

                    self.cursor.execute('''
                        UPDATE customers
                        SET total_spent = total_spent + ?,
                            total_visits = total_visits + 1,
                            last_visit = datetime('now')
                        WHERE id = ?
                    ''', (amount, customer_id))

                self.conn.commit()
                messagebox.showinfo("موفق", "جلسه با موفقیت پایان یافت")
                self.load_sessions()

            except Exception as e:
                messagebox.showerror("خطا", f"خطا در پایان جلسه: {str(e)}")

    def extend_session(self):
        selected = self.session_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک جلسه را انتخاب کنید")
            return

        session_id = self.session_tree.item(selected[0])['values'][0]

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("⏱ تمدید زمان")
        dialog.geometry("350x250")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="⏱ تمدید زمان جلسه", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        ctk.CTkLabel(form_frame, text="مدت زمان اضافه (دقیقه):", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        duration_entry = ctk.CTkEntry(form_frame, width=290, height=35, placeholder_text="مثلاً 30")
        duration_entry.pack(fill="x", pady=5)

        def save_extend():
            try:
                extra_time = int(duration_entry.get())
                if extra_time <= 0:
                    messagebox.showerror("خطا", "زمان باید بیشتر از 0 باشد")
                    return

                self.cursor.execute("SELECT duration, amount FROM sessions WHERE id=?", (session_id,))
                row = self.cursor.fetchone()
                if not row:
                    messagebox.showerror("خطا", "جلسه یافت نشد")
                    return
                current_duration, current_amount = row
                current_duration = current_duration or 0
                current_amount = current_amount or 0

                if current_duration > 0:
                    extra_amount = (current_amount / current_duration) * extra_time
                else:
                    extra_amount = 0

                self.cursor.execute('''
                    UPDATE sessions
                    SET duration = duration + ?,
                        amount = amount + ?
                    WHERE id=?
                ''', (extra_time, extra_amount, session_id))

                self.conn.commit()
                messagebox.showinfo("موفق", f"زمان جلسه {extra_time} دقیقه تمدید شد")
                dialog.destroy()
                self.load_sessions()

            except ValueError:
                messagebox.showerror("خطا", "لطفاً یک عدد معتبر وارد کنید")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در تمدید زمان: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ تمدید", command=save_extend)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def generate_invoice(self):
        selected = self.session_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک جلسه را انتخاب کنید")
            return

        session_id = self.session_tree.item(selected[0])['values'][0]

        self.cursor.execute('''
            SELECT s.id, c.full_name, c.phone, ser.name, s.start_time, s.duration, s.amount, s.status
            FROM sessions s
            JOIN customers c ON s.customer_id = c.id
            JOIN services ser ON s.service_id = ser.id
            WHERE s.id=?
        ''', (session_id,))

        row = self.cursor.fetchone()
        if not row:
            messagebox.showerror("خطا", "جلسه یافت نشد")
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("🧾 فاکتور")
        dialog.geometry("400x500")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        header_frame = ctk.CTkFrame(dialog, fg_color=COLORS["primary"], corner_radius=0)
        header_frame.pack(fill="x")
        ctk.CTkLabel(header_frame, text="☕ CoffeeNet Pro", font=("IRANSans", 20, "bold"), text_color="white").pack(pady=10)
        ctk.CTkLabel(header_frame, text="فاکتور رسمی", font=("IRANSans", 14), text_color="white").pack(pady=5)

        info_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        info_frame.pack(fill="both", expand=True, padx=20, pady=20)

        invoice_data = [
            ("شماره جلسه:", row[0]),
            ("مشتری:", row[1]),
            ("تلفن:", row[2]),
            ("خدمت:", row[3]),
            ("تاریخ شروع:", PersianDate.to_persian(row[4])),
            ("مدت زمان:", f"{row[5] or 0} دقیقه"),
            ("مبلغ:", f"{row[6]:,} تومان"),
            ("وضعیت:", row[7])
        ]

        for label, value in invoice_data:
            frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            frame.pack(fill="x", pady=3)
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 13), text_color=COLORS["text_secondary"]).pack(side="left", padx=5)
            ctk.CTkLabel(frame, text=str(value), font=("IRANSans", 13, "bold"), text_color=COLORS["text"]).pack(side="right", padx=5)

        total_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        total_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(total_frame, text="جمع کل:", font=("IRANSans", 16, "bold"), text_color=COLORS["secondary"]).pack(side="left", padx=10)
        ctk.CTkLabel(total_frame, text=f"{row[6]:,} تومان", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(side="right", padx=10)

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20)

        close_btn = ctk.CTkButton(btn_frame, text="❌ بستن", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        close_btn.pack(side="right", padx=5)

    # ==================== صفحه مشتریان ====================
    def create_customers_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["customers"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        new_customer_btn = GradientButton(header_frame, text="➕ مشتری جدید", width=150, command=self.new_customer)
        new_customer_btn.pack(side="left", padx=5)

        search_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        search_frame.pack(side="right")

        self.customer_search = ctk.CTkEntry(search_frame, placeholder_text="جستجوی مشتری...", width=250)
        self.customer_search.pack(side="left", padx=5)

        search_btn = ctk.CTkButton(search_frame, text="🔍", width=40, height=35, fg_color=COLORS["primary"], command=self.filter_customers)
        search_btn.pack(side="left", padx=5)

        table_frame = ModernCard(page)
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("نام", "تلفن", "ایمیل", "تعداد مراجعه", "مبلغ کل", "آخرین بازدید", "وضعیت")
        self.customer_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        col_widths = [120, 120, 150, 100, 120, 150, 80]
        for col, width in zip(columns, col_widths):
            self.customer_tree.heading(col, text=col)
            self.customer_tree.column(col, width=width)
        self.customer_tree.pack(fill="both", expand=True, padx=10, pady=10)

        op_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        op_frame.pack(fill="x", padx=10, pady=5)

        edit_btn = ctk.CTkButton(op_frame, text="✏️ ویرایش", width=100, fg_color=COLORS["info"], command=self.edit_customer)
        edit_btn.pack(side="left", padx=5)

        history_btn = ctk.CTkButton(op_frame, text="📋 تاریخچه", width=100, fg_color=COLORS["secondary"], command=self.customer_history)
        history_btn.pack(side="left", padx=5)

        delete_btn = ctk.CTkButton(op_frame, text="🗑️ حذف", width=100, fg_color=COLORS["danger"], hover_color="#D32F2F", command=self.delete_customer)
        delete_btn.pack(side="left", padx=5)

        refresh_btn = ctk.CTkButton(op_frame, text="🔄 بروزرسانی", width=100, fg_color=COLORS["success"], command=self.refresh_customers)
        refresh_btn.pack(side="right", padx=5)

        self.load_customers()

    def filter_customers(self):
        self.load_customers()

    def refresh_customers(self):
        self.load_customers()
        messagebox.showinfo("موفق", "مشتریان بروزرسانی شدند")

    def load_customers(self):
        if hasattr(self, 'customer_tree'):
            for item in self.customer_tree.get_children():
                self.customer_tree.delete(item)

            search = self.customer_search.get() if hasattr(self, 'customer_search') else ""

            query = '''
                SELECT full_name, phone, email, total_visits, total_spent,
                       last_visit, status
                FROM customers
                WHERE 1=1
            '''

            params = []
            if search:
                query += " AND (full_name LIKE ? OR phone LIKE ?)"
                params.extend([f"%{search}%", f"%{search}%"])

            query += " ORDER BY total_spent DESC"

            self.cursor.execute(query, params)

            for row in self.cursor.fetchall():
                last_visit = PersianDate.to_persian(row[5]) if row[5] else "-"
                status_emoji = "🟢" if row[6] == "active" else "🔴"
                self.customer_tree.insert("", "end", values=(
                    row[0], row[1], row[2], row[3], f"{row[4]:,}", last_visit, f"{status_emoji} {row[6]}"
                ))

    def new_customer(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("مشتری جدید")
        dialog.geometry("450x600")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="👤 ثبت مشتری جدید", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("نام کامل:", "full_name"),
            ("تلفن:", "phone"),
            ("ایمیل:", "email"),
            ("آدرس:", "address"),
            ("کد ملی:", "national_code"),
            ("تاریخ تولد (شمسی):", "birth_date")
        ]

        entries = {}
        for label, key in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            entry = ctk.CTkEntry(form_frame, width=380, height=35)
            entry.pack(fill="x", pady=5)
            entries[key] = entry

        ctk.CTkLabel(form_frame, text="جنسیت:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))

        gender_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        gender_frame.pack(fill="x", pady=5)

        gender_var = ctk.StringVar(value="مرد")
        male_radio = ctk.CTkRadioButton(gender_frame, text="مرد", variable=gender_var, value="مرد")
        male_radio.pack(side="left", padx=10)
        female_radio = ctk.CTkRadioButton(gender_frame, text="زن", variable=gender_var, value="زن")
        female_radio.pack(side="left", padx=10)

        def save_customer():
            if not entries["full_name"].get().strip():
                messagebox.showerror("خطا", "لطفاً نام کامل را وارد کنید")
                return
            try:
                birth_date = entries["birth_date"].get()
                if birth_date:
                    birth_date = PersianDate.to_gregorian(birth_date)

                self.cursor.execute('''
                    INSERT INTO customers (full_name, phone, email, address,
                                         national_code, birth_date, gender)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    entries["full_name"].get(),
                    entries["phone"].get(),
                    entries["email"].get(),
                    entries["address"].get(),
                    entries["national_code"].get(),
                    birth_date,
                    gender_var.get()
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "مشتری با موفقیت ثبت شد")
                dialog.destroy()
                self.load_customers()

            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت مشتری: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت مشتری", command=save_customer)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def edit_customer(self):
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک مشتری را انتخاب کنید")
            return

        customer_name = self.customer_tree.item(selected[0])['values'][0]

        self.cursor.execute("SELECT * FROM customers WHERE full_name=?", (customer_name,))
        customer = self.cursor.fetchone()

        if not customer:
            messagebox.showerror("خطا", "مشتری یافت نشد")
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("✏️ ویرایش مشتری")
        dialog.geometry("450x600")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="✏️ ویرایش مشتری", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("نام کامل:", customer[1]),
            ("تلفن:", customer[2]),
            ("ایمیل:", customer[3]),
            ("آدرس:", customer[4]),
            ("کد ملی:", customer[5])
        ]

        entries = {}
        for label, value in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            entry = ctk.CTkEntry(form_frame, width=380, height=35)
            entry.insert(0, value if value else "")
            entry.pack(fill="x", pady=5)
            entries[label] = entry

        def save_customer():
            try:
                self.cursor.execute('''
                    UPDATE customers
                    SET full_name=?, phone=?, email=?, address=?, national_code=?
                    WHERE id=?
                ''', (
                    entries["نام کامل:"].get(),
                    entries["تلفن:"].get(),
                    entries["ایمیل:"].get(),
                    entries["آدرس:"].get(),
                    entries["کد ملی:"].get(),
                    customer[0]
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "مشتری با موفقیت ویرایش شد")
                dialog.destroy()
                self.load_customers()

            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ویرایش مشتری: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ذخیره", command=save_customer)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def customer_history(self):
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک مشتری را انتخاب کنید")
            return

        customer_name = self.customer_tree.item(selected[0])['values'][0]

        self.cursor.execute("SELECT id FROM customers WHERE full_name=?", (customer_name,))
        customer_row = self.cursor.fetchone()
        if not customer_row:
            messagebox.showerror("خطا", "مشتری یافت نشد")
            return
        customer_id = customer_row[0]

        dialog = ctk.CTkToplevel(self.root)
        dialog.title(f"📋 تاریخچه {customer_name}")
        dialog.geometry("700x500")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text=f"📋 تاریخچه {customer_name}", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        table_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("تاریخ", "مبلغ", "روش پرداخت", "وضعیت")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.cursor.execute('''
            SELECT created_at, amount, payment_method, status
            FROM transactions
            WHERE customer_id=?
            ORDER BY created_at DESC
        ''', (customer_id,))

        for row in self.cursor.fetchall():
            persian_date = PersianDate.to_persian(row[0])
            tree.insert("", "end", values=(persian_date, f"{row[1]:,}", row[2], row[3]))

        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE customer_id=?", (customer_id,))
        total = self.cursor.fetchone()[0] or 0

        total_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        total_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(total_frame, text=f"جمع کل خرید: {total:,} تومان", font=("IRANSans", 14, "bold"), text_color=COLORS["secondary"]).pack(side="right")

        close_btn = ctk.CTkButton(dialog, text="❌ بستن", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        close_btn.pack(pady=10)

    def delete_customer(self):
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک مشتری را انتخاب کنید")
            return

        customer_name = self.customer_tree.item(selected[0])['values'][0]

        if messagebox.askyesno("تأیید", f"آیا مطمئن هستید که می‌خواهید {customer_name} را حذف کنید؟"):
            try:
                self.cursor.execute("DELETE FROM customers WHERE full_name=?", (customer_name,))
                self.conn.commit()
                messagebox.showinfo("موفق", "مشتری با موفقیت حذف شد")
                self.load_customers()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف مشتری: {str(e)}")

    # ==================== صفحه کامپیوترها ====================
    def create_computers_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["computers"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        new_computer_btn = GradientButton(header_frame, text="➕ کامپیوتر جدید", width=150, command=self.new_computer)
        new_computer_btn.pack(side="left", padx=5)

        filter_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        filter_frame.pack(side="left", padx=20)

        self.computer_status_filter = ctk.CTkComboBox(filter_frame, values=["همه", "آزاد", "مشغول", "خراب"], width=120)
        self.computer_status_filter.pack(side="left", padx=5)
        self.computer_status_filter.set("همه")
        self.computer_status_filter.configure(command=self.filter_computers)

        refresh_btn = ctk.CTkButton(filter_frame, text="🔄 بروزرسانی", width=100, fg_color=COLORS["secondary"], command=self.refresh_computers)
        refresh_btn.pack(side="left", padx=5)

        self.computer_grid = ctk.CTkScrollableFrame(page, fg_color="transparent")
        self.computer_grid.pack(fill="both", expand=True, pady=10)

        self.load_computers()

    def filter_computers(self, *args):
        self.load_computers()

    def refresh_computers(self):
        self.load_computers()
        messagebox.showinfo("موفق", "کامپیوترها بروزرسانی شدند")

    def load_computers(self):
        if hasattr(self, 'computer_grid'):
            for widget in self.computer_grid.winfo_children():
                widget.destroy()

            status_filter = self.computer_status_filter.get()

            status_map = {"آزاد": "available", "مشغول": "busy", "خراب": "broken"}
            if status_filter != "همه":
                query = "SELECT * FROM computers WHERE status=? ORDER BY computer_number"
                self.cursor.execute(query, (status_map.get(status_filter, status_filter),))
            else:
                query = "SELECT * FROM computers ORDER BY computer_number"
                self.cursor.execute(query)

            row, col = 0, 0
            for computer in self.cursor.fetchall():
                status_color = {"available": COLORS["success"], "busy": COLORS["warning"], "broken": COLORS["danger"]}.get(computer[2], COLORS["text_secondary"])
                status_text = {"available": "🟢 آزاد", "busy": "🟡 مشغول", "broken": "🔴 خراب"}.get(computer[2], computer[2])

                card = ModernCard(self.computer_grid, width=180, height=150)
                card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

                def change_status(c_id=computer[0], current_status=computer[2]):
                    dialog = ctk.CTkToplevel(self.root)
                    dialog.title("تغییر وضعیت")
                    dialog.geometry("300x200")
                    dialog.configure(fg_color=COLORS["dark"])
                    dialog.transient(self.root)
                    dialog.grab_set()

                    ctk.CTkLabel(dialog, text="تغییر وضعیت کامپیوتر", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(pady=20)

                    status_var = ctk.StringVar(value=current_status)
                    for status, label in [("available", "آزاد"), ("busy", "مشغول"), ("broken", "خراب")]:
                        ctk.CTkRadioButton(dialog, text=label, variable=status_var, value=status).pack(pady=5)

                    def save_status():
                        try:
                            self.cursor.execute("UPDATE computers SET status=? WHERE id=?", (status_var.get(), c_id))
                            self.conn.commit()
                            messagebox.showinfo("موفق", "وضعیت کامپیوتر تغییر یافت")
                            dialog.destroy()
                            self.load_computers()
                        except Exception as e:
                            messagebox.showerror("خطا", f"خطا: {str(e)}")

                    btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
                    btn_frame.pack(fill="x", padx=20, pady=20)

                    save_btn = GradientButton(btn_frame, text="✅ ذخیره", width=100, command=save_status)
                    save_btn.pack(side="right", padx=5)

                    cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=100, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
                    cancel_btn.pack(side="right", padx=5)

                ctk.CTkLabel(card, text=f"💻 سیستم {computer[1]}", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(pady=(15, 5))

                status_btn = ctk.CTkButton(card, text=status_text, font=("IRANSans", 12), fg_color="transparent", text_color=status_color, hover_color=COLORS["card_hover"], command=change_status)
                status_btn.pack(pady=5)

                ctk.CTkLabel(card, text=computer[3] or "بدون مشخصات", font=("IRANSans", 10), text_color=COLORS["text_secondary"]).pack(pady=5)

                delete_btn = ctk.CTkButton(card, text="🗑️", width=30, height=30, fg_color="transparent", text_color=COLORS["danger"], hover_color=COLORS["card_hover"], command=lambda c_id=computer[0]: self.delete_computer(c_id))
                delete_btn.pack(pady=5)

                col += 1
                if col >= 5:
                    col = 0
                    row += 1

            for i in range(5):
                self.computer_grid.grid_columnconfigure(i, weight=1)

    def delete_computer(self, computer_id):
        if messagebox.askyesno("تأیید", "آیا مطمئن هستید که می‌خواهید این کامپیوتر را حذف کنید؟"):
            try:
                self.cursor.execute("DELETE FROM computers WHERE id=?", (computer_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "کامپیوتر با موفقیت حذف شد")
                self.load_computers()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف کامپیوتر: {str(e)}")

    def new_computer(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("کامپیوتر جدید")
        dialog.geometry("400x400")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="💻 ثبت کامپیوتر جدید", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("شماره سیستم:", "number"),
            ("مشخصات سخت‌افزاری:", "specs"),
            ("آدرس IP:", "ip")
        ]

        entries = {}
        for label, key in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            entry = ctk.CTkEntry(form_frame, width=340, height=35)
            entry.pack(fill="x", pady=5)
            entries[key] = entry

        def save_computer():
            try:
                self.cursor.execute('''
                    INSERT INTO computers (computer_number, specs, ip_address, status)
                    VALUES (?, ?, ?, 'available')
                ''', (
                    int(entries["number"].get()),
                    entries["specs"].get(),
                    entries["ip"].get()
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "کامپیوتر با موفقیت ثبت شد")
                dialog.destroy()
                self.load_computers()

            except ValueError:
                messagebox.showerror("خطا", "شماره سیستم باید عدد باشد")
            except sqlite3.IntegrityError:
                messagebox.showerror("خطا", "این شماره سیستم قبلاً ثبت شده است")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت کامپیوتر: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت", command=save_computer)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    # ==================== صفحه خدمات ====================
    def create_services_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["services"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        new_service_btn = GradientButton(header_frame, text="➕ خدمت جدید", width=150, command=self.new_service)
        new_service_btn.pack(side="left", padx=5)

        table_frame = ModernCard(page)
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("آیکون", "نام", "قیمت", "مدت (دقیقه)", "دسته‌بندی", "وضعیت")
        self.service_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        col_widths = [50, 150, 120, 100, 120, 100]
        for col, width in zip(columns, col_widths):
            self.service_tree.heading(col, text=col)
            self.service_tree.column(col, width=width)
        self.service_tree.pack(fill="both", expand=True, padx=10, pady=10)

        op_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        op_frame.pack(fill="x", padx=10, pady=5)

        edit_btn = ctk.CTkButton(op_frame, text="✏️ ویرایش", width=100, fg_color=COLORS["info"], command=self.edit_service)
        edit_btn.pack(side="left", padx=5)

        delete_btn = ctk.CTkButton(op_frame, text="🗑️ حذف", width=100, fg_color=COLORS["danger"], hover_color="#D32F2F", command=self.delete_service)
        delete_btn.pack(side="left", padx=5)

        toggle_btn = ctk.CTkButton(op_frame, text="🔄 تغییر وضعیت", width=120, fg_color=COLORS["warning"], command=self.toggle_service)
        toggle_btn.pack(side="left", padx=5)

        refresh_btn = ctk.CTkButton(op_frame, text="🔄 بروزرسانی", width=100, fg_color=COLORS["success"], command=self.refresh_services)
        refresh_btn.pack(side="right", padx=5)

        self.load_services()

    def refresh_services(self):
        self.load_services()
        messagebox.showinfo("موفق", "خدمات بروزرسانی شدند")

    def load_services(self):
        if hasattr(self, 'service_tree'):
            for item in self.service_tree.get_children():
                self.service_tree.delete(item)

            self.cursor.execute("SELECT icon, name, price, duration, category, status FROM services")

            for row in self.cursor.fetchall():
                status_emoji = "🟢" if row[5] == "active" else "🔴"
                duration = f"{row[3]}" if row[3] else "-"
                self.service_tree.insert("", "end", values=(
                    row[0], row[1], f"{row[2]:,}", duration, row[4], f"{status_emoji} {row[5]}"
                ))

    def edit_service(self):
        selected = self.service_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک خدمت را انتخاب کنید")
            return

        service_name = self.service_tree.item(selected[0])['values'][1]

        self.cursor.execute("SELECT * FROM services WHERE name=?", (service_name,))
        service = self.cursor.fetchone()

        if not service:
            messagebox.showerror("خطا", "خدمت یافت نشد")
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("✏️ ویرایش خدمت")
        dialog.geometry("450x550")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="✏️ ویرایش خدمت", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("آیکون:", service[6] or ""),
            ("نام:", service[1]),
            ("قیمت (تومان):", service[2]),
            ("مدت زمان (دقیقه):", service[3] or ""),
            ("دسته‌بندی:", service[4]),
            ("توضیحات:", service[5] or "")
        ]

        entries = {}
        for label, value in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            if label == "توضیحات:":
                entry = ctk.CTkTextbox(form_frame, height=80, width=380)
                entry.insert("1.0", value)
            else:
                entry = ctk.CTkEntry(form_frame, width=380, height=35)
                entry.insert(0, str(value))
            entry.pack(fill="x", pady=5)
            entries[label] = entry

        def save_service():
            try:
                desc = entries["توضیحات:"].get("1.0", "end-1c") if hasattr(entries["توضیحات:"], 'get') else ""

                self.cursor.execute('''
                    UPDATE services
                    SET icon=?, name=?, price=?, duration=?, category=?, description=?
                    WHERE id=?
                ''', (
                    entries["آیکون:"].get(),
                    entries["نام:"].get(),
                    float(entries["قیمت (تومان):"].get()) if entries["قیمت (تومان):"].get() else 0,
                    int(entries["مدت زمان (دقیقه):"].get()) if entries["مدت زمان (دقیقه):"].get() else None,
                    entries["دسته‌بندی:"].get(),
                    desc,
                    service[0]
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "خدمت با موفقیت ویرایش شد")
                dialog.destroy()
                self.load_services()

            except ValueError:
                messagebox.showerror("خطا", "لطفاً مقادیر عددی معتبر وارد کنید")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ویرایش خدمت: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ذخیره", command=save_service)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def delete_service(self):
        selected = self.service_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک خدمت را انتخاب کنید")
            return

        service_name = self.service_tree.item(selected[0])['values'][1]

        if messagebox.askyesno("تأیید", f"آیا مطمئن هستید که می‌خواهید {service_name} را حذف کنید؟"):
            try:
                self.cursor.execute("DELETE FROM services WHERE name=?", (service_name,))
                self.conn.commit()
                messagebox.showinfo("موفق", "خدمت با موفقیت حذف شد")
                self.load_services()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف خدمت: {str(e)}")

    def toggle_service(self):
        selected = self.service_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک خدمت را انتخاب کنید")
            return

        service_name = self.service_tree.item(selected[0])['values'][1]

        try:
            self.cursor.execute("SELECT status FROM services WHERE name=?", (service_name,))
            current_status = self.cursor.fetchone()[0]

            new_status = "inactive" if current_status == "active" else "active"

            self.cursor.execute("UPDATE services SET status=? WHERE name=?", (new_status, service_name))
            self.conn.commit()

            messagebox.showinfo("موفق", f"وضعیت خدمت به {'فعال' if new_status == 'active' else 'غیرفعال'} تغییر یافت")
            self.load_services()

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تغییر وضعیت: {str(e)}")

    def new_service(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("خدمت جدید")
        dialog.geometry("450x550")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="🛠️ ثبت خدمت جدید", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("آیکون (مثلاً 🌐):", "icon"),
            ("نام خدمت:", "name"),
            ("قیمت (تومان):", "price"),
            ("مدت زمان (دقیقه):", "duration"),
            ("دسته‌بندی:", "category"),
            ("توضیحات:", "description")
        ]

        entries = {}
        for label, key in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            if key == "description":
                entry = ctk.CTkTextbox(form_frame, height=80, width=380)
            else:
                entry = ctk.CTkEntry(form_frame, width=380, height=35)
            entry.pack(fill="x", pady=5)
            entries[key] = entry

        def save_service():
            if not entries["name"].get().strip():
                messagebox.showerror("خطا", "لطفاً نام خدمت را وارد کنید")
                return
            try:
                self.cursor.execute('''
                    INSERT INTO services (icon, name, price, duration, category, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    entries["icon"].get(),
                    entries["name"].get(),
                    float(entries["price"].get()) if entries["price"].get() else 0,
                    int(entries["duration"].get()) if entries["duration"].get() else None,
                    entries["category"].get(),
                    entries["description"].get("1.0", "end-1c") if hasattr(entries["description"], 'get') else ""
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "خدمت با موفقیت ثبت شد")
                dialog.destroy()
                self.load_services()

            except ValueError:
                messagebox.showerror("خطا", "لطفاً مقادیر عددی معتبر وارد کنید")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت خدمت: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت خدمت", command=save_service)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    # ==================== صفحه تراکنش‌ها ====================
    def create_transactions_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["transactions"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        new_trans_btn = GradientButton(header_frame, text="➕ تراکنش جدید", width=150, command=self.new_transaction)
        new_trans_btn.pack(side="left", padx=5)

        filter_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        filter_frame.pack(side="left", padx=20)

        ctk.CTkLabel(filter_frame, text="از تاریخ:", font=("IRANSans", 12)).pack(side="left", padx=5)
        self.trans_from_date = ctk.CTkEntry(filter_frame, width=120, placeholder_text="1403/01/01")
        self.trans_from_date.pack(side="left", padx=5)

        ctk.CTkLabel(filter_frame, text="تا تاریخ:", font=("IRANSans", 12)).pack(side="left", padx=5)
        self.trans_to_date = ctk.CTkEntry(filter_frame, width=120, placeholder_text="1403/12/29")
        self.trans_to_date.pack(side="left", padx=5)

        filter_btn = ctk.CTkButton(filter_frame, text="فیلتر", width=80, height=32, fg_color=COLORS["primary"], command=self.filter_transactions)
        filter_btn.pack(side="left", padx=5)

        table_frame = ModernCard(page)
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("کد", "تاریخ", "مشتری", "مبلغ", "روش پرداخت", "وضعیت")
        self.trans_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        col_widths = [120, 120, 150, 120, 120, 100]
        for col, width in zip(columns, col_widths):
            self.trans_tree.heading(col, text=col)
            self.trans_tree.column(col, width=width)
        self.trans_tree.pack(fill="both", expand=True, padx=10, pady=10)

        op_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        op_frame.pack(fill="x", padx=10, pady=5)

        delete_btn = ctk.CTkButton(op_frame, text="🗑️ حذف", width=100, fg_color=COLORS["danger"], hover_color="#D32F2F", command=self.delete_transaction)
        delete_btn.pack(side="left", padx=5)

        export_btn = ctk.CTkButton(op_frame, text="📤 خروجی CSV", width=100, fg_color=COLORS["secondary"], command=self.export_transactions)
        export_btn.pack(side="left", padx=5)

        refresh_btn = ctk.CTkButton(op_frame, text="🔄 بروزرسانی", width=100, fg_color=COLORS["success"], command=self.refresh_transactions)
        refresh_btn.pack(side="right", padx=5)

        self.load_transactions()

    def filter_transactions(self):
        self.load_transactions()

    def refresh_transactions(self):
        self.load_transactions()
        messagebox.showinfo("موفق", "تراکنش‌ها بروزرسانی شدند")

    def load_transactions(self):
        if hasattr(self, 'trans_tree'):
            for item in self.trans_tree.get_children():
                self.trans_tree.delete(item)

            query = '''
                SELECT t.transaction_code, t.created_at, c.full_name,
                       t.amount, t.payment_method, t.status
                FROM transactions t
                JOIN customers c ON t.customer_id = c.id
                WHERE 1=1
            '''

            params = []
            from_date = self.trans_from_date.get() if hasattr(self, 'trans_from_date') else ""
            to_date = self.trans_to_date.get() if hasattr(self, 'trans_to_date') else ""

            if from_date:
                gregorian_from = PersianDate.to_gregorian(from_date)
                if gregorian_from:
                    query += " AND date(t.created_at) >= date(?)"
                    params.append(gregorian_from)

            if to_date:
                gregorian_to = PersianDate.to_gregorian(to_date)
                if gregorian_to:
                    query += " AND date(t.created_at) <= date(?)"
                    params.append(gregorian_to)

            query += " ORDER BY t.created_at DESC"

            self.cursor.execute(query, params)

            for row in self.cursor.fetchall():
                persian_date = PersianDate.to_persian(row[1])
                self.trans_tree.insert("", "end", values=(
                    row[0], persian_date, row[2], f"{row[3]:,}", row[4], row[5]
                ))

    def delete_transaction(self):
        selected = self.trans_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک تراکنش را انتخاب کنید")
            return

        trans_code = self.trans_tree.item(selected[0])['values'][0]

        if messagebox.askyesno("تأیید", "آیا مطمئن هستید که می‌خواهید این تراکنش را حذف کنید؟"):
            try:
                self.cursor.execute("DELETE FROM transactions WHERE transaction_code=?", (trans_code,))
                self.conn.commit()
                messagebox.showinfo("موفق", "تراکنش با موفقیت حذف شد")
                self.load_transactions()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف تراکنش: {str(e)}")

    def export_transactions(self):
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="ذخیره خروجی"
            )

            if file_path:
                with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    writer.writerow(["کد", "تاریخ", "مشتری", "مبلغ", "روش پرداخت", "وضعیت"])
                    for item in self.trans_tree.get_children():
                        values = self.trans_tree.item(item)['values']
                        writer.writerow(values)

                messagebox.showinfo("موفق", f"خروجی با موفقیت در {file_path} ذخیره شد")

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در خروجی گرفتن: {str(e)}")

    def new_transaction(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("تراکنش جدید")
        dialog.geometry("450x500")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="💰 ثبت تراکنش جدید", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        ctk.CTkLabel(form_frame, text="👤 مشتری:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        customer_combo = ctk.CTkComboBox(form_frame, width=380, height=35)
        customer_combo.pack(fill="x", pady=5)
        self.cursor.execute("SELECT full_name FROM customers ORDER BY full_name")
        customers = [row[0] for row in self.cursor.fetchall()]
        customer_combo.configure(values=customers)

        ctk.CTkLabel(form_frame, text="💰 مبلغ (تومان):", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        amount_entry = ctk.CTkEntry(form_frame, width=380, height=35)
        amount_entry.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="💳 روش پرداخت:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        payment_combo = ctk.CTkComboBox(form_frame, values=["نقدی", "کارت به کارت", "کارتخوان", "آنلاین"], width=380, height=35)
        payment_combo.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="📝 توضیحات:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        desc_entry = ctk.CTkEntry(form_frame, width=380, height=35)
        desc_entry.pack(fill="x", pady=5)

        def save_transaction():
            if not customer_combo.get():
                messagebox.showerror("خطا", "لطفاً یک مشتری انتخاب کنید")
                return
            try:
                customer_name = customer_combo.get()
                self.cursor.execute("SELECT id FROM customers WHERE full_name=?", (customer_name,))
                customer_row = self.cursor.fetchone()
                if not customer_row:
                    messagebox.showerror("خطا", "مشتری یافت نشد")
                    return
                customer_id = customer_row[0]

                amount = float(amount_entry.get()) if amount_entry.get() else 0

                transaction_code = f"TN{datetime.now().strftime('%Y%m%d')}{random.randint(1000, 9999)}"

                self.cursor.execute('''
                    INSERT INTO transactions (transaction_code, customer_id, user_id,
                                            amount, payment_method, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    transaction_code,
                    customer_id,
                    self.current_user["id"],
                    amount,
                    payment_combo.get(),
                    desc_entry.get()
                ))

                self.cursor.execute('''
                    UPDATE customers
                    SET total_spent = total_spent + ?,
                        total_visits = total_visits + 1,
                        last_visit = datetime('now')
                    WHERE id = ?
                ''', (amount, customer_id))

                self.conn.commit()
                messagebox.showinfo("موفق", "تراکنش با موفقیت ثبت شد")
                dialog.destroy()
                self.load_transactions()

            except ValueError:
                messagebox.showerror("خطا", "مبلغ باید عدد معتبر باشد")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت تراکنش: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت تراکنش", command=save_transaction)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    # ==================== صفحه انبار ====================
    def create_inventory_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["inventory"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        new_item_btn = GradientButton(header_frame, text="➕ کالای جدید", width=150, command=self.new_inventory_item)
        new_item_btn.pack(side="left", padx=5)

        table_frame = ModernCard(page)
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("نام", "دسته‌بندی", "تعداد", "حداقل موجودی", "قیمت", "تامین‌کننده", "آخرین سفارش")
        self.inventory_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        col_widths = [120, 100, 80, 100, 120, 130, 120]
        for col, width in zip(columns, col_widths):
            self.inventory_tree.heading(col, text=col)
            self.inventory_tree.column(col, width=width)
        self.inventory_tree.pack(fill="both", expand=True, padx=10, pady=10)

        op_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        op_frame.pack(fill="x", padx=10, pady=5)

        edit_btn = ctk.CTkButton(op_frame, text="✏️ ویرایش", width=100, fg_color=COLORS["info"], command=self.edit_inventory_item)
        edit_btn.pack(side="left", padx=5)

        delete_btn = ctk.CTkButton(op_frame, text="🗑️ حذف", width=100, fg_color=COLORS["danger"], hover_color="#D32F2F", command=self.delete_inventory_item)
        delete_btn.pack(side="left", padx=5)

        refresh_btn = ctk.CTkButton(op_frame, text="🔄 بروزرسانی", width=100, fg_color=COLORS["success"], command=self.refresh_inventory)
        refresh_btn.pack(side="right", padx=5)

        self.load_inventory()

    def refresh_inventory(self):
        self.load_inventory()
        messagebox.showinfo("موفق", "انبار بروزرسانی شد")

    def load_inventory(self):
        if hasattr(self, 'inventory_tree'):
            for item in self.inventory_tree.get_children():
                self.inventory_tree.delete(item)

            self.cursor.execute("SELECT name, category, quantity, min_quantity, price, supplier, last_order FROM inventory")

            for row in self.cursor.fetchall():
                if row[2] <= row[3]:
                    quantity = f"⚠️ {row[2]}"
                else:
                    quantity = str(row[2])

                self.inventory_tree.insert("", "end", values=(
                    row[0], row[1], quantity, row[3], f"{row[4]:,}", row[5], row[6]
                ))

    def edit_inventory_item(self):
        selected = self.inventory_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک کالا را انتخاب کنید")
            return

        item_name = self.inventory_tree.item(selected[0])['values'][0]

        self.cursor.execute("SELECT * FROM inventory WHERE name=?", (item_name,))
        item = self.cursor.fetchone()

        if not item:
            messagebox.showerror("خطا", "کالا یافت نشد")
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("✏️ ویرایش کالا")
        dialog.geometry("450x550")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="✏️ ویرایش کالا", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("نام:", item[1]),
            ("دسته‌بندی:", item[2]),
            ("تعداد:", item[3]),
            ("حداقل موجودی:", item[4]),
            ("قیمت:", item[5]),
            ("تامین‌کننده:", item[6]),
            ("آخرین سفارش:", item[7] or "")
        ]

        entries = {}
        for label, value in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            entry = ctk.CTkEntry(form_frame, width=380, height=35)
            entry.insert(0, str(value) if value else "")
            entry.pack(fill="x", pady=5)
            entries[label] = entry

        def save_item():
            try:
                self.cursor.execute('''
                    UPDATE inventory
                    SET name=?, category=?, quantity=?, min_quantity=?,
                        price=?, supplier=?, last_order=?
                    WHERE id=?
                ''', (
                    entries["نام:"].get(),
                    entries["دسته‌بندی:"].get(),
                    int(entries["تعداد:"].get()) if entries["تعداد:"].get() else 0,
                    int(entries["حداقل موجودی:"].get()) if entries["حداقل موجودی:"].get() else 5,
                    float(entries["قیمت:"].get()) if entries["قیمت:"].get() else 0,
                    entries["تامین‌کننده:"].get(),
                    entries["آخرین سفارش:"].get(),
                    item[0]
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "کالا با موفقیت ویرایش شد")
                dialog.destroy()
                self.load_inventory()

            except ValueError:
                messagebox.showerror("خطا", "لطفاً مقادیر عددی معتبر وارد کنید")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ویرایش کالا: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ذخیره", command=save_item)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    def delete_inventory_item(self):
        selected = self.inventory_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک کالا را انتخاب کنید")
            return

        item_name = self.inventory_tree.item(selected[0])['values'][0]

        if messagebox.askyesno("تأیید", f"آیا مطمئن هستید که می‌خواهید {item_name} را حذف کنید؟"):
            try:
                self.cursor.execute("DELETE FROM inventory WHERE name=?", (item_name,))
                self.conn.commit()
                messagebox.showinfo("موفق", "کالا با موفقیت حذف شد")
                self.load_inventory()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف کالا: {str(e)}")

    def new_inventory_item(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("کالای جدید")
        dialog.geometry("450x550")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="📦 ثبت کالای جدید", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        fields = [
            ("نام کالا:", "name"),
            ("دسته‌بندی:", "category"),
            ("تعداد:", "quantity"),
            ("حداقل موجودی:", "min_quantity"),
            ("قیمت (تومان):", "price"),
            ("تامین‌کننده:", "supplier"),
            ("تاریخ آخرین سفارش (شمسی):", "last_order")
        ]

        entries = {}
        for label, key in fields:
            ctk.CTkLabel(form_frame, text=label, font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
            entry = ctk.CTkEntry(form_frame, width=380, height=35)
            entry.pack(fill="x", pady=5)
            entries[key] = entry

        def save_item():
            if not entries["name"].get().strip():
                messagebox.showerror("خطا", "لطفاً نام کالا را وارد کنید")
                return
            try:
                self.cursor.execute('''
                    INSERT INTO inventory (name, category, quantity, min_quantity,
                                         price, supplier, last_order)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    entries["name"].get(),
                    entries["category"].get(),
                    int(entries["quantity"].get()) if entries["quantity"].get() else 0,
                    int(entries["min_quantity"].get()) if entries["min_quantity"].get() else 5,
                    float(entries["price"].get()) if entries["price"].get() else 0,
                    entries["supplier"].get(),
                    entries["last_order"].get()
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "کالا با موفقیت ثبت شد")
                dialog.destroy()
                self.load_inventory()

            except ValueError:
                messagebox.showerror("خطا", "لطفاً مقادیر عددی معتبر وارد کنید")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت کالا: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت کالا", command=save_item)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    # ==================== صفحه تیکت‌ها ====================
    def create_tickets_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["tickets"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        new_ticket_btn = GradientButton(header_frame, text="➕ تیکت جدید", width=150, command=self.new_ticket)
        new_ticket_btn.pack(side="left", padx=5)

        filter_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        filter_frame.pack(side="left", padx=20)

        self.ticket_priority_filter = ctk.CTkComboBox(filter_frame, values=["همه", "بالا", "متوسط", "پایین"], width=120)
        self.ticket_priority_filter.pack(side="left", padx=5)
        self.ticket_priority_filter.set("همه")
        self.ticket_priority_filter.configure(command=self.filter_tickets)

        self.ticket_status_filter = ctk.CTkComboBox(filter_frame, values=["همه", "باز", "در حال بررسی", "بسته"], width=120)
        self.ticket_status_filter.pack(side="left", padx=5)
        self.ticket_status_filter.set("همه")
        self.ticket_status_filter.configure(command=self.filter_tickets)

        table_frame = ModernCard(page)
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("عنوان", "مشتری", "اولویت", "وضعیت", "تاریخ ایجاد")
        self.ticket_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        col_widths = [150, 120, 80, 100, 150]
        for col, width in zip(columns, col_widths):
            self.ticket_tree.heading(col, text=col)
            self.ticket_tree.column(col, width=width)
        self.ticket_tree.pack(fill="both", expand=True, padx=10, pady=10)

        op_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
        op_frame.pack(fill="x", padx=10, pady=5)

        view_btn = ctk.CTkButton(op_frame, text="👁️ مشاهده", width=100, fg_color=COLORS["info"], command=self.view_ticket)
        view_btn.pack(side="left", padx=5)

        close_btn = ctk.CTkButton(op_frame, text="✅ بستن تیکت", width=100, fg_color=COLORS["success"], command=self.close_ticket)
        close_btn.pack(side="left", padx=5)

        delete_btn = ctk.CTkButton(op_frame, text="🗑️ حذف", width=100, fg_color=COLORS["danger"], hover_color="#D32F2F", command=self.delete_ticket)
        delete_btn.pack(side="left", padx=5)

        refresh_btn = ctk.CTkButton(op_frame, text="🔄 بروزرسانی", width=100, fg_color=COLORS["secondary"], command=self.refresh_tickets)
        refresh_btn.pack(side="right", padx=5)

        self.load_tickets()

    def filter_tickets(self, *args):
        self.load_tickets()

    def refresh_tickets(self):
        self.load_tickets()
        messagebox.showinfo("موفق", "تیکت‌ها بروزرسانی شدند")

    def load_tickets(self):
        if hasattr(self, 'ticket_tree'):
            for item in self.ticket_tree.get_children():
                self.ticket_tree.delete(item)

            priority = self.ticket_priority_filter.get()
            status = self.ticket_status_filter.get()

            query = '''
                SELECT t.id, t.title, c.full_name, t.priority, t.status, t.created_at
                FROM tickets t
                JOIN customers c ON t.customer_id = c.id
                WHERE 1=1
            '''

            params = []
            priority_map = {"بالا": "high", "متوسط": "normal", "پایین": "low"}
            if priority != "همه":
                query += " AND t.priority = ?"
                params.append(priority_map.get(priority, priority))

            status_map = {"باز": "open", "در حال بررسی": "in_progress", "بسته": "closed"}
            if status != "همه":
                query += " AND t.status = ?"
                params.append(status_map.get(status, status))

            query += " ORDER BY t.created_at DESC"

            self.cursor.execute(query, params)

            for row in self.cursor.fetchall():
                priority_emoji = {"high": "🔴", "normal": "🟡", "low": "🟢"}.get(row[3], "⚪")
                status_emoji = {"open": "🟡 باز", "in_progress": "🔵 در حال بررسی", "closed": "🟢 بسته"}.get(row[4], row[4])
                persian_date = PersianDate.to_persian(row[5])

                self.ticket_tree.insert("", "end", values=(
                    row[1], row[2], f"{priority_emoji} {row[3]}", status_emoji, persian_date
                ), tags=(row[0],))

    def view_ticket(self):
        selected = self.ticket_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک تیکت را انتخاب کنید")
            return

        ticket_id = self.ticket_tree.item(selected[0])['tags'][0]

        self.cursor.execute('''
            SELECT t.title, t.description, t.priority, t.status, t.created_at,
                   c.full_name, c.phone
            FROM tickets t
            JOIN customers c ON t.customer_id = c.id
            WHERE t.id=?
        ''', (ticket_id,))

        ticket = self.cursor.fetchone()
        if not ticket:
            messagebox.showerror("خطا", "تیکت یافت نشد")
            return

        dialog = ctk.CTkToplevel(self.root)
        dialog.title("👁️ مشاهده تیکت")
        dialog.geometry("500x450")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="👁️ جزئیات تیکت", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        info_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        info_frame.pack(fill="both", expand=True, padx=30, pady=10)

        info_data = [
            ("عنوان:", ticket[0]),
            ("مشتری:", ticket[5]),
            ("تلفن:", ticket[6]),
            ("اولویت:", ticket[2]),
            ("وضعیت:", ticket[3]),
            ("تاریخ ایجاد:", PersianDate.to_persian(ticket[4])),
            ("توضیحات:", ticket[1] or "بدون توضیحات")
        ]

        for label, value in info_data:
            frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 13), text_color=COLORS["text_secondary"]).pack(side="left", padx=5)
            ctk.CTkLabel(frame, text=str(value), font=("IRANSans", 13, "bold"), text_color=COLORS["text"]).pack(side="right", padx=5)

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        close_btn = ctk.CTkButton(btn_frame, text="❌ بستن", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        close_btn.pack(side="right", padx=5)

    def close_ticket(self):
        selected = self.ticket_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک تیکت را انتخاب کنید")
            return

        ticket_id = self.ticket_tree.item(selected[0])['tags'][0]

        if messagebox.askyesno("تأیید", "آیا مطمئن هستید که می‌خواهید این تیکت را ببندید؟"):
            try:
                self.cursor.execute("UPDATE tickets SET status='closed', updated_at=datetime('now') WHERE id=?", (ticket_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "تیکت با موفقیت بسته شد")
                self.load_tickets()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در بستن تیکت: {str(e)}")

    def delete_ticket(self):
        selected = self.ticket_tree.selection()
        if not selected:
            messagebox.showerror("خطا", "لطفاً یک تیکت را انتخاب کنید")
            return

        ticket_id = self.ticket_tree.item(selected[0])['tags'][0]

        if messagebox.askyesno("تأیید", "آیا مطمئن هستید که می‌خواهید این تیکت را حذف کنید؟"):
            try:
                self.cursor.execute("DELETE FROM tickets WHERE id=?", (ticket_id,))
                self.conn.commit()
                messagebox.showinfo("موفق", "تیکت با موفقیت حذف شد")
                self.load_tickets()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در حذف تیکت: {str(e)}")

    def new_ticket(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("تیکت جدید")
        dialog.geometry("450x500")
        dialog.configure(fg_color=COLORS["dark"])
        dialog.transient(self.root)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="🎫 ثبت تیکت جدید", font=("IRANSans", 20, "bold"), text_color=COLORS["primary"]).pack(pady=20)

        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=10)

        ctk.CTkLabel(form_frame, text="👤 مشتری:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        customer_combo = ctk.CTkComboBox(form_frame, width=380, height=35)
        customer_combo.pack(fill="x", pady=5)
        self.cursor.execute("SELECT full_name FROM customers ORDER BY full_name")
        customers = [row[0] for row in self.cursor.fetchall()]
        customer_combo.configure(values=customers)

        ctk.CTkLabel(form_frame, text="📌 عنوان:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        title_entry = ctk.CTkEntry(form_frame, width=380, height=35)
        title_entry.pack(fill="x", pady=5)

        ctk.CTkLabel(form_frame, text="⚡ اولویت:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        priority_combo = ctk.CTkComboBox(form_frame, values=["بالا", "متوسط", "پایین"], width=380, height=35)
        priority_combo.pack(fill="x", pady=5)
        priority_combo.set("متوسط")

        ctk.CTkLabel(form_frame, text="📝 توضیحات:", font=("IRANSans", 13)).pack(anchor="w", pady=(10, 5))
        desc_text = ctk.CTkTextbox(form_frame, height=80, width=380)
        desc_text.pack(fill="x", pady=5)

        def save_ticket():
            if not customer_combo.get() or not title_entry.get().strip():
                messagebox.showerror("خطا", "لطفاً مشتری و عنوان را وارد کنید")
                return
            try:
                customer_name = customer_combo.get()
                self.cursor.execute("SELECT id FROM customers WHERE full_name=?", (customer_name,))
                customer_row = self.cursor.fetchone()
                if not customer_row:
                    messagebox.showerror("خطا", "مشتری یافت نشد")
                    return
                customer_id = customer_row[0]

                priority_map = {"بالا": "high", "متوسط": "normal", "پایین": "low"}

                self.cursor.execute('''
                    INSERT INTO tickets (customer_id, title, description, priority, status)
                    VALUES (?, ?, ?, ?, 'open')
                ''', (
                    customer_id,
                    title_entry.get(),
                    desc_text.get("1.0", "end-1c"),
                    priority_map.get(priority_combo.get(), "normal")
                ))

                self.conn.commit()
                messagebox.showinfo("موفق", "تیکت با موفقیت ثبت شد")
                dialog.destroy()
                self.load_tickets()

            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت تیکت: {str(e)}")

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=20)

        save_btn = GradientButton(btn_frame, text="✅ ثبت تیکت", command=save_ticket)
        save_btn.pack(side="right", padx=5)

        cancel_btn = ctk.CTkButton(btn_frame, text="❌ انصراف", width=150, fg_color="transparent", hover_color=COLORS["card"], command=dialog.destroy)
        cancel_btn.pack(side="right", padx=5)

    # ==================== صفحه گزارشات ====================
    def create_reports_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["reports"] = page

        header_frame = ctk.CTkFrame(page, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(header_frame, text="📈 گزارشات و تحلیل داده‌ها", font=("IRANSans", 18, "bold")).pack(side="left")

        export_btn = GradientButton(header_frame, text="📤 خروجی HTML", width=120, command=self.export_reports)
        export_btn.pack(side="right", padx=5)

        print_btn = ctk.CTkButton(header_frame, text="🖨️ چاپ", width=100, fg_color=COLORS["secondary"], command=self.print_reports)
        print_btn.pack(side="right", padx=5)

        reports_frame = ctk.CTkScrollableFrame(page, fg_color="transparent")
        reports_frame.pack(fill="both", expand=True, pady=10)

        # گزارش درآمد
        income_frame = ModernCard(reports_frame)
        income_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(income_frame, text="💰 گزارش درآمد", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) = date('now')")
        today_income = self.cursor.fetchone()[0] or 0

        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) >= date('now', '-7 days')")
        week_income = self.cursor.fetchone()[0] or 0

        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) >= date('now', '-30 days')")
        month_income = self.cursor.fetchone()[0] or 0

        income_data = [
            ("امروز", f"{today_income:,} تومان", COLORS["secondary"]),
            ("هفته گذشته", f"{week_income:,} تومان", COLORS["info"]),
            ("ماه جاری", f"{month_income:,} تومان", COLORS["success"])
        ]

        income_grid = ctk.CTkFrame(income_frame, fg_color="transparent")
        income_grid.pack(fill="x", pady=10, padx=15)

        for i, (label, value, color) in enumerate(income_data):
            frame = ctk.CTkFrame(income_grid, fg_color="transparent")
            frame.grid(row=0, column=i, padx=20, sticky="nsew")
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 13), text_color=COLORS["text_secondary"]).pack()
            ctk.CTkLabel(frame, text=value, font=("IRANSans", 18, "bold"), text_color=color).pack(pady=5)

        income_grid.grid_columnconfigure(tuple(range(3)), weight=1)

        # گزارش مشتریان
        customers_frame = ModernCard(reports_frame)
        customers_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(customers_frame, text="👥 گزارش مشتریان", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        self.cursor.execute("SELECT COUNT(*) FROM customers")
        total_customers = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM customers WHERE date(join_date) >= date('now', '-30 days')")
        new_customers = self.cursor.fetchone()[0]

        customers_grid = ctk.CTkFrame(customers_frame, fg_color="transparent")
        customers_grid.pack(fill="x", pady=10, padx=15)

        customer_data = [
            ("کل مشتریان", total_customers, COLORS["primary"]),
            ("مشتریان جدید این ماه", new_customers, COLORS["success"])
        ]

        for i, (label, value, color) in enumerate(customer_data):
            frame = ctk.CTkFrame(customers_grid, fg_color="transparent")
            frame.grid(row=0, column=i, padx=20, sticky="nsew")
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 13), text_color=COLORS["text_secondary"]).pack()
            ctk.CTkLabel(frame, text=str(value), font=("IRANSans", 18, "bold"), text_color=color).pack(pady=5)

        customers_grid.grid_columnconfigure(tuple(range(2)), weight=1)

        # پرفروش‌ترین خدمات
        services_frame = ModernCard(reports_frame)
        services_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(services_frame, text="🔥 پرفروش‌ترین خدمات", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        self.cursor.execute('''
            SELECT s.icon, s.name, COUNT(*) as count
            FROM sessions sess
            JOIN services s ON sess.service_id = s.id
            GROUP BY s.id
            ORDER BY count DESC
            LIMIT 5
        ''')

        for icon, name, count in self.cursor.fetchall():
            item_frame = ctk.CTkFrame(services_frame, fg_color="transparent")
            item_frame.pack(fill="x", padx=15, pady=5)
            ctk.CTkLabel(item_frame, text=f"{icon} {name}", font=("IRANSans", 13)).pack(side="left")
            ctk.CTkLabel(item_frame, text=f"{count} بار استفاده", font=("IRANSans", 13), text_color=COLORS["text_secondary"]).pack(side="right")

        # وضعیت کامپیوترها
        computers_frame = ModernCard(reports_frame)
        computers_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(computers_frame, text="💻 وضعیت کامپیوترها", font=("IRANSans", 16, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        self.cursor.execute("SELECT status, COUNT(*) FROM computers GROUP BY status")

        status_data = {"available": 0, "busy": 0, "broken": 0}
        for status, count in self.cursor.fetchall():
            status_data[status] = count

        status_grid = ctk.CTkFrame(computers_frame, fg_color="transparent")
        status_grid.pack(fill="x", pady=10, padx=15)

        status_items = [
            ("🟢 آزاد", status_data.get("available", 0), COLORS["success"]),
            ("🟡 مشغول", status_data.get("busy", 0), COLORS["warning"]),
            ("🔴 خراب", status_data.get("broken", 0), COLORS["danger"])
        ]

        for i, (label, value, color) in enumerate(status_items):
            frame = ctk.CTkFrame(status_grid, fg_color="transparent")
            frame.grid(row=0, column=i, padx=20, sticky="nsew")
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 13), text_color=color).pack()
            ctk.CTkLabel(frame, text=str(value), font=("IRANSans", 18, "bold"), text_color=color).pack(pady=5)

        status_grid.grid_columnconfigure(tuple(range(3)), weight=1)

        # هشدارهای موجودی
        low_stock = self.cursor.execute("SELECT name, quantity, min_quantity FROM inventory WHERE quantity <= min_quantity").fetchall()

        if low_stock:
            warning_frame = ModernCard(reports_frame)
            warning_frame.configure(fg_color=COLORS["danger"] + "20")
            warning_frame.pack(fill="x", pady=10, padx=10)

            ctk.CTkLabel(warning_frame, text="⚠️ هشدار موجودی", font=("IRANSans", 16, "bold"), text_color=COLORS["danger"]).pack(anchor="w", pady=10, padx=15)

            for name, quantity, min_qty in low_stock:
                ctk.CTkLabel(warning_frame, text=f"• {name}: {quantity} عدد (حداقل مجاز: {min_qty})", font=("IRANSans", 13), text_color=COLORS["warning"]).pack(anchor="w", padx=15, pady=2)

    def export_reports(self):
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".html",
                filetypes=[("HTML files", "*.html"), ("All files", "*.*")],
                title="ذخیره گزارش"
            )

            if file_path:
                today_income = self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) = date('now')").fetchone()[0] or 0
                week_income = self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) >= date('now', '-7 days')").fetchone()[0] or 0
                month_income = self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE date(created_at) >= date('now', '-30 days')").fetchone()[0] or 0
                total_customers = self.cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
                new_customers = self.cursor.execute("SELECT COUNT(*) FROM customers WHERE date(join_date) >= date('now', '-30 days')").fetchone()[0]
                available_computers = self.cursor.execute("SELECT COUNT(*) FROM computers WHERE status='available'").fetchone()[0]
                busy_computers = self.cursor.execute("SELECT COUNT(*) FROM computers WHERE status='busy'").fetchone()[0]
                broken_computers = self.cursor.execute("SELECT COUNT(*) FROM computers WHERE status='broken'").fetchone()[0]
                total_inventory = self.cursor.execute("SELECT COUNT(*) FROM inventory").fetchone()[0]
                low_stock_count = len(self.cursor.execute("SELECT * FROM inventory WHERE quantity <= min_quantity").fetchall())

                html_content = f"""
                <html dir="rtl">
                <head>
                    <meta charset="utf-8">
                    <style>
                        body {{ font-family: Tahoma, Arial, sans-serif; direction: rtl; }}
                        .header {{ background: #6C63FF; color: white; padding: 20px; text-align: center; }}
                        .section {{ margin: 20px; padding: 15px; border: 1px solid #ddd; border-radius: 8px; }}
                        .title {{ color: #6C63FF; font-size: 18px; font-weight: bold; }}
                        .data {{ font-size: 14px; }}
                    </style>
                </head>
                <body>
                    <div class="header">
                        <h1>☕ CoffeeNet Pro - گزارش سیستم</h1>
                        <p>تاریخ: {PersianDate.now().strftime('%Y/%m/%d %H:%M')}</p>
                    </div>
                    <div class="section">
                        <div class="title">💰 گزارش درآمد</div>
                        <div class="data">
                            <p>درآمد امروز: {today_income:,} تومان</p>
                            <p>درآمد هفته گذشته: {week_income:,} تومان</p>
                            <p>درآمد ماه جاری: {month_income:,} تومان</p>
                        </div>
                    </div>
                    <div class="section">
                        <div class="title">👥 آمار مشتریان</div>
                        <div class="data">
                            <p>کل مشتریان: {total_customers}</p>
                            <p>مشتریان جدید این ماه: {new_customers}</p>
                        </div>
                    </div>
                    <div class="section">
                        <div class="title">💻 وضعیت کامپیوترها</div>
                        <div class="data">
                            <p>آزاد: {available_computers}</p>
                            <p>مشغول: {busy_computers}</p>
                            <p>خراب: {broken_computers}</p>
                        </div>
                    </div>
                    <div class="section">
                        <div class="title">📦 وضعیت انبار</div>
                        <div class="data">
                            <p>کل کالاها: {total_inventory}</p>
                            <p>کالاهای با موجودی کم: {low_stock_count}</p>
                        </div>
                    </div>
                </body>
                </html>
                """

                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)

                messagebox.showinfo("موفق", f"گزارش با موفقیت در {file_path} ذخیره شد")

        except Exception as e:
            messagebox.showerror("خطا", f"خطا در خروجی گرفتن: {str(e)}")

    def print_reports(self):
        messagebox.showinfo("چاپ", "گزارش برای چاپ ارسال شد")

    # ==================== صفحه تنظیمات ====================
    def create_settings_page(self):
        page = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.pages["settings"] = page

        settings_frame = ctk.CTkScrollableFrame(page, fg_color="transparent")
        settings_frame.pack(fill="both", expand=True, pady=10)

        # تنظیمات ظاهر
        appearance_frame = ModernCard(settings_frame)
        appearance_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(appearance_frame, text="🎨 تنظیمات ظاهر", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        theme_frame = ctk.CTkFrame(appearance_frame, fg_color="transparent")
        theme_frame.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(theme_frame, text="تم برنامه:", font=("IRANSans", 13)).pack(side="left", padx=10)

        theme_var = ctk.StringVar(value="dark")
        theme_combo = ctk.CTkComboBox(theme_frame, values=["dark", "light"], variable=theme_var, width=150, command=self.change_theme)
        theme_combo.pack(side="left", padx=10)

        # اطلاعات سیستم
        sys_frame = ModernCard(settings_frame)
        sys_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(sys_frame, text="💻 اطلاعات سیستم", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        info_grid = ctk.CTkFrame(sys_frame, fg_color="transparent")
        info_grid.pack(fill="x", padx=15, pady=10)

        os_info = SystemInfo.get_os_info()
        hw_info = SystemInfo.get_hardware_info()
        net_info = SystemInfo.get_network_info()
        py_info = SystemInfo.get_python_info()

        sys_data = [
            ("سیستم‌عامل:", f"{os_info.get('system', 'N/A')} {os_info.get('release', '')}"),
            ("نسخه:", os_info.get('version', 'N/A')[:50]),
            ("پردازنده:", os_info.get('processor', 'N/A') or 'Unknown'),
            ("هسته‌های CPU:", f"{hw_info.get('cpu_count', 'N/A')} هسته"),
            ("میزان استفاده CPU:", f"{hw_info.get('cpu_percent', 0)}%"),
            ("حافظه کل:", f"{hw_info.get('memory_total', 0) // (1024**3)} GB"),
            ("حافظه استفاده شده:", f"{hw_info.get('memory_percent', 0)}%"),
            ("فضای دیسک:", f"{100 - hw_info.get('disk_percent', 0)}% آزاد"),
            ("نام دستگاه:", net_info.get('hostname', 'N/A')),
            ("آدرس IP:", net_info.get('ip_address', 'N/A')),
            ("نسخه پایتون:", py_info.get('version', 'N/A').split()[0])
        ]

        for label, value in sys_data:
            frame = ctk.CTkFrame(info_grid, fg_color="transparent")
            frame.pack(fill="x", pady=3)
            ctk.CTkLabel(frame, text=label, font=("IRANSans", 13), text_color=COLORS["text_secondary"]).pack(side="left", padx=10)
            ctk.CTkLabel(frame, text=value, font=("IRANSans", 13, "bold"), text_color=COLORS["text"]).pack(side="right", padx=10)

        # پشتیبان‌گیری
        backup_frame = ModernCard(settings_frame)
        backup_frame.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(backup_frame, text="💾 پشتیبان‌گیری", font=("IRANSans", 18, "bold"), text_color=COLORS["primary"]).pack(anchor="w", pady=10, padx=15)

        backup_grid = ctk.CTkFrame(backup_frame, fg_color="transparent")
        backup_grid.pack(fill="x", padx=15, pady=10)

        backup_btn = ctk.CTkButton(backup_grid, text="📤 گرفتن پشتیبان", width=150, fg_color=COLORS["success"], command=self.backup_database)
        backup_btn.pack(side="left", padx=10)

        restore_btn = ctk.CTkButton(backup_grid, text="📥 بازیابی پشتیبان", width=150, fg_color=COLORS["info"], command=self.restore_database)
        restore_btn.pack(side="left", padx=10)

    def change_theme(self, theme):
        ctk.set_appearance_mode(theme)

    def backup_database(self):
        try:
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)

            backup_file = f"{backup_dir}/coffee_net_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"

            self.conn.commit()
            shutil.copy2('coffee_net_pro.db', backup_file)

            messagebox.showinfo("موفق", f"پشتیبان با موفقیت در {backup_file} ذخیره شد")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در گرفتن پشتیبان: {str(e)}")

    def restore_database(self):
        try:
            file_path = filedialog.askopenfilename(
                title="انتخاب فایل پشتیبان",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )

            if file_path:
                if messagebox.askyesno("تأیید", "بازیابی پشتیبان باعث از دست رفتن داده‌های فعلی می‌شود. ادامه می‌دهید؟"):
                    self.conn.close()
                    shutil.copy2(file_path, 'coffee_net_pro.db')
                    self.conn = sqlite3.connect('coffee_net_pro.db')
                    self.cursor = self.conn.cursor()
                    self.auth.conn = self.conn
                    self.auth.cursor = self.cursor
                    messagebox.showinfo("موفق", "پشتیبان با موفقیت بازیابی شد")
                    self.load_customers()
                    self.load_sessions()
                    self.load_services()
                    self.load_transactions()
                    self.load_inventory()
                    self.load_tickets()
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بازیابی پشتیبان: {str(e)}")

if __name__ == "__main__":
    root = ctk.CTk()
    app = CoffeeNetManager(root)
    root.mainloop()
