#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI VIDEO FACTORY - LOCAL WORKER
Handles background task execution for local video generation
Memory-optimized for laptop environments
"""

import os
import sys
import gc
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
import json

# Project imports
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# Configuration
ASSETS_DIR = PROJECT_ROOT / "assets"
OUTPUT_DIR = PROJECT_ROOT / "output"
ENABLE_MEMORY_OPTIMIZATION = os.getenv("ENABLE_MEMORY_OPT", "1") == "1"
GC_INTERVAL = int(os.getenv("GC_INTERVAL", "2"))  # Run GC every N scenes

class LocalTask:
    """Represents a local video generation task."""
    
    def __init__(self, task_id: str, topic: str):
        self.task_id = task_id
        self.topic = topic
        self.status = "PENDING"
        self.scenes_completed = 0
        self.total_scenes = 0
        self.created_at = datetime.now()
        self.started_at = None
        self.completed_at = None
        self.error = None
        self.result_path = None
        self.memory_usage = 0
        self.processing_log = []
    
    def to_dict(self) -> Dict[str, Any]:
        uptime = None
        if self.started_at:
            uptime = (datetime.now() - self.started_at).total_seconds()
        
        return {
            "task_id": self.task_id,
            "topic": self.topic,
            "status": self.status,
            "progress": f"{self.scenes_completed}/{self.total_scenes}" if self.total_scenes > 0 else "0/0",
            "memory_usage_mb": self.memory_usage,
            "uptime_seconds": uptime,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error": self.error,
            "result_path": self.result_path
        }

class LocalTaskManager:
    """Manages local video generation tasks."""
    
    def __init__(self):
        self.tasks: Dict[str, LocalTask] = {}
    
    def create_task(self, task_id: str, topic: str) -> LocalTask:
        """Create a new task."""
        task = LocalTask(task_id, topic)
        self.tasks[task_id] = task
        print(f"[TASK] Created task {task_id} for topic: {topic}")
        return task
    
    def update_task_status(self, task_id: str, status: str, **kwargs):
        """Update task status and metadata."""
        if task_id in self.tasks:
            self.tasks[task_id].status = status
            if status == "RUNNING" and not self.tasks[task_id].started_at:
                self.tasks[task_id].started_at = datetime.now()
            for key, value in kwargs.items():
                if hasattr(self.tasks[task_id], key):
                    setattr(self.tasks[task_id], key, value)
            print(f"[TASK] {task_id}: {status}")
    
    def update_scene_progress(self, task_id: str, scenes_completed: int, total_scenes: int):
        """Update scene processing progress."""
        if task_id in self.tasks:
            self.tasks[task_id].scenes_completed = scenes_completed
            self.tasks[task_id].total_scenes = total_scenes
            progress = f"{scenes_completed}/{total_scenes}"
            print(f"[TASK] {task_id}: Progress {progress}")
    
    def mark_completed(self, task_id: str, result_path: str):
        """Mark task as completed."""
        if task_id in self.tasks:
            self.tasks[task_id].status = "COMPLETED"
            self.tasks[task_id].completed_at = datetime.now()
            self.tasks[task_id].result_path = result_path
            print(f"[TASK] {task_id}: COMPLETED - {result_path}")
    
    def mark_failed(self, task_id: str, error: str):
        """Mark task as failed."""
        if task_id in self.tasks:
            self.tasks[task_id].status = "FAILED"
            self.tasks[task_id].error = error
            self.tasks[task_id].completed_at = datetime.now()
            print(f"[TASK] {task_id}: FAILED - {error}")
    
    def get_task(self, task_id: str) -> Optional[LocalTask]:
        """Get task by ID."""
        return self.tasks.get(task_id)
    
    def get_memory_usage(self) -> int:
        """Get current memory usage in MB."""
        try:
            import psutil
            process = psutil.Process(os.getpid())
            return int(process.memory_info().rss / (1024 * 1024))
        except:
            return 0

# Global task manager
task_manager = LocalTaskManager()

def generate_video_local(topic: str) -> Dict[str, Any]:
    """
    Synchronous local video generation.
    Uses local resources only (no API subscriptions).
    Optimized for laptop memory constraints.
    """
    task_id = f"local_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"\n[LOCAL] Starting video generation: {task_id}")
    
    try:
        task_manager.create_task(task_id, topic)
        task_manager.update_task_status(task_id, "RUNNING")
        
        # Run async pipeline
        from core.pipeline import create_video_pipeline_local
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(create_video_pipeline_local(topic))
        finally:
            loop.close()
        
        # Find result
        result_path = None
        for mp4_file in OUTPUT_DIR.glob("*_final.mp4"):
            # Find the most recently created file
            if result_path is None or mp4_file.stat().st_mtime > Path(result_path).stat().st_mtime:
                result_path = str(mp4_file)
        
        if result_path:
            task_manager.mark_completed(task_id, result_path)
            
            # Memory report
            memory_usage = task_manager.get_memory_usage()
            
            return {
                "status": "success",
                "task_id": task_id,
                "result_path": result_path,
                "memory_usage_mb": memory_usage,
                "message": "Video generated successfully (local)"
            }
        else:
            raise Exception("No output video found")
            
    except Exception as e:
        error_msg = str(e)
        print(f"[LOCAL] Error: {error_msg}")
        task_manager.mark_failed(task_id, error_msg)
        
        memory_usage = task_manager.get_memory_usage()
        
        return {
            "status": "failed",
            "task_id": task_id,
            "error": error_msg,
            "memory_usage_mb": memory_usage,
            "message": "Video generation failed"
        }

def get_task_status_local(task_id: str) -> Dict[str, Any]:
    """Get status of a video generation task."""
    task = task_manager.get_task(task_id)
    
    if task:
        task_data = task.to_dict()
        task_data["memory_usage_mb"] = task_manager.get_memory_usage()
        return task_data
    else:
        return {
            "task_id": task_id,
            "status": "NOT_FOUND",
            "error": "Task not found"
        }

def optimize_memory():
    """Force garbage collection and memory cleanup."""
    print("[MEMORY] Optimizing memory...")
    
    # Force garbage collection
    collected = gc.collect()
    print(f"  [GC] Collected {collected} objects")
    
    # Get memory usage
    try:
        import psutil
        process = psutil.Process(os.getpid())
        memory_mb = int(process.memory_info().rss / (1024 * 1024))
        print(f"  [MEMORY] Current usage: {memory_mb} MB")
    except:
        pass

def monitor_memory_usage():
    """Print current memory usage statistics."""
    try:
        import psutil
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        print(f"\n[MONITOR] Memory Statistics")
        print("-" * 60)
        print(f"  RSS (Resident Set Size): {memory_info.rss / (1024*1024):.1f} MB")
        print(f"  VMS (Virtual Memory Size): {memory_info.vms / (1024*1024):.1f} MB")
        
        # Available system memory
        mem = psutil.virtual_memory()
        print(f"  Available System Memory: {mem.available / (1024*1024):.1f} MB")
        print(f"  Memory Pressure: {mem.percent}%")
        
    except ImportError:
        print("[WARN] psutil not installed - cannot monitor memory")
    except Exception as e:
        print(f"[WARN] Memory monitoring failed: {str(e)}")

def main():
    """Command-line interface for local worker."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python worker.py generate <topic>")
        print("  python worker.py status <task_id>")
        print("  python worker.py memory")
        print("\nExamples:")
        print("  python worker.py generate 'haunted mansion'")
        print("  python worker.py memory")
        print("\nNOTE: This is a LOCAL-ONLY pipeline with no API subscriptions required!")
        return
    
    command = sys.argv[1]
    
    if command == "generate":
        topic = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "mystery"
        
        print(f"\n[GENERATE] Topic: {topic}")
        print(f"[LOCAL] Using local resources only")
        
        if ENABLE_MEMORY_OPTIMIZATION:
            optimize_memory()
        
        result = generate_video_local(topic)
        print(f"\n[RESULT]")
        print(json.dumps(result, indent=2))
    
    elif command == "status":
        task_id = sys.argv[2] if len(sys.argv) > 2 else None
        
        if not task_id:
            print("[FAIL] Task ID required")
            return
        
        result = get_task_status_local(task_id)
        print(f"\n[STATUS]")
        print(json.dumps(result, indent=2))
    
    elif command == "memory":
        monitor_memory_usage()
        if ENABLE_MEMORY_OPTIMIZATION:
            optimize_memory()
    
    else:
        print(f"[FAIL] Unknown command: {command}")

if __name__ == "__main__":
    main()
