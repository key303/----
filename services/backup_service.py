
"""
数据备份和恢复服务模块
"""
import os
import shutil
import sqlite3
import json
from datetime import datetime
from typing import Dict, List
import zipfile

class BackupService:
    """数据备份和恢复服务"""

    def __init__(self, db_path: str, backup_dir: str = "backups"):
        """
        初始化备份服务

        Args:
            db_path: 数据库文件路径
            backup_dir: 备份目录路径
        """
        self.db_path = db_path
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)

    def create_backup(self, description: str = "") -> str:
        """
        创建数据库备份

        Args:
            description: 备份描述

        Returns:
            备份文件路径
        """
        # 生成备份文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"backup_{timestamp}.db"
        backup_path = os.path.join(self.backup_dir, backup_filename)

        # 复制数据库文件
        shutil.copy2(self.db_path, backup_path)

        # 创建备份信息文件
        info = {
            "timestamp": timestamp,
            "description": description,
            "size": os.path.getsize(backup_path),
            "created_at": datetime.now().isoformat()
        }

        info_path = os.path.join(self.backup_dir, f"backup_{timestamp}.json")
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)

        return backup_path

    def restore_backup(self, backup_path: str) -> bool:
        """
        从备份恢复数据库

        Args:
            backup_path: 备份文件路径

        Returns:
            是否恢复成功
        """
        try:
            # 检查备份文件是否存在
            if not os.path.exists(backup_path):
                return False

            # 创建当前数据库的备份
            current_backup = os.path.join(self.backup_dir, 
                f"current_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db")
            shutil.copy2(self.db_path, current_backup)

            # 恢复数据库
            shutil.copy2(backup_path, self.db_path)

            return True
        except Exception as e:
            print(f"恢复备份失败: {str(e)}")
            return False

    def list_backups(self) -> List[Dict]:
        """
        列出所有备份

        Returns:
            备份信息列表
        """
        backups = []

        # 遍历备份目录
        for filename in os.listdir(self.backup_dir):
            if filename.startswith("backup_") and filename.endswith(".db"):
                backup_path = os.path.join(self.backup_dir, filename)
                info_path = backup_path.replace(".db", ".json")

                # 读取备份信息
                info = {
                    "filename": filename,
                    "path": backup_path,
                    "size": os.path.getsize(backup_path),
                    "created_at": datetime.fromtimestamp(
                        os.path.getmtime(backup_path)
                    ).isoformat()
                }

                if os.path.exists(info_path):
                    try:
                        with open(info_path, 'r', encoding='utf-8') as f:
                            additional_info = json.load(f)
                            info.update(additional_info)
                    except:
                        pass

                backups.append(info)

        # 按创建时间倒序排列
        backups.sort(key=lambda x: x["created_at"], reverse=True)

        return backups

    def delete_backup(self, backup_path: str) -> bool:
        """
        删除备份

        Args:
            backup_path: 备份文件路径

        Returns:
            是否删除成功
        """
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)

            # 删除对应的备份信息文件
            info_path = backup_path.replace(".db", ".json")
            if os.path.exists(info_path):
                os.remove(info_path)

            return True
        except Exception as e:
            print(f"删除备份失败: {str(e)}")
            return False

    def export_data(self, export_path: str) -> bool:
        """
        导出数据为JSON格式

        Args:
            export_path: 导出文件路径

        Returns:
            是否导出成功
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row

            # 获取所有表名
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()

            data = {}

            # 导出每个表的数据
            for table in tables:
                table_name = table[0]
                cursor.execute(f"SELECT * FROM {table_name}")
                rows = cursor.fetchall()

                data[table_name] = [dict(row) for row in rows]

            conn.close()

            # 保存为JSON文件
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            print(f"导出数据失败: {str(e)}")
            return False

    def import_data(self, import_path: str) -> bool:
        """
        从JSON文件导入数据

        Args:
            import_path: 导入文件路径

        Returns:
            是否导入成功
        """
        try:
            # 读取JSON文件
            with open(import_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 导入每个表的数据
            for table_name, rows in data.items():
                if not rows:
                    continue

                # 获取列名
                columns = list(rows[0].keys())
                placeholders = ', '.join(['?' for _ in columns])

                # 清空表
                cursor.execute(f"DELETE FROM {table_name}")

                # 插入数据
                for row in rows:
                    values = [row[col] for col in columns]
                    cursor.execute(
                        f"INSERT INTO {table_name} ({', '.join(columns)}) "
                        f"VALUES ({placeholders})",
                        values
                    )

            conn.commit()
            conn.close()

            return True
        except Exception as e:
            print(f"导入数据失败: {str(e)}")
            return False

    def create_full_backup(self, description: str = "") -> str:
        """
        创建完整备份（包括数据库和数据导出）

        Args:
            description: 备份描述

        Returns:
            备份文件路径
        """
        # 创建临时目录
        temp_dir = os.path.join(self.backup_dir, "temp")
        os.makedirs(temp_dir, exist_ok=True)

        try:
            # 复制数据库
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            db_backup = os.path.join(temp_dir, "database.db")
            shutil.copy2(self.db_path, db_backup)

            # 导出数据为JSON
            json_export = os.path.join(temp_dir, "data.json")
            self.export_data(json_export)

            # 创建备份信息
            info = {
                "timestamp": timestamp,
                "description": description,
                "created_at": datetime.now().isoformat()
            }
            info_path = os.path.join(temp_dir, "info.json")
            with open(info_path, 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=2)

            # 创建ZIP压缩包
            zip_filename = f"full_backup_{timestamp}.zip"
            zip_path = os.path.join(self.backup_dir, zip_filename)

            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(temp_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, temp_dir)
                        zipf.write(file_path, arcname)

            return zip_path
        finally:
            # 清理临时目录
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
