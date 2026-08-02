"""Build the bilingual 3-5 minute RadeonHome submission video.

The source simulation clip, RGB/depth frames, and dashboard screenshots are
all retained under ``docs/demo``. English narration is synthesized locally by
macOS ``say``; bilingual captions are rendered into every segment with Pillow.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "demo"
RUN = SOURCE / "latest_dashboard_run"
BUILD = ROOT / "tmp" / "submission_video"
OUTPUT = ROOT / "output" / "video" / "RadeonHome_Track3_Demo_20260802.mp4"
WIDTH, HEIGHT = 1280, 720

FONT_EN = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_CJK = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"


CUES = [
    ("INTRO", "title", "RadeonHome is a failure-aware mobile manipulation system for small home spaces.", "RadeonHome 是面向小型家庭空间的故障感知移动操作系统。"),
    ("INTRO", "title", "It runs Genesis on an AMD Radeon GPU through ROCm. Every simulator clip in this video comes from a recorded physical experiment.", "系统通过 ROCm 在 AMD Radeon GPU 上运行 Genesis。视频中每段仿真画面都来自真实记录的物理实验。"),
    ("SYSTEM", "architecture", "A user gives a natural-language request, such as placing household trash in the trash bin.", "用户输入自然语言任务，例如将生活垃圾放入垃圾桶。"),
    ("SYSTEM", "architecture", "Local Qwen3-4B explains the intent, but it is not allowed to send robot joint commands.", "本地 Qwen3-4B 负责解释意图，但不允许直接发送机器人关节命令。"),
    ("SYSTEM", "architecture", "A validated task schema, A-star room planner, docking transform, and physical Franka controller execute the task.", "经验证的任务模式、A 星室内规划、停靠坐标变换和 Franka 物理控制器共同执行任务。"),
    ("SYSTEM", "architecture", "Success requires bilateral finger contact, payload retention, and verified placement. No weld, latch, teleport, or programmatic attachment is used.", "成功必须同时满足双侧手指接触、物体保持和放置验证。不使用焊接、锁定、瞬移或程序化附着。"),
    ("INTERFACE", "dashboard_ready", "The local control center confirms that the semantic map is loaded and Qwen is online.", "本地控制中心确认语义地图已加载，且 Qwen 已在线。"),
    ("INTERFACE", "dashboard_plan", "The command is parsed into a constrained pick-and-place task before any physical motion begins.", "在任何物理运动开始之前，指令先被解析为受约束的抓取放置任务。"),
    ("INTERFACE", "dashboard_plan", "The preview displays the semantic docks and the complete pickup and delivery route for auditability.", "预览界面展示语义停靠点以及完整的取货和送达路线，便于审核。"),
    ("REAL GENESIS RUN", "simulation", "This is the latest real Radeon Cloud run, using seed twenty twenty-six zero seven zero seven and the official Franka collision asset.", "这是最新的 Radeon Cloud 真实运行，使用种子 20260707 和官方 Franka 碰撞资产。"),
    ("REAL GENESIS RUN", "simulation", "The mobile base starts from a varying pose and follows an obstacle-inflated A-star path to the coffee table.", "移动底盘从可变起始位姿出发，沿障碍物膨胀后的 A 星路径前往咖啡桌。"),
    ("REAL GENESIS RUN", "simulation", "At the pickup dock, the room pose is transformed into the MJCF world frame and the arm approaches the package.", "到达取货停靠位后，房间位姿被转换到 MJCF 世界坐标，机械臂接近包裹。"),
    ("REAL GENESIS RUN", "simulation", "The gripper establishes bilateral physical contact and lifts the object by about eighteen centimeters.", "夹爪建立双侧真实物理接触，并将物体提升约 18 厘米。"),
    ("REAL GENESIS RUN", "simulation", "During transport, the controller monitors hand-relative payload drift at every route checkpoint while keeping the verified grasp heading.", "运输过程中，控制器在每个路径检查点监测物体相对手部的漂移，并保持已验证的抓取朝向。"),
    ("REAL GENESIS RUN", "simulation", "At the trash bin, a payload-aware release target compensates for the measured object offset before opening the fingers.", "到达垃圾桶后，负载感知释放目标会在张开夹爪前补偿已测量的物体偏移。"),
    ("REAL GENESIS RUN", "simulation", "The run completes only after the object settles below the bin rim and all physical checks pass.", "只有当物体在桶沿下方稳定，且所有物理检查通过后，运行才会标记完成。"),
    ("MEASURED EVIDENCE", "evidence_grasp", "The same run records RGB frames, metric depth arrays, contact data, the MP4, and a structured JSON result.", "同一次运行同时记录 RGB 帧、米制深度数组、接触数据、MP4 和结构化 JSON 结果。"),
    ("MEASURED EVIDENCE", "evidence_lift", "This trial recorded forty-three contact samples, a lift of zero point one eight meters, and three thousand five hundred forty-one control steps.", "本次试验记录了 43 个接触样本、0.18 米提升高度和 3541 个控制步。"),
    ("MEASURED EVIDENCE", "evidence_place", "Grasp, payload retention, and placement all passed. Final horizontal placement error was sixteen point three millimeters.", "抓取、载荷保持和放置全部通过。最终水平放置误差为 16.3 毫米。"),
    ("AMD ROCm", "performance", "The final metrics-only pipeline completed in seventy-one point four seconds at forty-nine point six control steps per second.", "最终无视频指标管线用时 71.4 秒，吞吐量为每秒 49.6 个控制步。"),
    ("AMD ROCm", "performance", "With video recording enabled, the same task completed in ninety-four point seven seconds at thirty-seven point four steps per second and produced three hundred thirty-one frames.", "开启视频后，同一任务用时 94.7 秒，吞吐量为每秒 37.4 步，并生成 331 帧。"),
    ("AMD ROCm", "performance", "Peak video-run memory was about nine point three gigabytes, with thirty-five percent mean GPU utilization and seventy-eight watts peak power.", "视频运行峰值显存约 9.3 GB，平均 GPU 利用率 35%，峰值功耗 78 瓦。"),
    ("ABLATION", "ablation", "We also ran a matched ablation using the same two seeds, the same two-hundred-gram package, and the same navigation and transport settings.", "我们还使用相同的两个种子、相同的 200 克包裹和相同的导航运输参数进行了配对消融。"),
    ("ABLATION", "ablation", "Suspended gripper-only carry succeeded in two out of two trials.", "纯夹爪悬空运输在两次试验中全部成功。"),
    ("ABLATION", "ablation", "Support-tray carry failed in both trials with slip monitoring on, and also failed in both trials with monitoring off.", "托盘运输在开启滑移检测时两次均失败，关闭检测后两次仍失败。"),
    ("ABLATION", "ablation", "All four failures happened while unloading from the support. We keep this negative result and do not claim the tray is currently better.", "四次失败都发生在从托盘卸载时。我们保留这一负结果，不宣称当前托盘方案更好。"),
    ("RESULT", "dashboard_completed", "The dashboard links the completed route, the physical result, the simulation video, and the final RGB and depth evidence.", "控制面板将完整路线、物理结果、仿真视频以及最终 RGB 和深度证据连接起来。"),
    ("RESULT", "dashboard_completed_media", "Across the retained multi-object evaluation, RadeonHome completed fifteen of seventeen physical-contact tasks, including the two disclosed tall-carton failures.", "在保留的多物体评测中，RadeonHome 完成了 17 个物理接触任务中的 15 个，包括披露的两次高纸盒失败。"),
    ("LIMITATIONS", "close", "Current semantic locations use simulator ground truth, and the base is planar position-controlled rather than a wheel-dynamics sim-to-real claim.", "当前语义位置使用仿真器真值，底盘为平面位置控制，不宣称轮式动力学仿真到现实迁移。"),
    ("OPEN SOURCE", "close", "The repository includes source code, reproduction commands, raw successful and failed JSON, the ROCm benchmark, the ablation, and the technical report.", "仓库包含源代码、复现命令、成功与失败原始 JSON、ROCm 基准、消融实验和技术报告。"),
    ("THANK YOU", "close", "RadeonHome demonstrates an auditable path from language to navigation, physical grasping, transport, placement, and honest failure analysis on AMD Radeon and ROCm.", "RadeonHome 展示了在 AMD Radeon 和 ROCm 上从语言到导航、物理抓取、运输、放置和诚实失败分析的可审核链路。"),
]


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def probe_duration(path: Path) -> float:
    completed = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(completed.stdout.strip())


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def fit_image(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGB")
    scale = min(WIDTH / image.width, HEIGHT / image.height)
    resized = image.resize((int(image.width * scale), int(image.height * scale)))
    canvas = Image.new("RGB", (WIDTH, HEIGHT), "#07101d")
    canvas.paste(resized, ((WIDTH - resized.width) // 2, (HEIGHT - resized.height) // 2))
    return canvas


def title_base() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), "#081426")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((90, 95, 1190, 610), radius=28, fill="#101f36", outline="#2f70c9", width=3)
    draw.text((140, 155), "RadeonHome", font=font(FONT_BOLD, 68), fill="#ffffff")
    draw.text((143, 245), "Failure-Aware Mobile Manipulation", font=font(FONT_BOLD, 34), fill="#7fdbca")
    draw.text((143, 300), "AMD Radeon / ROCm Track 3 - Physical AI", font=font(FONT_EN, 29), fill="#b8ccdf")
    draw.rounded_rectangle((143, 382, 620, 462), radius=14, fill="#ec7a2d")
    draw.text((174, 404), "Language -> Navigation -> Grasp -> Place", font=font(FONT_BOLD, 22), fill="#10121a")
    draw.text((143, 500), "Wang Xunx  |  2026-08-02", font=font(FONT_EN, 22), fill="#91a8c2")
    return image


def architecture_base() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), "#081426")
    draw = ImageDraw.Draw(image)
    draw.text((70, 55), "Auditable System Architecture", font=font(FONT_BOLD, 42), fill="#ffffff")
    boxes = [
        (70, 165, 290, 300, "Local Qwen3-4B", "intent only", "#2f70c9"),
        (340, 165, 560, 300, "Safety schema", "validated task", "#ec7a2d"),
        (610, 165, 830, 300, "A* + docking", "room to MJCF", "#2f70c9"),
        (880, 165, 1150, 300, "Genesis Franka", "physical contact", "#ec7a2d"),
    ]
    for x1, y1, x2, y2, title, sub, color in boxes:
        draw.rounded_rectangle((x1, y1, x2, y2), radius=16, fill="#13233e", outline=color, width=3)
        draw.text((x1 + 20, y1 + 34), title, font=font(FONT_BOLD, 22), fill="#ffffff")
        draw.text((x1 + 20, y1 + 78), sub, font=font(FONT_EN, 19), fill="#9cb1c9")
    for x in (300, 570, 840):
        draw.line((x, 232, x + 30, 232), fill="#7fdbca", width=4)
        draw.polygon([(x + 30, 232), (x + 18, 224), (x + 18, 240)], fill="#7fdbca")
    draw.rounded_rectangle((250, 365, 1030, 485), radius=18, fill="#101f36", outline="#7fdbca", width=2)
    draw.text((290, 395), "Contact + slip + placement checks -> RGB / depth / JSON / MP4", font=font(FONT_BOLD, 24), fill="#7fdbca")
    draw.text((290, 438), "Physical success is recorded only after every check passes", font=font(FONT_EN, 22), fill="#b8ccdf")
    return image


def table_base(title: str, headers: list[str], rows: list[list[str]], accent: str) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), "#081426")
    draw = ImageDraw.Draw(image)
    draw.text((70, 55), title, font=font(FONT_BOLD, 42), fill="#ffffff")
    left, top, right = 80, 155, 1200
    row_h = 82
    cols = len(headers)
    col_w = (right - left) // cols
    for row_index, row in enumerate([headers, *rows]):
        y1 = top + row_index * row_h
        fill = accent if row_index == 0 else ("#13233e" if row_index % 2 else "#101f36")
        for col_index, value in enumerate(row):
            x1 = left + col_index * col_w
            draw.rectangle((x1, y1, x1 + col_w, y1 + row_h), fill=fill, outline="#46617f", width=1)
            text_font = font(FONT_BOLD if row_index == 0 else FONT_EN, 21)
            draw.multiline_text((x1 + 16, y1 + 20), "\n".join(textwrap.wrap(value, 22)), font=text_font, fill="#ffffff", spacing=4)
    return image


def evidence_base(rgb_name: str) -> Image.Image:
    rgb = fit_image(RUN / rgb_name)
    depth = fit_image(RUN / rgb_name.replace(".png", "_depth.png"))
    image = Image.new("RGB", (WIDTH, HEIGHT), "#081426")
    rgb = rgb.resize((620, 349))
    depth = depth.resize((620, 349))
    image.paste(rgb, (15, 130))
    image.paste(depth, (645, 130))
    draw = ImageDraw.Draw(image)
    draw.text((45, 55), "Genesis RGB", font=font(FONT_BOLD, 30), fill="#ffffff")
    draw.text((675, 55), "Metric depth visualization", font=font(FONT_BOLD, 30), fill="#7fdbca")
    return image


def close_base() -> Image.Image:
    image = title_base()
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((720, 375, 1120, 480), radius=16, fill="#2f70c9")
    draw.text((765, 402), "github.com/520lake/RadeonHome", font=font(FONT_BOLD, 19), fill="#ffffff")
    return image


def base_for(visual: str) -> Image.Image:
    if visual == "title":
        return title_base()
    if visual == "architecture":
        return architecture_base()
    if visual.startswith("dashboard_"):
        return fit_image(SOURCE / f"{visual}.png")
    if visual == "evidence_grasp":
        return evidence_base("03_grasp.png")
    if visual == "evidence_lift":
        return evidence_base("04_physical_lift.png")
    if visual == "evidence_place":
        return evidence_base("08_released_and_settled.png")
    if visual == "performance":
        return table_base(
            "Final ROCm Video Overhead Benchmark",
            ["Metric", "Video off", "Video on"],
            [
                ["Outcome", "Success", "Success"],
                ["Wall time", "71.36 s", "94.74 s"],
                ["Throughput", "49.62 steps/s", "37.38 steps/s"],
                ["Peak VRAM", "8,861 MiB", "9,310 MiB"],
                ["Mean / peak power", "29.76 / 45 W", "54.43 / 78 W"],
            ],
            "#2f70c9",
        )
    if visual == "ablation":
        return table_base(
            "Matched Heavy-Package Ablation",
            ["Condition", "Success", "Observed outcome"],
            [
                ["Gripper-only lifted", "2 / 2", "Success"],
                ["Support + slip on", "0 / 2", "Lost while unloading"],
                ["Support + slip off", "0 / 2", "Lost while unloading"],
            ],
            "#ec7a2d",
        )
    if visual == "close":
        return close_base()
    raise ValueError(visual)


def wrap_by_pixels(draw: ImageDraw.ImageDraw, text: str, text_font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=text_font) <= width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def caption_overlay(section: str, english: str, chinese: str) -> Image.Image:
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rounded_rectangle((940, 24, 1252, 70), radius=12, fill=(16, 31, 54, 225), outline="#7fdbca", width=2)
    draw.text((960, 35), section, font=font(FONT_BOLD, 20), fill="#ffffff")
    draw.rounded_rectangle((24, 535, 1256, 706), radius=15, fill=(3, 10, 20, 220))
    en_font, zh_font = font(FONT_BOLD, 28), font(FONT_CJK, 27)
    en_lines = wrap_by_pixels(draw, english, en_font, 1165)[:2]
    y = 555
    for line in en_lines:
        draw.text((58, y), line, font=en_font, fill="#ffffff")
        y += 35
    zh_lines = textwrap.wrap(chinese, 42)[:2]
    y = max(y + 4, 628)
    for line in zh_lines:
        draw.text((58, y), line, font=zh_font, fill="#7fdbca")
        y += 35
    return overlay


def render_still(index: int, section: str, visual: str, english: str, chinese: str, audio: Path, duration: float) -> Path:
    base = base_for(visual).convert("RGBA")
    composed = Image.alpha_composite(base, caption_overlay(section, english, chinese)).convert("RGB")
    frame = BUILD / f"frame-{index:02d}.png"
    segment = BUILD / f"segment-{index:02d}.mp4"
    composed.save(frame)
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-i", str(frame), "-i", str(audio),
        "-t", f"{duration:.3f}", "-vf", "fps=30",
        "-af", "apad", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-movflags", "+faststart", str(segment),
    ])
    return segment


def render_simulation(index: int, section: str, english: str, chinese: str, audio: Path, duration: float, source_start: float, source_duration: float) -> Path:
    overlay_path = BUILD / f"overlay-{index:02d}.png"
    caption_overlay(section, english, chinese).save(overlay_path)
    segment = BUILD / f"segment-{index:02d}.mp4"
    speed = duration / source_duration
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{source_start:.3f}", "-t", f"{source_duration:.3f}",
        "-i", str(RUN / "mobile_mjcf_pipeline.mp4"),
        "-loop", "1", "-i", str(overlay_path), "-i", str(audio),
        "-filter_complex", f"[0:v]scale={WIDTH}:{HEIGHT},setpts={speed:.8f}*PTS[v];[v][1:v]overlay=0:0,fps=30[out]",
        "-map", "[out]", "-map", "2:a", "-t", f"{duration:.3f}",
        "-af", "apad", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-movflags", "+faststart", str(segment),
    ])
    return segment


def main() -> None:
    for executable in ("ffmpeg", "ffprobe", "say"):
        if shutil.which(executable) is None:
            raise SystemExit(f"Missing required executable: {executable}")
    result = json.loads((RUN / "mobile_mjcf_pipeline_result.json").read_text())
    if not result.get("transport_success"):
        raise SystemExit("Refusing to build: retained demo source is not successful")
    BUILD.mkdir(parents=True, exist_ok=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    prepared = []
    for index, (section, visual, english, chinese) in enumerate(CUES):
        audio = BUILD / f"narration-{index:02d}.aiff"
        run(["say", "-v", "Samantha", "-r", "142", "-o", str(audio), english])
        duration = probe_duration(audio) + 0.45
        prepared.append((index, section, visual, english, chinese, audio, duration))

    simulation = [item for item in prepared if item[2] == "simulation"]
    sim_total_audio = sum(item[-1] for item in simulation)
    sim_source_total = probe_duration(RUN / "mobile_mjcf_pipeline.mp4")
    sim_offset = 0.0
    segments: list[Path] = []
    for index, section, visual, english, chinese, audio, duration in prepared:
        if visual == "simulation":
            source_duration = sim_source_total * duration / sim_total_audio
            segment = render_simulation(index, section, english, chinese, audio, duration, sim_offset, source_duration)
            sim_offset += source_duration
        else:
            segment = render_still(index, section, visual, english, chinese, audio, duration)
        segments.append(segment)

    concat = BUILD / "concat.txt"
    concat.write_text("".join(f"file '{path}'\n" for path in segments), encoding="utf-8")
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy",
        "-movflags", "+faststart", str(OUTPUT),
    ])
    duration = probe_duration(OUTPUT)
    if not 180 <= duration <= 300:
        raise SystemExit(f"Final duration {duration:.2f}s is outside the required 3-5 minutes")
    print(json.dumps({"output": str(OUTPUT), "duration_s": duration, "cue_count": len(CUES)}, indent=2))


if __name__ == "__main__":
    main()
