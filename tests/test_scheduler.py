import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime, timedelta

class TestScheduler:
    """测试策略调度器"""
    
    @pytest.fixture
    def scheduler(self):
        from src.strategy.scheduler import StrategyScheduler
        return StrategyScheduler()
    
    def test_scheduler_initialization(self, scheduler):
        """测试调度器初始化"""
        assert scheduler.jobs == {}
        assert scheduler.running == False
    
    def test_add_interval_job(self, scheduler):
        """测试添加间隔任务"""
        callback = MagicMock()
        job_id = scheduler.add_interval_job(
            name="test_job",
            callback=callback,
            interval_seconds=60
        )
        
        assert job_id in scheduler.jobs
        assert scheduler.jobs[job_id]["type"] == "interval"
        assert scheduler.jobs[job_id]["interval"] == 60
    
    def test_add_cron_job(self, scheduler):
        """测试添加 cron 任务"""
        callback = MagicMock()
        job_id = scheduler.add_cron_job(
            name="daily_check",
            callback=callback,
            cron_expr="0 9 * * *"  # 每天 9:00
        )
        
        assert job_id in scheduler.jobs
        assert scheduler.jobs[job_id]["type"] == "cron"
    
    def test_remove_job(self, scheduler):
        """测试移除任务"""
        callback = MagicMock()
        job_id = scheduler.add_interval_job("test", callback, 60)
        
        assert job_id in scheduler.jobs
        
        scheduler.remove_job(job_id)
        assert job_id not in scheduler.jobs
    
    def test_get_jobs(self, scheduler):
        """测试获取任务列表"""
        callback = MagicMock()
        
        scheduler.add_interval_job("job1", callback, 60)
        scheduler.add_interval_job("job2", callback, 120)
        
        jobs = scheduler.get_jobs()
        assert len(jobs) == 2
    
    @pytest.mark.asyncio
    async def test_run_interval_job(self, scheduler):
        """测试运行间隔任务"""
        callback = AsyncMock()
        job_id = scheduler.add_interval_job("test", callback, 1)
        
        # 手动触发一次
        await scheduler._run_job(job_id)
        
        callback.assert_called_once()
    
    def test_next_run_time(self, scheduler):
        """测试下次运行时间"""
        callback = MagicMock()
        job_id = scheduler.add_interval_job("test", callback, 60)
        
        next_run = scheduler.get_next_run_time(job_id)
        assert next_run is not None
        assert isinstance(next_run, datetime)
    
    def test_job_status(self, scheduler):
        """测试任务状态"""
        callback = MagicMock()
        job_id = scheduler.add_interval_job("test", callback, 60)
        
        status = scheduler.get_job_status(job_id)
        assert "name" in status
        assert "type" in status
        assert "running" in status
        assert "next_run" in status
    
    def test_pause_resume_job(self, scheduler):
        """测试暂停/恢复任务"""
        callback = MagicMock()
        job_id = scheduler.add_interval_job("test", callback, 60)
        
        scheduler.pause_job(job_id)
        assert scheduler.jobs[job_id]["paused"] == True
        
        scheduler.resume_job(job_id)
        assert scheduler.jobs[job_id]["paused"] == False
