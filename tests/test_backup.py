import pytest
import os
import json
import tarfile
from pathlib import Path
from datetime import datetime
from src.monitor.backup import BackupManager


class TestBackup:
    """测试备份系统"""
    
    @pytest.fixture
    def backup_manager(self, tmp_path):
        backup_dir = tmp_path / "backups"
        data_dir = tmp_path / "data"
        data_dir.mkdir(parents=True)
        
        # 创建测试数据
        db_file = data_dir / "crypto.db"
        db_file.write_text("test database content")
        
        config_file = data_dir / "config.yaml"
        config_file.write_text("exchange:\n  name: binance")
        
        return BackupManager(
            backup_dir=str(backup_dir),
            data_dir=str(data_dir)
        )
    
    def test_backup_manager_initialization(self, backup_manager):
        """测试备份管理器初始化"""
        assert backup_manager.backup_dir.exists()
    
    def test_create_backup(self, backup_manager):
        """测试创建备份"""
        backup_file = backup_manager.create_backup("test_backup")
        
        assert backup_file.exists()
        assert backup_file.name.endswith(".tar.gz")
    
    def test_backup_contents(self, backup_manager):
        """测试备份内容"""
        backup_file = backup_manager.create_backup("test_backup")
        
        # 解压检查内容
        with tarfile.open(backup_file, "r:gz") as tar:
            names = tar.getnames()
            assert any("crypto.db" in n for n in names)
            assert any("config.yaml" in n for n in names)
    
    def test_list_backups(self, backup_manager):
        """测试列出备份"""
        backup_manager.create_backup("backup1")
        backup_manager.create_backup("backup2")
        
        backups = backup_manager.list_backups()
        
        assert len(backups) == 2
    
    def test_restore_backup(self, backup_manager, tmp_path):
        """测试恢复备份"""
        # 创建备份
        backup_file = backup_manager.create_backup("test_backup")
        
        # 修改原文件
        db_file = backup_manager.data_dir / "crypto.db"
        db_file.write_text("modified content")
        
        # 恢复
        backup_manager.restore_backup(backup_file.name)
        
        # 验证恢复
        assert "test database content" in db_file.read_text()
    
    def test_delete_backup(self, backup_manager):
        """测试删除备份"""
        backup_file = backup_manager.create_backup("test_backup")
        
        assert backup_file.exists()
        
        backup_manager.delete_backup(backup_file.name)
        
        assert not backup_file.exists()
    
    def test_auto_backup_name(self, backup_manager):
        """测试自动备份命名"""
        backup_file = backup_manager.create_backup()
        
        # 文件名应包含日期
        assert datetime.now().strftime("%Y%m%d") in backup_file.name
    
    def test_backup_metadata(self, backup_manager):
        """测试备份元数据"""
        backup_file = backup_manager.create_backup("test_backup")
        
        metadata = backup_manager.get_backup_metadata(backup_file.name)
        
        assert "created_at" in metadata
        assert "size" in metadata
        assert "files" in metadata
    
    def test_rotate_backups(self, backup_manager):
        """测试备份轮转（保留最近N个）"""
        # 创建多个备份
        for i in range(5):
            backup_manager.create_backup(f"backup_{i}")
        
        # 轮转保留 3 个
        backup_manager.rotate_backups(keep_count=3)
        
        backups = backup_manager.list_backups()
        assert len(backups) == 3
    
    def test_backup_size(self, backup_manager):
        """测试备份大小"""
        backup_file = backup_manager.create_backup("test_backup")
        
        size = backup_manager.get_backup_size(backup_file.name)
        
        assert size > 0
