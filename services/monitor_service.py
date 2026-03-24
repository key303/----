
"""
系统日志和监控服务模块
"""
import os
import json
from datetime import datetime
from typing import Dict, List, Optional
from flask import current_app

class LogLevel:
    """日志级别"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class SystemLog:
    """系统日志模型"""

    def __init__(self, level: str, message: str, module: str = "", 
                 user_id: Optional[int] = None, extra: Optional[Dict] = None):
        self.level = level
        self.message = message
        self.module = module
        self.user_id = user_id
        self.extra = extra or {}
        self.timestamp = datetime.now()

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "level": self.level,
            "message": self.message,
            "module": self.module,
            "user_id": self.user_id,
            "extra": self.extra,
            "timestamp": self.timestamp.isoformat()
        }

class MonitorService:
    """系统监控服务"""

    def __init__(self, log_dir: str = "logs"):
        """
        初始化监控服务

        Args:
            log_dir: 日志目录路径
        """
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.log_file = os.path.join(log_dir, f"system_{self.current_date}.log")
        self.error_log_file = os.path.join(log_dir, f"error_{self.current_date}.log")

        # 性能指标
        self.metrics = {
            "requests": 0,
            "errors": 0,
            "ai_calls": 0,
            "start_time": datetime.now().isoformat()
        }

    def _check_date(self):
        """检查日期，如果日期改变则创建新的日志文件"""
        current_date = datetime.now().strftime("%Y-%m-%d")
        if current_date != self.current_date:
            self.current_date = current_date
            self.log_file = os.path.join(self.log_dir, f"system_{self.current_date}.log")
            self.error_log_file = os.path.join(self.log_dir, f"error_{self.current_date}.log")

    def log(self, level: str, message: str, module: str = "", 
            user_id: Optional[int] = None, extra: Optional[Dict] = None):
        """
        记录日志

        Args:
            level: 日志级别
            message: 日志消息
            module: 模块名称
            user_id: 用户ID
            extra: 额外信息
        """
        self._check_date()

        log_entry = SystemLog(level, message, module, user_id, extra)
        log_line = json.dumps(log_entry.to_dict(), ensure_ascii=False)

        # 写入主日志文件
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_line + '\n')

        # 如果是错误级别，同时写入错误日志文件
        if level in [LogLevel.ERROR, LogLevel.CRITICAL]:
            with open(self.error_log_file, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
            self.metrics["errors"] += 1

    def debug(self, message: str, module: str = "", 
              user_id: Optional[int] = None, extra: Optional[Dict] = None):
        """记录调试日志"""
        self.log(LogLevel.DEBUG, message, module, user_id, extra)

    def info(self, message: str, module: str = "", 
             user_id: Optional[int] = None, extra: Optional[Dict] = None):
        """记录信息日志"""
        self.log(LogLevel.INFO, message, module, user_id, extra)

    def warning(self, message: str, module: str = "", 
                user_id: Optional[int] = None, extra: Optional[Dict] = None):
        """记录警告日志"""
        self.log(LogLevel.WARNING, message, module, user_id, extra)

    def error(self, message: str, module: str = "", 
              user_id: Optional[int] = None, extra: Optional[Dict] = None):
        """记录错误日志"""
        self.log(LogLevel.ERROR, message, module, user_id, extra)

    def critical(self, message: str, module: str = "", 
                 user_id: Optional[int] = None, extra: Optional[Dict] = None):
        """记录严重错误日志"""
        self.log(LogLevel.CRITICAL, message, module, user_id, extra)

    def track_request(self):
        """追踪请求"""
        self.metrics["requests"] += 1

    def track_ai_call(self):
        """追踪AI调用"""
        self.metrics["ai_calls"] += 1

    def get_metrics(self) -> Dict:
        """
        获取性能指标

        Returns:
            性能指标字典
        """
        # 计算运行时间
        start_time = datetime.fromisoformat(self.metrics["start_time"])
        uptime = (datetime.now() - start_time).total_seconds()

        return {
            **self.metrics,
            "uptime_seconds": uptime,
            "uptime_formatted": str(datetime.now() - start_time).split('.')[0],
            "current_time": datetime.now().isoformat()
        }

    def get_logs(self, level: Optional[str] = None, limit: int = 100) -> List[Dict]:
        """
        获取日志

        Args:
            level: 日志级别过滤
            limit: 返回数量限制

        Returns:
            日志列表
        """
        self._check_date()

        logs = []
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        log_entry = json.loads(line.strip())
                        if level is None or log_entry["level"] == level:
                            logs.append(log_entry)
                            if len(logs) >= limit:
                                break
                    except:
                        continue
        except FileNotFoundError:
            pass

        # 按时间倒序排列
        logs.sort(key=lambda x: x["timestamp"], reverse=True)

        return logs

    def get_error_logs(self, limit: int = 100) -> List[Dict]:
        """
        获取错误日志

        Args:
            limit: 返回数量限制

        Returns:
            错误日志列表
        """
        self._check_date()

        logs = []
        try:
            with open(self.error_log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        log_entry = json.loads(line.strip())
                        logs.append(log_entry)
                        if len(logs) >= limit:
                            break
                    except:
                        continue
        except FileNotFoundError:
            pass

        # 按时间倒序排列
        logs.sort(key=lambda x: x["timestamp"], reverse=True)

        return logs

    def clear_old_logs(self, days: int = 30):
        """
        清理旧日志

        Args:
            days: 保留天数
        """
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)

        for filename in os.listdir(self.log_dir):
            file_path = os.path.join(self.log_dir, filename)
            if os.path.isfile(file_path):
                file_time = os.path.getmtime(file_path)
                if file_time < cutoff_date:
                    os.remove(file_path)


# 全局监控服务实例
_monitor_service = None

def get_monitor_service() -> Optional[MonitorService]:
    """获取全局监控服务实例"""
    global _monitor_service
    return _monitor_service

def init_monitor_service(log_dir: str = "logs"):
    """初始化全局监控服务实例"""
    global _monitor_service
    _monitor_service = MonitorService(log_dir)
    return _monitor_service
