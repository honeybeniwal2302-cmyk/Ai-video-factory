import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from core.pipeline import orchestrate_pipeline
import asyncio


class PipelineHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory or not event.src_path.endswith(".txt"):
            return
        path = Path(event.src_path)
        time.sleep(1)
        topic = path.stem.split("_", 2)[-1].replace("_", " ")
        print(f"New script: {path.name} — running pipeline for: {topic}")
        asyncio.run(orchestrate_pipeline(topic))


if __name__ == "__main__":
    watch_dir = Path("output")
    watch_dir.mkdir(exist_ok=True)
    observer = Observer()
    observer.schedule(PipelineHandler(), str(watch_dir), recursive=False)
    observer.start()
    print(f"Watching {watch_dir}/ for new scripts...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
