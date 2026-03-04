"""
Backup Manager - 数据备份管理

支持:
- 数据库备份
- 配置文件备份
- 自动命名
- 备份轮转
- 恢复功能
"""

import os
import tarfile
import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any


class BackupManager:
    """备份管理器"""
    
    def __init__(
        self,
        backup_dir: str = "data/backups",
        data_dir: str = "data"
    ):
        self.backup_dir = Path(backup_dir)
        self.data_dir = Path(data_dir)
        
        # 确保备份目录存在
        self.backup_dir.mkdir(parents=True, exist_ok=True)
    
    def create_backup(
        self,
        name: Optional[str] = None,
        include_db: bool = True,
        include_config: bool = True,
        include_keys: bool = False  # 默认不备份密钥
    ) -> Path:
        """创建备份"""
        # 生成备份文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = name or f"backup_{timestamp}"
        backup_file = self.backup_dir / f"{backup_name}.tar.gz"
        
        # 要备份的文件
        files_to_backup = []
        
        if include_db:
            db_file = self.data_dir / "crypto.db"
            if db_file.exists():
                files_to_backup.append(("crypto.db", db_file))
        
        if include_config:
            config_file = self.data_dir / "config.yaml"
            if config_file.exists():
                files_to_backup.append(("config.yaml", config_file))
        
        if include_keys:
            keys_dir = self.data_dir / "keys"
            if keys_dir.exists():
                files_to_backup.append(("keys", keys_dir))
        
        # 创建 tar.gz 压缩包
        with tarfile.open(backup_file, "w:gz") as tar:
            for arcname, source in files_to_backup:
                if source.is_file():
                    tar.add(source, arcname=arcname)
                elif source.is_dir():
                    tar.add(source, arcname=arcname)
        
        # 保存元数据
        metadata = {
            "name": backup_name,
            "created_at": datetime.now().isoformat(),
            "files": [f[0] for f in files_to_backup],
            "size": backup_file.stat().st_size
        }
        
        metadata_file = self.backup_dir / f"{backup_name}.json"
        metadata_file.write_text(json.dumps(metadata, indent=2))
        
        return backup_file
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """列出所有备份"""
        backups = []
        
        for metadata_file in self.backup_dir.glob("*.json"):
            try:
                metadata = json.loads(metadata_file.read_text())
                backup_file = self.backup_dir / f"{metadata['name']}.tar.gz"
                
                if backup_file.exists():
                    backups.append({
                        **metadata,
                        "filename": backup_file.name,
                        "exists": True
                    })
            except (json.JSONDecodeError, KeyError):
                continue
        
        # 按创建时间排序
        backups.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return backups
    
    def restore_backup(self, backup_filename: str) -> bool:
        """恢复备份"""
        backup_file = self.backup_dir / backup_filename
        
        if not backup_file.exists():
            raise FileNotFoundError(f"Backup not found: {backup_filename}")
        
        # 解压到临时目录
        temp_dir = self.backup_dir / "_restore_temp"
        temp_dir.mkdir(exist_ok=True)
        
        try:
            with tarfile.open(backup_file, "r:gz") as tar:
                tar.extractall(temp_dir)
            
            # 恢复文件
            for item in temp_dir.iterdir():
                if item.name == "crypto.db":
                    dest = self.data_dir / "crypto.db"
                    shutil.copy2(item, dest)
                elif item.name == "config.yaml":
                    dest = self.data_dir / "config.yaml"
                    shutil.copy2(item, dest)
                elif item.name == "keys":
                    dest = self.data_dir / "keys"
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.copytree(item, dest)
            
            return True
        
        finally:
            # 清理临时目录
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def delete_backup(self, backup_filename: str) -> bool:
        """删除备份"""
        backup_file = self.backup_dir / backup_filename
        
        if not backup_file.exists():
            return False
        
        # 删除备份文件和元数据
        backup_file.unlink()
        
        metadata_file = self.backup_dir / backup_filename.replace(".tar.gz", ".json")
        if metadata_file.exists():
            metadata_file.unlink()
        
        return True
    
    def get_backup_metadata(self, backup_filename: str) -> Dict[str, Any]:
        """获取备份元数据"""
        metadata_file = self.backup_dir / backup_filename.replace(".tar.gz", ".json")
        
        if not metadata_file.exists():
            return {}
        
        return json.loads(metadata_file.read_text())
    
    def get_backup_size(self, backup_filename: str) -> int:
        """获取备份大小（字节）"""
        backup_file = self.backup_dir / backup_filename
        
        if not backup_file.exists():
            return 0
        
        return backup_file.stat().st_size
    
    def rotate_backups(self, keep_count: int = 10):
        """轮转备份（保留最近N个）"""
        backups = self.list_backups()
        
        # 删除超过保留数量的备份
        for backup in backups[keep_count:]:
            self.delete_backup(backup["filename"])
    
    def schedule_backup(
        self,
        interval_hours: int = 24,
        keep_count: int = 7
    ):
        """设置定时备份（返回配置信息）"""
        return {
            "interval_hours": interval_hours,
            "keep_count": keep_count,
            "backup_dir": str(self.backup_dir),
            "data_dir": str(self.data_dir)
        }
