"""
Strategy Scheduler - 策略调度器

支持:
- 间隔任务 (每 N 秒运行)
- Cron 任务 (定时运行)
"""

import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Callable, Dict, Any, Optional
from croniter import croniter


class StrategyScheduler:
    """策略调度器"""
    
    def __init__(self):
        self.jobs: Dict[str, Dict[str, Any]] = {}
        self.running = False
        self._task: Optional[asyncio.Task] = None
    
    def add_interval_job(
        self,
        name: str,
        callback: Callable,
        interval_seconds: int,
        start_immediately: bool = False
    ) -> str:
        """添加间隔任务"""
        job_id = str(uuid.uuid4())[:8]
        
        self.jobs[job_id] = {
            "name": name,
            "type": "interval",
            "callback": callback,
            "interval": interval_seconds,
            "paused": False,
            "last_run": None,
            "next_run": datetime.now() + timedelta(seconds=interval_seconds),
            "run_count": 0
        }
        
        if start_immediately:
            self.jobs[job_id]["next_run"] = datetime.now()
        
        return job_id
    
    def add_cron_job(
        self,
        name: str,
        callback: Callable,
        cron_expr: str
    ) -> str:
        """添加 cron 任务"""
        job_id = str(uuid.uuid4())[:8]
        
        # 计算下次运行时间
        cron = croniter(cron_expr, datetime.now())
        next_run = cron.get_next(datetime)
        
        self.jobs[job_id] = {
            "name": name,
            "type": "cron",
            "callback": callback,
            "cron_expr": cron_expr,
            "cron_iter": cron,
            "paused": False,
            "last_run": None,
            "next_run": next_run,
            "run_count": 0
        }
        
        return job_id
    
    def remove_job(self, job_id: str) -> bool:
        """移除任务"""
        if job_id in self.jobs:
            del self.jobs[job_id]
            return True
        return False
    
    def get_jobs(self) -> Dict[str, Dict]:
        """获取所有任务"""
        return self.jobs.copy()
    
    def get_job_status(self, job_id: str) -> Optional[Dict]:
        """获取任务状态"""
        if job_id not in self.jobs:
            return None
        
        job = self.jobs[job_id]
        return {
            "name": job["name"],
            "type": job["type"],
            "running": not job["paused"],
            "paused": job["paused"],
            "next_run": job["next_run"].isoformat() if job["next_run"] else None,
            "last_run": job["last_run"].isoformat() if job["last_run"] else None,
            "run_count": job["run_count"]
        }
    
    def pause_job(self, job_id: str) -> bool:
        """暂停任务"""
        if job_id in self.jobs:
            self.jobs[job_id]["paused"] = True
            return True
        return False
    
    def resume_job(self, job_id: str) -> bool:
        """恢复任务"""
        if job_id in self.jobs:
            self.jobs[job_id]["paused"] = False
            return True
        return False
    
    def get_next_run_time(self, job_id: str) -> Optional[datetime]:
        """获取下次运行时间"""
        if job_id in self.jobs:
            return self.jobs[job_id]["next_run"]
        return None
    
    async def _run_job(self, job_id: str):
        """执行任务"""
        if job_id not in self.jobs:
            return
        
        job = self.jobs[job_id]
        
        try:
            if asyncio.iscoroutinefunction(job["callback"]):
                await job["callback"]()
            else:
                job["callback"]()
            
            job["last_run"] = datetime.now()
            job["run_count"] += 1
            
        except Exception as e:
            print(f"Job {job_id} error: {e}")
        
        # 更新下次运行时间
        if job["type"] == "interval":
            job["next_run"] = datetime.now() + timedelta(seconds=job["interval"])
        elif job["type"] == "cron":
            job["next_run"] = job["cron_iter"].get_next(datetime)
    
    async def start(self):
        """启动调度器"""
        self.running = True
        self._task = asyncio.create_task(self._run_loop())
    
    async def stop(self):
        """停止调度器"""
        self.running = False
        if self._task:
            self._task.cancel()
    
    async def _run_loop(self):
        """主循环"""
        while self.running:
            now = datetime.now()
            
            for job_id, job in list(self.jobs.items()):
                if job["paused"]:
                    continue
                
                if job["next_run"] and job["next_run"] <= now:
                    await self._run_job(job_id)
            
            # 每 1 秒检查一次
            await asyncio.sleep(1)
