# 🎬 ClipCraft — AI Video Production Assistant

ClipCraft is a full-stack AI tool that generates professional **video edit plans**, **cut lists (EDL)**, **color grade settings**, and **audio mix notes** from plain English project descriptions — and analyses raw footage for issues and optimisation opportunities.

Built with **Claude AI (Anthropic)**, **Python**, and **Flask**. Designed for video professionals working with **Shotcut**, **OpenShot**, and **Lightworks**.

---

## ✨ Features

### Generate Edit Plan Mode
- 🎬 **AI Edit Script** — scene-by-scene cut list with timecodes and transitions
- 🎨 **Color Grade Recipe** — style, LUT, exposure, highlights, shadows, saturation
- 🔊 **Audio Mix Notes** — music levels, dialogue EQ, SFX guidance
- 📤 **Export Settings** — platform-optimised (YouTube, Instagram, TikTok, Broadcast)
- 🛠️ **Tool-Specific Tips** — dedicated workflow advice for Shotcut, OpenShot, Lightworks
- 📋 **EDL Export** — standard Edit Decision List file for any NLE

### Analyze Footage Mode
- 🔍 **Footage Review** — Critical / Warning / Info issue detection
- 💡 **Edit Suggestions** — pacing, cutting, and structure improvements
- ⏱️ **Edit Time Estimate** — realistic post-production hours
- 🎯 **Audio & Color Assessment** — quality ratings with fix recommendations

---

## 📁 Project Structure

```
clipcraft/
├── app.py               # Flask web dashboard
├── src/
│   └── engine.py        # Claude AI video production engine
├── samples/
│   ├── youtube_tutorial.edl     # Sample EDL file
│   └── shotcut_workflow.md      # Shotcut workflow reference
├── exports/             # Generated EDL files saved here
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/clipcraft.git
cd clipcraft
```

### 2. Set up environment

```bash
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Add your Anthropic API key
```

Get a free key → [https://console.anthropic.com](https://console.anthropic.com)

---

## 🖥️ Usage

### Web Dashboard

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000)

**Generate Tab:** Describe your video project → get full edit plan
**Analyze Tab:** Describe your footage → get professional review

### CLI Mode

```bash
# Generate an edit plan
echo "5-minute YouTube tutorial, talking head + screen capture, export 1080p" | python src/engine.py plan

# Analyze footage
echo "45 minutes raw interview footage, mixed lighting, noisy audio" | python src/engine.py analyze

# Export EDL file
python src/engine.py plan "Short film 10 min, cinematic grade" --export

# Raw JSON output
python src/engine.py plan "30 second commercial" --json
```

---

## 🛠️ Supported Video Tools

| Tool | Speciality |
|------|-----------|
| **Shotcut** | Free, cross-platform NLE — great for YouTube & social content |
| **OpenShot** | Beginner-friendly open-source editor with Python API |
| **Lightworks** | Professional broadcast-grade NLE used in Hollywood productions |

---

## 📄 License

MIT — free to use, modify, and distribute.

---

*Built for the AI Research Video Production Initiative — demonstrating how Claude AI can accelerate video editing workflows, post-production planning, and digital asset creation.*
