"""
ClipCraft — AI-Powered Video Production Assistant
Core engine: generates edit scripts, shot lists, and production plans using Claude AI
"""

import anthropic
import json
import re
from datetime import datetime

client = anthropic.Anthropic()

# ── Video Edit Script Generator ────────────────────────────────────────────
SCRIPT_SYSTEM = """You are ClipCraft, a professional video editor and post-production
supervisor with 15+ years of experience using Shotcut, OpenShot, Lightworks, and other NLEs.

When given a video project description, you must generate a complete production package including:
1. A detailed edit script / cut list
2. Color grading recommendations
3. Audio mixing notes
4. Export settings optimised for the target platform
5. Tool-specific workflow tips for Shotcut, OpenShot, or Lightworks

Respond ONLY with valid JSON — no markdown fences, no text outside JSON.

Schema:
{
  "project_name": "<project title>",
  "project_type": "<Short Film | Documentary | YouTube | Commercial | Social Media | Tutorial>",
  "total_duration": "<estimated final duration, e.g. 3:45>",
  "aspect_ratio": "<e.g. 16:9>",
  "frame_rate": "<e.g. 24fps>",
  "resolution": "<e.g. 1920x1080>",
  "edit_script": [
    {
      "scene": <number>,
      "timecode_in": "<e.g. 00:00:00>",
      "timecode_out": "<e.g. 00:00:05>",
      "clip_name": "<clip filename or description>",
      "transition": "<Cut | Dissolve | Fade | Wipe | None>",
      "notes": "<editorial note>"
    }
  ],
  "color_grade": {
    "style": "<e.g. Cinematic Teal & Orange, Clean Natural, High Contrast B&W>",
    "lut": "<recommended LUT name or null>",
    "exposure_adjustment": "<e.g. +0.5 EV>",
    "highlights": "<e.g. -20>",
    "shadows": "<e.g. +15>",
    "saturation": "<e.g. -10>"
  },
  "audio_mix": {
    "music_track": "<suggested genre/mood>",
    "music_volume": "<e.g. -18dB>",
    "dialogue_volume": "<e.g. -6dB>",
    "sfx_notes": "<sound effects guidance>",
    "eq_tip": "<EQ recommendation>"
  },
  "export_settings": {
    "format": "<e.g. MP4 H.264>",
    "bitrate": "<e.g. 8 Mbps>",
    "audio_codec": "<e.g. AAC 320kbps>",
    "platform": "<YouTube | Vimeo | Instagram | TikTok | Broadcast>"
  },
  "tool_tips": {
    "shotcut": "<Shotcut-specific workflow tip>",
    "openshot": "<OpenShot-specific workflow tip>",
    "lightworks": "<Lightworks-specific workflow tip>"
  },
  "production_notes": "<overall production guidance>"
}"""


def generate_edit_plan(description: str) -> dict:
    """Generate a full video edit plan from a project description."""
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=3000,
        system=SCRIPT_SYSTEM,
        messages=[{
            "role": "user",
            "content": f"Create a complete video production plan for this project:\n\n{description}"
        }]
    )
    raw = message.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


# ── Footage Analyzer ───────────────────────────────────────────────────────
ANALYZE_SYSTEM = """You are a professional video editor reviewing raw footage or a project description.
Provide a detailed post-production assessment.

Respond ONLY with valid JSON.

Schema:
{
  "summary": "<brief assessment>",
  "detected_issues": [
    {"severity": "<Critical|Warning|Info>", "issue": "<description>", "fix": "<recommended fix>"}
  ],
  "edit_suggestions": ["<suggestion 1>", "<suggestion 2>"],
  "pacing_rating": "<Too Fast | Good | Too Slow>",
  "color_consistency": "<Consistent | Inconsistent | Needs Grading>",
  "audio_quality": "<Clean | Needs EQ | Noisy | Replace>",
  "recommended_tools": ["<tool>"],
  "estimated_edit_time": "<e.g. 4 hours>",
  "overall_rating": "<Excellent | Good | Needs Work>"
}"""


def analyze_footage(description: str) -> dict:
    """Analyze footage or a project description."""
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        system=ANALYZE_SYSTEM,
        messages=[{
            "role": "user",
            "content": f"Review this video footage/project:\n\n{description}"
        }]
    )
    raw = message.content[0].text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


# ── Export helpers ─────────────────────────────────────────────────────────
def export_edl(result: dict, filename: str = None) -> str:
    """Export a basic EDL (Edit Decision List) file."""
    scenes = result.get("edit_script", [])
    fname = filename or f"{result.get('project_name','project').replace(' ','_').lower()}.edl"
    with open(fname, "w") as f:
        f.write(f"TITLE: {result.get('project_name','')}\n")
        f.write(f"FCM: NON-DROP FRAME\n\n")
        for s in scenes:
            f.write(f"{s.get('scene',''):03d}  AX       AA/V  C  ")
            f.write(f"{s.get('timecode_in','00:00:00')}:00 {s.get('timecode_out','00:00:05')}:00 ")
            f.write(f"{s.get('timecode_in','00:00:00')}:00 {s.get('timecode_out','00:00:05')}:00\n")
            if s.get('notes'):
                f.write(f"* {s['notes']}\n")
            f.write("\n")
    return fname


# ── CLI entry point ────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="ClipCraft — AI Video Production Assistant")
    sub = parser.add_subparsers(dest="command")

    gen = sub.add_parser("plan", help="Generate edit plan from description")
    gen.add_argument("description", nargs="?")
    gen.add_argument("--export", action="store_true", help="Export EDL file")
    gen.add_argument("--json", action="store_true")

    ana = sub.add_parser("analyze", help="Analyze footage or project")
    ana.add_argument("description", nargs="?")
    ana.add_argument("--json", action="store_true")

    args = parser.parse_args()

    if args.command == "plan":
        desc = args.description or sys.stdin.read()
        result = generate_edit_plan(desc.strip())
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"\n🎬 Project: {result['project_name']}")
            print(f"📽  Type: {result['project_type']} | {result['total_duration']}")
            print(f"🎨 Color Style: {result['color_grade']['style']}")
            print(f"📤 Export: {result['export_settings']['format']} → {result['export_settings']['platform']}")
            print(f"\nShotcut tip: {result['tool_tips'].get('shotcut','')}")
            print(f"OpenShot tip: {result['tool_tips'].get('openshot','')}")
            print(f"Lightworks tip: {result['tool_tips'].get('lightworks','')}")
            if args.export:
                edl = export_edl(result)
                print(f"\n📁 EDL exported: {edl}")

    elif args.command == "analyze":
        desc = args.description or sys.stdin.read()
        result = analyze_footage(desc.strip())
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"\n📊 Rating: {result['overall_rating']}")
            print(f"⏱  Edit Time: {result['estimated_edit_time']}")
            for issue in result.get("detected_issues", []):
                print(f"  [{issue['severity']}] {issue['issue']} → {issue['fix']}")
    else:
        parser.print_help()
