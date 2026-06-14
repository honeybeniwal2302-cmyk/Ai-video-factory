#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Video Assembly Module - Local Frame Processing
Handles Ken Burns effects, frame sequencing, and memory optimization
"""

import os
import gc
from pathlib import Path
from typing import List, Optional, Tuple
import numpy as np
from PIL import Image
from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips

class LocalFrameAssembly:
    """Local frame-based video assembly with Ken Burns effects."""
    
    def __init__(self, fps: int = 24, resolution: Tuple[int, int] = (1280, 720),
                 enable_gc: bool = True, gc_interval: int = 2):
        self.fps = fps
        self.resolution = resolution
        self.enable_gc = enable_gc
        self.gc_interval = gc_interval
        self.scenes = []
    
    def add_scene(self, frames: List[str], audio_path: str, scene_num: int):
        """Add a scene with frames and audio."""
        self.scenes.append({
            "frames": frames,
            "audio_path": audio_path,
            "scene_num": scene_num,
            "synced_path": None
        })
        print(f"[ASSEMBLY] Added scene {scene_num}: {len(frames)} frames")
    
    def create_ken_burns_clip(self, image_path: str, duration: float,
                             effect_type: str = "zoom") -> Optional['VideoClip']:
        """Create a video clip with Ken Burns effect."""
        from moviepy import VideoClip
        
        try:
            image = Image.open(image_path)
            img_array = np.array(image)
            width, height = image.size
            
            if effect_type == "zoom_in":
                def make_frame(t):
                    progress = t / duration
                    scale = 1.0 + (0.3 * progress)
                    new_w = int(width / scale)
                    new_h = int(height / scale)
                    left = (width - new_w) // 2
                    top = (height - new_h) // 2
                    
                    cropped = Image.fromarray(img_array).crop(
                        (left, top, left + new_w, top + new_h)
                    )
                    return np.array(cropped.resize((width, height)))
            
            elif effect_type == "zoom_out":
                def make_frame(t):
                    progress = t / duration
                    scale = 1.3 - (0.3 * progress)
                    new_w = int(width / scale)
                    new_h = int(height / scale)
                    left = (new_w - width) // 2
                    top = (new_h - height) // 2
                    
                    resized = Image.fromarray(img_array).resize((new_w, new_h))
                    return np.array(resized.crop((left, top, left + width, top + height)))
            
            elif effect_type == "pan_left":
                def make_frame(t):
                    progress = t / duration
                    pan_amount = int(width * 0.2 * progress)
                    cropped = Image.fromarray(img_array).crop(
                        (pan_amount, 0, pan_amount + width, height)
                    )
                    return np.array(cropped.resize((width, height)))
            
            elif effect_type == "pan_right":
                def make_frame(t):
                    progress = t / duration
                    pan_amount = int(width * 0.2 * progress)
                    cropped = Image.fromarray(img_array).crop(
                        (width - pan_amount - width, 0, width - pan_amount, height)
                    )
                    return np.array(cropped.resize((width, height)))
            
            else:  # pan_up or default
                def make_frame(t):
                    progress = t / duration
                    pan_amount = int(height * 0.2 * progress)
                    cropped = Image.fromarray(img_array).crop(
                        (0, pan_amount, width, pan_amount + height)
                    )
                    return np.array(cropped.resize((width, height)))
            
            clip = VideoClip(make_frame, duration=duration)
            clip = clip.set_fps(self.fps)
            return clip
            
        except Exception as e:
            print(f"[FAIL] Ken Burns creation failed: {str(e)}")
            return None
    
    def sync_scene(self, frames: List[str], audio_path: str, output_path: str,
                   scene_num: int) -> bool:
        """Synchronize scene frames with audio."""
        print(f"\n[SYNC] Synchronizing scene {scene_num} ({len(frames)} frames)")
        print("-" * 60)
        
        try:
            print(f"  [LOAD] Audio: {Path(audio_path).name}")
            audio_clip = AudioFileClip(audio_path)
            total_duration = audio_clip.duration
            audio_clip.close()
            
            frame_duration = total_duration / len(frames)
            print(f"  [INFO] Total duration: {total_duration:.2f}s")
            print(f"  [INFO] Frame duration: {frame_duration:.2f}s each")
            
            # Create Ken Burns clips for each frame
            effects = ["zoom_in", "pan_left", "pan_right", "zoom_out", "pan_up"]
            clips = []
            
            for idx, frame_path in enumerate(frames):
                effect = effects[idx % len(effects)]
                print(f"  [FRAME {idx+1}/{len(frames)}] {effect}...")
                
                clip = self.create_ken_burns_clip(frame_path, frame_duration, effect)
                if clip:
                    clips.append(clip)
                
                # Memory management
                if (idx + 1) % self.gc_interval == 0 and self.enable_gc:
                    gc.collect()
                    print(f"    [GC] Memory cleared")
            
            if not clips:
                print(f"[FAIL] No valid clips created")
                return False
            
            print(f"  [CONCAT] Merging {len(clips)} Ken Burns clips...")
            video = concatenate_videoclips(clips)
            
            print(f"  [LOAD] Audio: {Path(audio_path).name}")
            audio_clip = AudioFileClip(audio_path)
            
            print(f"  [ATTACH] Attaching audio...")
            final = video.with_audio(audio_clip)
            final = final.with_duration(total_duration)
            
            print(f"  [EXPORT] Writing: {Path(output_path).name}")
            final.write_videofile(
                output_path,
                fps=self.fps,
                codec="libx264",
                audio_codec="aac",
                ffmpeg_params=["-pix_fmt", "yuv420p"],
                verbose=False,
                logger=None
            )
            
            # Cleanup
            for clip in clips:
                clip.close()
            audio_clip.close()
            
            if self.enable_gc:
                gc.collect()
            
            print(f"[OK] Scene synced: {Path(output_path).name}")
            return True
            
        except Exception as e:
            print(f"[FAIL] Sync failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def sequence_scenes(self, output_path: str) -> bool:
        """Concatenate all synced scenes."""
        print(f"\n[SEQUENCE] Concatenating {len(self.scenes)} scene(s)")
        print("-" * 60)
        
        if not self.scenes:
            print(f"[FAIL] No scenes to sequence")
            return False
        
        try:
            clips = []
            
            for scene in self.scenes:
                synced_path = scene.get("synced_path")
                
                if not synced_path or not os.path.exists(synced_path):
                    print(f"  [WARN] Scene {scene['scene_num']}: file not found")
                    continue
                
                clip = VideoFileClip(synced_path)
                clips.append(clip)
                
                print(f"  [LOAD] Scene {scene['scene_num']}: {clip.duration:.1f}s")
            
            if not clips:
                print(f"[FAIL] No valid clips to concatenate")
                return False
            
            print(f"  [CONCAT] Merging {len(clips)} scene(s)...")
            final_video = concatenate_videoclips(clips)
            
            print(f"  [EXPORT] Writing final video...")
            final_video.write_videofile(
                output_path,
                fps=self.fps,
                codec="libx264",
                audio_codec="aac",
                ffmpeg_params=["-pix_fmt", "yuv420p"],
                verbose=False,
                logger=None
            )
            
            for clip in clips:
                clip.close()
            
            if self.enable_gc:
                gc.collect()
            
            file_size = os.path.getsize(output_path)
            print(f"[OK] Sequencing complete: {file_size / (1024*1024):.2f} MB")
            
            return True
            
        except Exception as e:
            print(f"[FAIL] Sequencing failed: {str(e)}")
            return False

def assemble_local_video(frames: List[str], audio_path: str, output_path: str) -> bool:
    """Simple frame-to-video assembly with Ken Burns."""
    print(f"[ASSEMBLY] Starting frame-to-video conversion")
    print("-" * 60)
    
    try:
        assembly = LocalFrameAssembly()
        return assembly.sync_scene(frames, audio_path, output_path, 1)
        
    except Exception as e:
        print(f"[FAIL] Assembly failed: {str(e)}")
        return False

# CLI
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python video_assembly.py <audio.mp3> <frame1.png> [frame2.png ...] <output.mp4>")
        print("Example: python video_assembly.py audio.mp3 frame1.png frame2.png output.mp4")
        sys.exit(1)
    
    audio_path = sys.argv[1]
    output_path = sys.argv[-1]
    frame_paths = sys.argv[2:-1]
    
    if not frame_paths:
        print("[FAIL] No frames provided")
        sys.exit(1)
    
    success = assemble_local_video(frame_paths, audio_path, output_path)
    sys.exit(0 if success else 1)
