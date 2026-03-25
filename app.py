"""
ClipCraft — AI Video Production Assistant
Flask web application
Run: python app.py → http://localhost:5000
"""

import os
from flask import Flask, request, jsonify, render_template_string
from src.engine import generate_edit_plan, analyze_footage

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>ClipCraft — AI Video Production Assistant</title>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;600;700&family=Mulish:wght@300;400;500;600&display=swap" rel="stylesheet"/>
<style>
  :root {
    --bg:      #0c0c0e;
    --surface: #131318;
    --panel:   #1a1a22;
    --border:  #2a2a38;
    --accent:  #ff3d6b;
    --gold:    #ffd700;
    --blue:    #4d9fff;
    --green:   #00e5a0;
    --warn:    #ff9f00;
    --text:    #e0dff0;
    --muted:   #5a596e;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Mulish', sans-serif;
    min-height: 100vh;
  }

  /* Film grain overlay */
  body::after {
    content: '';
    position: fixed; inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='0.03'/%3E%3C/svg%3E");
    pointer-events: none;
    z-index: 999;
    opacity: .4;
  }

  header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 1.1rem 2rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .logo {
    font-family: 'Oswald', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: .1em;
    text-transform: uppercase;
  }
  .logo .clip { color: var(--accent); }
  .logo .craft { color: var(--text); }

  .tagline {
    font-size: .7rem;
    color: var(--muted);
    letter-spacing: .18em;
    text-transform: uppercase;
    margin-top: .2rem;
    font-family: 'Mulish', sans-serif;
  }

  .header-right {
    display: flex;
    gap: 1.2rem;
    align-items: center;
    font-size: .72rem;
    color: var(--muted);
  }

  .rec-dot {
    width: 8px; height: 8px;
    background: var(--accent);
    border-radius: 50%;
    display: inline-block;
    margin-right: 5px;
    animation: blink 1.2s infinite;
  }
  @keyframes blink { 0%,100%{opacity:1} 50%{opacity:.2} }

  /* Tabs */
  .tabs {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 0 2rem;
    display: flex;
    gap: 0;
  }
  .tab {
    padding: .8rem 1.5rem;
    font-size: .75rem;
    font-weight: 600;
    letter-spacing: .1em;
    text-transform: uppercase;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 2px solid transparent;
    transition: all .2s;
  }
  .tab:hover { color: var(--text); }
  .tab.active { color: var(--accent); border-bottom-color: var(--accent); }

  /* Layout */
  .workspace {
    display: grid;
    grid-template-columns: 380px 1fr;
    min-height: calc(100vh - 112px);
  }
  @media(max-width:900px){ .workspace{ grid-template-columns:1fr; } }

  /* Left */
  .left-panel {
    background: var(--surface);
    border-right: 1px solid var(--border);
    padding: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 1.2rem;
  }

  .field-label {
    font-size: .65rem;
    letter-spacing: .18em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: .4rem;
    font-weight: 600;
  }

  textarea {
    width: 100%;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--text);
    font-family: 'Mulish', sans-serif;
    font-size: .88rem;
    padding: .8rem;
    outline: none;
    resize: vertical;
    line-height: 1.6;
    transition: border-color .2s, box-shadow .2s;
  }
  textarea:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(255,61,107,.1);
  }
  #mainInput { height: 180px; }
  #analyzeInput { height: 220px; }

  .sample-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: .5rem;
  }
  .chip {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--muted);
    font-size: .7rem;
    padding: .5rem .7rem;
    cursor: pointer;
    transition: all .2s;
    font-family: 'Mulish', sans-serif;
    font-weight: 500;
    text-align: left;
  }
  .chip:hover { border-color: var(--accent); color: var(--accent); }

  .run-btn {
    background: var(--accent);
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: .9rem;
    font-family: 'Oswald', sans-serif;
    font-size: 1rem;
    letter-spacing: .1em;
    text-transform: uppercase;
    cursor: pointer;
    transition: opacity .2s, transform .1s;
  }
  .run-btn:hover { opacity: .85; }
  .run-btn:active { transform: scale(.98); }
  .run-btn:disabled { opacity: .4; cursor: not-allowed; }

  /* Right */
  .right-panel {
    padding: 1.5rem 2rem;
    overflow-y: auto;
  }

  .empty-state {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 1rem;
    color: var(--muted);
    text-align: center;
  }
  .empty-icon { font-size: 4rem; opacity: .2; }
  .empty-title {
    font-family: 'Oswald', sans-serif;
    font-size: 1.5rem;
    letter-spacing: .08em;
    text-transform: uppercase;
  }

  /* Result UI */
  .metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: .9rem;
    margin-bottom: 1.5rem;
  }
  .metric-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem;
  }
  .metric-label {
    font-size: .6rem;
    letter-spacing: .15em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: .35rem;
    font-weight: 600;
  }
  .metric-value {
    font-family: 'Oswald', sans-serif;
    font-size: 1.3rem;
    letter-spacing: .05em;
    color: var(--accent);
  }
  .metric-sub { font-size: .75rem; color: var(--muted); margin-top: .2rem; }

  .section-title {
    font-size: .65rem;
    letter-spacing: .2em;
    text-transform: uppercase;
    color: var(--muted);
    font-weight: 600;
    margin: 1.2rem 0 .6rem;
    padding-bottom: .4rem;
    border-bottom: 1px solid var(--border);
  }

  /* Timeline */
  .timeline { display: flex; flex-direction: column; gap: .5rem; margin-bottom: 1.2rem; }
  .scene-row {
    display: grid;
    grid-template-columns: 40px 110px 110px 90px 1fr;
    gap: .8rem;
    align-items: center;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: .6rem .9rem;
    font-size: .82rem;
    transition: border-color .15s;
  }
  .scene-row:hover { border-color: var(--accent); }
  .scene-num {
    font-family: 'Oswald', sans-serif;
    font-size: 1rem;
    color: var(--accent);
  }
  .tc { font-family: monospace; font-size: .78rem; color: var(--muted); }
  .trans-badge {
    font-size: .65rem;
    padding: 2px 7px;
    border-radius: 3px;
    background: rgba(255,61,107,.12);
    color: var(--accent);
    font-weight: 600;
    letter-spacing: .05em;
    text-align: center;
  }
  .scene-note { font-size: .8rem; color: var(--muted); }

  /* Color grade */
  .grade-panel {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 1.2rem;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: .8rem;
  }
  .grade-item .label { font-size: .62rem; color: var(--muted); letter-spacing: .1em; text-transform: uppercase; margin-bottom: .2rem; }
  .grade-item .value { font-size: .9rem; color: var(--gold); font-weight: 600; }

  /* Tool tips */
  .tool-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: .9rem 1rem;
    margin-bottom: .6rem;
    display: flex;
    gap: .8rem;
    align-items: flex-start;
  }
  .tool-name {
    font-family: 'Oswald', sans-serif;
    font-size: .85rem;
    letter-spacing: .06em;
    text-transform: uppercase;
    color: var(--blue);
    min-width: 90px;
    margin-top: 2px;
  }
  .tool-tip { font-size: .85rem; color: var(--muted); line-height: 1.5; }

  /* Issues */
  .issue {
    display: flex;
    gap: .8rem;
    padding: .75rem;
    border-radius: 6px;
    margin-bottom: .5rem;
    font-size: .85rem;
  }
  .issue.Critical { background: rgba(255,61,107,.08); border-left: 3px solid var(--accent); }
  .issue.Warning  { background: rgba(255,159,0,.08);  border-left: 3px solid var(--warn); }
  .issue.Info     { background: rgba(77,159,255,.06); border-left: 3px solid var(--blue); }
  .issue-badge {
    font-size: .6rem; font-weight: 700; padding: 2px 6px; border-radius: 3px;
    white-space: nowrap; align-self: flex-start; margin-top: 2px; letter-spacing: .05em;
  }
  .Critical .issue-badge { background: var(--accent); color: #fff; }
  .Warning  .issue-badge { background: var(--warn);   color: #000; }
  .Info     .issue-badge { background: var(--blue);   color: #fff; }

  .tag {
    display: inline-block;
    background: rgba(77,159,255,.1);
    border: 1px solid rgba(77,159,255,.25);
    border-radius: 4px;
    padding: .25rem .7rem;
    font-size: .72rem;
    color: var(--blue);
    margin: .2rem;
  }

  .spinner {
    width: 14px; height: 14px;
    border: 2px solid rgba(255,255,255,.3);
    border-top-color: #fff;
    border-radius: 50%;
    animation: spin .6s linear infinite;
    display: inline-block;
    margin-right: 6px;
    vertical-align: middle;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  @keyframes fadeUp {
    from { opacity:0; transform:translateY(10px); }
    to   { opacity:1; transform:translateY(0); }
  }
  .fade-in { animation: fadeUp .35s ease forwards; }
</style>
</head>
<body>

<header>
  <div>
    <div class="logo"><span class="clip">Clip</span><span class="craft">Craft</span></div>
    <div class="tagline">AI Video Production Assistant // Shotcut · OpenShot · Lightworks</div>
  </div>
  <div class="header-right">
    <span><span class="rec-dot"></span>AI Online</span>
    <span id="clock"></span>
  </div>
</header>

<div class="tabs">
  <div class="tab active" onclick="switchTab('plan',this)">🎬 Generate Edit Plan</div>
  <div class="tab" onclick="switchTab('analyze',this)">🔍 Analyze Footage</div>
</div>

<div class="workspace">
  <div class="left-panel">

    <div id="tab-plan-input">
      <div class="field-label">Quick samples</div>
      <div class="sample-grid">
        <button class="chip" onclick="loadSample('youtube')">▶ YouTube Video</button>
        <button class="chip" onclick="loadSample('shortfilm')">🎥 Short Film</button>
        <button class="chip" onclick="loadSample('commercial')">📺 TV Commercial</button>
        <button class="chip" onclick="loadSample('social')">📱 Social Reel</button>
      </div>
      <div style="margin-top:.8rem;">
        <div class="field-label">Describe your video project</div>
        <textarea id="mainInput" placeholder="Describe your video project...

Example: A 3-minute YouTube tutorial showing how to set up a home studio. Talking head shots with B-roll of equipment. Professional but friendly tone. Export for YouTube 1080p."></textarea>
      </div>
    </div>

    <div id="tab-analyze-input" style="display:none;">
      <div class="field-label">Describe your footage or paste project notes</div>
      <textarea id="analyzeInput" placeholder="Describe your footage or paste your project notes for analysis...

Example: I have 45 minutes of raw interview footage shot in 4K, mixed lighting conditions, some shaky handheld shots. Background noise in several clips. Need to cut to 8 minutes for YouTube."></textarea>
    </div>

    <button class="run-btn" id="runBtn" onclick="runAction()">▶ Run ClipCraft AI</button>
    <div id="statusMsg" style="font-size:.72rem;color:var(--muted);"></div>
  </div>

  <div class="right-panel" id="rightPanel">
    <div class="empty-state" id="emptyState">
      <div class="empty-icon">🎬</div>
      <div class="empty-title">Ready to Roll</div>
      <div style="font-size:.85rem;">Describe your project to generate an AI edit plan</div>
    </div>
    <div id="output" style="display:none;"></div>
  </div>
</div>

<script>
let currentTab = 'plan';

setInterval(() => {
  document.getElementById('clock').textContent =
    new Date().toLocaleTimeString('en-US', {hour12: false});
}, 1000);

function switchTab(tab, el) {
  currentTab = tab;
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  el.classList.add('active');
  document.getElementById('tab-plan-input').style.display    = tab === 'plan'    ? 'block' : 'none';
  document.getElementById('tab-analyze-input').style.display = tab === 'analyze' ? 'block' : 'none';
  document.getElementById('emptyState').style.display = 'flex';
  document.getElementById('output').style.display = 'none';
}

const SAMPLES = {
  youtube: "A 5-minute YouTube tutorial on beginner Python programming. Talking head with screen capture B-roll, clean minimal look, upbeat background music. Export for YouTube 1080p 30fps.",
  shortfilm: "A 10-minute dramatic short film about a detective solving a night-time mystery. Multiple indoor and outdoor scenes, cinematic colour grade, original score. Film festival submission 24fps.",
  commercial: "A 30-second TV commercial for a new coffee brand. Fast-paced product shots, lifestyle footage of people enjoying coffee, warm orange colour grade. Broadcast-ready master + social cutdown.",
  social: "A 60-second Instagram Reel / TikTok showcasing a fashion brand's new collection. Vertical 9:16 format, trending transitions, upbeat music, bold typography overlays."
};

function loadSample(key) {
  document.getElementById('mainInput').value = SAMPLES[key];
}

async function runAction() {
  const btn = document.getElementById('runBtn');
  const status = document.getElementById('statusMsg');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span>Processing...';
  document.getElementById('emptyState').style.display = 'none';
  document.getElementById('output').style.display = 'none';

  try {
    let res, data;
    if (currentTab === 'plan') {
      const desc = document.getElementById('mainInput').value.trim();
      if (!desc) { alert('Please describe your video project.'); return; }
      status.textContent = '🎬 Generating edit plan...';
      res = await fetch('/plan', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({description: desc})
      });
      data = await res.json();
      if (data.error) throw new Error(data.error);
      renderPlan(data);
    } else {
      const desc = document.getElementById('analyzeInput').value.trim();
      if (!desc) { alert('Please describe your footage.'); return; }
      status.textContent = '🔍 Analysing footage...';
      res = await fetch('/analyze', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({description: desc})
      });
      data = await res.json();
      if (data.error) throw new Error(data.error);
      renderAnalyze(data);
    }
    status.textContent = '✅ Done';
  } catch(e) {
    status.textContent = '❌ ' + e.message;
    document.getElementById('emptyState').style.display = 'flex';
  } finally {
    btn.disabled = false;
    btn.innerHTML = '▶ Run ClipCraft AI';
  }
}

function renderPlan(d) {
  const ex = d.export_settings || {};
  const cg = d.color_grade || {};
  const am = d.audio_mix || {};
  const tt = d.tool_tips || {};

  const scenes = (d.edit_script || []).map((s, i) => `
    <div class="scene-row fade-in" style="animation-delay:${i*0.04}s">
      <span class="scene-num">${s.scene}</span>
      <span class="tc">${s.timecode_in}</span>
      <span class="tc">${s.timecode_out}</span>
      <span class="trans-badge">${s.transition}</span>
      <span class="scene-note">${s.clip_name} ${s.notes ? '· ' + s.notes : ''}</span>
    </div>`).join('');

  document.getElementById('output').innerHTML = `
    <div class="fade-in">
      <div class="metric-grid">
        <div class="metric-card">
          <div class="metric-label">Project</div>
          <div class="metric-value" style="font-size:.95rem;color:var(--text)">${d.project_name}</div>
          <div class="metric-sub">${d.project_type}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Duration</div>
          <div class="metric-value">${d.total_duration}</div>
          <div class="metric-sub">${d.frame_rate} · ${d.aspect_ratio}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Resolution</div>
          <div class="metric-value" style="font-size:1rem">${d.resolution}</div>
          <div class="metric-sub">${ex.platform}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Export</div>
          <div class="metric-value" style="font-size:.95rem;color:var(--green)">${ex.format}</div>
          <div class="metric-sub">${ex.bitrate}</div>
        </div>
      </div>

      <div class="section-title">✂ Edit Timeline (${(d.edit_script||[]).length} scenes)</div>
      <div class="timeline">${scenes}</div>

      <div class="section-title">🎨 Color Grade</div>
      <div class="grade-panel">
        <div class="grade-item"><div class="label">Style</div><div class="value">${cg.style}</div></div>
        <div class="grade-item"><div class="label">LUT</div><div class="value">${cg.lut || 'None'}</div></div>
        <div class="grade-item"><div class="label">Exposure</div><div class="value">${cg.exposure_adjustment}</div></div>
        <div class="grade-item"><div class="label">Highlights</div><div class="value">${cg.highlights}</div></div>
        <div class="grade-item"><div class="label">Shadows</div><div class="value">${cg.shadows}</div></div>
        <div class="grade-item"><div class="label">Saturation</div><div class="value">${cg.saturation}</div></div>
      </div>

      <div class="section-title">🔊 Audio Mix</div>
      <div class="grade-panel">
        <div class="grade-item"><div class="label">Music</div><div class="value">${am.music_track}</div></div>
        <div class="grade-item"><div class="label">Music Level</div><div class="value">${am.music_volume}</div></div>
        <div class="grade-item"><div class="label">Dialogue</div><div class="value">${am.dialogue_volume}</div></div>
        <div class="grade-item"><div class="label">EQ Tip</div><div class="value" style="font-size:.78rem">${am.eq_tip}</div></div>
      </div>

      <div class="section-title">🛠 Tool-Specific Tips</div>
      <div class="tool-card"><span class="tool-name">Shotcut</span><span class="tool-tip">${tt.shotcut || '—'}</span></div>
      <div class="tool-card"><span class="tool-name">OpenShot</span><span class="tool-tip">${tt.openshot || '—'}</span></div>
      <div class="tool-card"><span class="tool-name">Lightworks</span><span class="tool-tip">${tt.lightworks || '—'}</span></div>

      <div class="section-title">📝 Production Notes</div>
      <div style="background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:1rem;font-size:.88rem;color:var(--muted);line-height:1.7">${d.production_notes || '—'}</div>
    </div>`;

  document.getElementById('output').style.display = 'block';
  document.getElementById('rightPanel').scrollTop = 0;
}

function renderAnalyze(d) {
  const issues = (d.detected_issues || []).map(i => `
    <div class="issue ${i.severity}">
      <span class="issue-badge">${i.severity}</span>
      <div>
        <div style="font-weight:600;margin-bottom:.2rem">${i.issue}</div>
        <div style="font-size:.8rem;color:var(--muted)">Fix: ${i.fix}</div>
      </div>
    </div>`).join('');

  const tips = (d.edit_suggestions || []).map(t =>
    `<div style="padding:.5rem 0;border-bottom:1px solid var(--border);font-size:.85rem">💡 ${t}</div>`
  ).join('');

  const tools = (d.recommended_tools || []).map(t => `<span class="tag">${t}</span>`).join('');

  const ratingColor = d.overall_rating === 'Excellent' ? 'var(--green)'
    : d.overall_rating === 'Good' ? 'var(--blue)' : 'var(--warn)';

  document.getElementById('output').innerHTML = `
    <div class="fade-in">
      <div class="metric-grid">
        <div class="metric-card">
          <div class="metric-label">Overall Rating</div>
          <div class="metric-value" style="color:${ratingColor}">${d.overall_rating}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Est. Edit Time</div>
          <div class="metric-value" style="font-size:1rem">${d.estimated_edit_time}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Pacing</div>
          <div class="metric-value" style="font-size:1rem;color:var(--gold)">${d.pacing_rating}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Audio Quality</div>
          <div class="metric-value" style="font-size:1rem;color:var(--blue)">${d.audio_quality}</div>
        </div>
      </div>

      <div class="section-title">Summary</div>
      <div style="background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:1rem;font-size:.9rem;color:var(--text);line-height:1.7;margin-bottom:1rem">${d.summary}</div>

      <div class="section-title">Issues Found (${(d.detected_issues||[]).length})</div>
      ${issues || '<div style="color:var(--muted);font-size:.85rem;padding:.5rem">No issues found ✅</div>'}

      <div class="section-title">Edit Suggestions</div>
      <div style="background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:.5rem 1rem;margin-bottom:1rem">${tips}</div>

      <div class="section-title">Recommended Tools</div>
      <div>${tools}</div>
    </div>`;

  document.getElementById('output').style.display = 'block';
  document.getElementById('rightPanel').scrollTop = 0;
}
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/plan", methods=["POST"])
def plan():
    data = request.get_json(force=True)
    desc = data.get("description", "").strip()
    if not desc:
        return jsonify({"error": "No description provided"}), 400
    try:
        return jsonify(generate_edit_plan(desc))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True)
    desc = data.get("description", "").strip()
    if not desc:
        return jsonify({"error": "No description provided"}), 400
    try:
        return jsonify(analyze_footage(desc))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port  = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
