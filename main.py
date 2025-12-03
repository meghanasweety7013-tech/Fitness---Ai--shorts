# Fitness Shorts Auto-Video Generator
# Uses:
# - gTTS for AI voice
# - moviepy for video + subtitles

from gtts import gTTS
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    TextClip,
    CompositeVideoClip,
)
import os

SCRIPT_FILE = "script.txt"
BACKGROUND_VIDEO = "background.mp4"
VOICE_FILE = "voice.mp3"
OUTPUT_VIDEO = "fitness_short.mp4"


def read_script_lines(path):
    with open(path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]
    # remove empty lines
    lines = [l for l in lines if l]
    if not lines:
        raise ValueError("script.txt is empty. Add some lines of script.")
    return lines


def create_tts_voice(text, out_path):
    tts = gTTS(text=text, lang="en")
    tts.save(out_path)
    print(f"Saved AI voice to {out_path}")


def main():
    if not os.path.exists(SCRIPT_FILE):
        raise FileNotFoundError("script.txt not found in project folder.")
    if not os.path.exists(BACKGROUND_VIDEO):
        raise FileNotFoundError("background.mp4 not found in project folder.")

    # 1. Read script
    lines = read_script_lines(SCRIPT_FILE)
    full_text = " ".join(lines)
    print("Script lines:", lines)

    # 2. Generate AI voice
    create_tts_voice(full_text, VOICE_FILE)

    # 3. Load audio + background video
    voice = AudioFileClip(VOICE_FILE)
    voice_duration = voice.duration

    bg = VideoFileClip(BACKGROUND_VIDEO)
    # make sure it's vertical; if not, resize/crop as you like
    bg = bg.resize(height=1920)  # keeps aspect ratio
    # loop background to match voice duration
    bg_looped = bg.loop(duration=voice_duration)

    # 4. Create subtitle clips (one line per equal time chunk)
    segment_duration = voice_duration / len(lines)
    subtitle_clips = []
    for i, line in enumerate(lines):
        start_t = i * segment_duration
        end_t = (i + 1) * segment_duration

        txt = TextClip(
            line,
            fontsize=60,
            color="white",
            stroke_color="black",
            stroke_width=3,
            method="caption",
            size=(bg_looped.w - 100, None),
        ).set_position(("center", "bottom")).set_start(start_t).set_end(end_t)

        subtitle_clips.append(txt)

    # 5. Combine everything
    final = CompositeVideoClip([bg_looped, *subtitle_clips])
    final = final.set_audio(voice)

    # 6. Export
    final.write_videofile(
        OUTPUT_VIDEO,
        fps=30,
        codec="libx264",
        audio_codec="aac",
    )

    print("Done! Exported:", OUTPUT_VIDEO)


if __name__ == "__main__":
    main()
  
