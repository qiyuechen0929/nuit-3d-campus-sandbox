import base64
import os

PROJECT_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
VENDOR_DIR = os.path.join(PROJECT_DIR, "web", "vendor")
GLB_PATH = os.path.join(PROJECT_DIR, "web", "assets", "gdnst_campus.glb")
OUT_HTML = os.path.join(PROJECT_DIR, "web", "gdnst_campus_sandbox.html")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover" />
<title>广东东软学院 · 三维校园实景沙盘</title>
<style>
  :root {
    --paper: rgba(252, 250, 246, 0.90);
    --paper-solid: #fcfaf6;
    --ink: #1b222c;
    --ink-muted: #646e7a;
    --line: rgba(27, 34, 44, 0.12);
    --accent: #9b3b2e;
    --accent-soft: rgba(155, 59, 46, 0.10);
  }
  body.night-ui {
    --paper: rgba(22, 27, 34, 0.86);
    --paper-solid: #161b22;
    --ink: #eef1f5;
    --ink-muted: #93a0b0;
    --line: rgba(255, 255, 255, 0.12);
    --accent: #d97a54;
    --accent-soft: rgba(217, 122, 84, 0.18);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 100%; height: 100%; overflow: hidden; background: #dfe7ef;
    font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, sans-serif;
    color: var(--ink); user-select: none; scrollbar-width: none;
  }
  #canvas-wrap { position: fixed; inset: 0; touch-action: none; }

  /* Minimalist loading curtain */
  #loading {
    position: fixed; inset: 0; z-index: 100; background: #f5f2ec; color: #1b222c;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    transition: opacity 0.45s ease;
  }
  #loading.hidden { opacity: 0; pointer-events: none; }
  .load-bar { width: 120px; height: 2px; background: rgba(27,34,44,0.12); margin-top: 16px; overflow: hidden; position: relative; }
  .load-bar::after { content: ""; position: absolute; inset: 0; width: 45%; background: #9b3b2e; animation: slide 1.1s ease-in-out infinite; }
  @keyframes slide { 0% { transform: translateX(-100%); } 100% { transform: translateX(260%); } }

  /* Top-left Architectural Editorial Masthead */
  .masthead {
    position: fixed; top: 22px; left: 24px; z-index: 20;
    background: var(--paper); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line); border-radius: 6px; padding: 13px 18px;
    transition: background 0.3s, color 0.3s, border-color 0.3s;
  }
  .masthead h1 {
    font-family: "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
    font-size: 20px; font-weight: 700; letter-spacing: 2px; color: var(--ink); line-height: 1.2;
  }
  .masthead .sub {
    font-size: 10px; letter-spacing: 1.8px; text-transform: uppercase; color: var(--ink-muted); margin-top: 4px;
  }

  /* Left Architectural Campus Directory Drawer (Zero scrollbars) */
  #directory {
    position: fixed; top: 104px; left: 24px; width: 238px; z-index: 20;
    background: var(--paper); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line); border-radius: 6px; padding: 12px 10px;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s, background 0.3s;
  }
  #directory.hidden { transform: translateX(-275px); opacity: 0; pointer-events: none; }
  .dir-head {
    display: flex; justify-content: space-between; align-items: center;
    padding: 0 6px 8px; margin-bottom: 6px; border-bottom: 1px solid var(--line);
    font-size: 11px; letter-spacing: 1px; color: var(--ink-muted);
  }
  .dir-list { display: flex; flex-direction: column; gap: 2px; overflow: hidden; }
  .dir-item {
    display: flex; align-items: center; gap: 8px; width: 100%;
    padding: 6px 8px; border: none; border-radius: 4px; background: transparent;
    color: var(--ink); font-size: 12px; cursor: pointer; text-align: left;
    transition: background 0.14s, color 0.14s;
  }
  .dir-item:hover { background: var(--accent-soft); }
  .dir-item.active { background: var(--accent); color: #fff; }
  .dir-num { font-size: 10px; font-variant-numeric: tabular-nums; opacity: 0.55; width: 16px; flex-shrink: 0; }
  .dir-name { flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dir-tag { font-size: 10px; opacity: 0.65; flex-shrink: 0; }
  .dir-item.active .dir-num, .dir-item.active .dir-tag { opacity: 0.88; }

  /* Bottom-Center Minimalist Floating Dock */
  .dock {
    position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%); z-index: 25;
    display: flex; align-items: center; gap: 4px;
    background: var(--paper); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    border: 1px solid var(--line); border-radius: 999px; padding: 5px 7px;
    box-shadow: 0 6px 24px rgba(15, 23, 34, 0.10);
    transition: background 0.3s, border-color 0.3s;
  }
  .dock-btn {
    border: none; background: transparent; color: var(--ink); font-size: 12px; font-weight: 500;
    padding: 6px 13px; border-radius: 999px; cursor: pointer; white-space: nowrap;
    transition: background 0.15s, color 0.15s;
  }
  .dock-btn:hover { background: var(--accent-soft); }
  .dock-btn.active { background: var(--ink); color: var(--paper-solid); }
  .dock-sep { width: 1px; height: 16px; background: var(--line); margin: 0 4px; }

  /* Subtle bottom-right attribution */
  .credit {
    position: fixed; bottom: 10px; right: 16px; z-index: 15;
    font-size: 10px; color: var(--ink-muted); background: var(--paper);
    border: 1px solid var(--line); border-radius: 4px; padding: 3px 8px;
  }
  .credit a { color: var(--ink); text-decoration: none; }
  .credit a:hover { text-decoration: underline; }

  /* Refined Architectural 3D Pin Labels */
  #labels-layer { position: fixed; inset: 0; pointer-events: none; z-index: 10; overflow: hidden; }
  .pin-label {
    position: absolute; transform: translate(-50%, -100%); pointer-events: auto; cursor: pointer;
    background: var(--paper); border: 1px solid var(--line); color: var(--ink);
    padding: 3px 9px; border-radius: 3px; font-size: 11px; font-weight: 500; letter-spacing: 0.3px;
    white-space: nowrap; box-shadow: 0 2px 8px rgba(0,0,0,0.09); transition: opacity 0.2s, background 0.16s;
  }
  .pin-label:hover { background: var(--ink); color: var(--paper-solid); }
  .pin-label::after {
    content: ""; position: absolute; left: 50%; bottom: -5px; transform: translateX(-50%);
    width: 5px; height: 5px; border-radius: 50%; background: var(--accent); border: 1px solid #fff;
  }
  .pin-label.focused { background: var(--accent); color: #fff; border-color: var(--accent); }

  /* Architectural Story Card (Top-Right, warm museum gallery card) */
  #story-card {
    position: fixed; top: 64px; right: 20px; z-index: 22; width: 276px;
    background: var(--paper); backdrop-filter: blur(12px);
    border: 1px solid var(--line); border-radius: 8px; padding: 14px 16px;
    box-shadow: 0 8px 28px rgba(24, 30, 38, 0.12);
    transition: opacity 0.25s, transform 0.25s;
  }
  #story-card.hidden { opacity: 0; transform: translateY(-10px); pointer-events: none; }
  .sc-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 8px; }
  .sc-tag { font-size: 10px; color: var(--accent); letter-spacing: 1px; font-weight: 600; margin-bottom: 2px; }
  .sc-title { font-family: "Songti SC", "SimSun", Georgia, serif; font-size: 16px; font-weight: 700; color: var(--ink); }
  .sc-close { background: none; border: none; color: var(--ink-muted); font-size: 16px; cursor: pointer; padding: 0 4px; line-height: 1; }
  .sc-close:hover { color: var(--ink); }
  .sc-desc { font-size: 12px; line-height: 1.65; color: var(--ink-muted); margin: 9px 0 12px; }
  .sc-actions { display: flex; gap: 8px; }
  .sc-btn {
    flex: 1; border: 1px solid var(--line); background: var(--paper-solid); color: var(--ink);
    padding: 6px 8px; border-radius: 5px; font-size: 11px; font-weight: 500; cursor: pointer;
    transition: all 0.16s; text-align: center;
  }
  .sc-btn:hover { background: var(--ink); color: var(--paper-solid); border-color: var(--ink); }
  .sc-btn.checked { background: var(--accent); color: #fff; border-color: var(--accent); }

  /* First-Person Walk HUD */
  #walk-hud {
    position: fixed; top: 20px; left: 50%; transform: translateX(-50%); z-index: 25;
    display: flex; align-items: center; gap: 4px; padding: 5px 8px;
    background: var(--paper); backdrop-filter: blur(12px);
    border: 1px solid var(--line); border-radius: 999px;
    box-shadow: 0 6px 24px rgba(24, 30, 38, 0.14); transition: opacity 0.25s;
  }
  #walk-hud.hidden { opacity: 0; pointer-events: none; }
  .walk-pill {
    border: none; background: transparent; color: var(--ink-muted);
    padding: 5px 11px; border-radius: 999px; font-size: 11.5px; font-weight: 500; cursor: pointer;
    transition: all 0.16s;
  }
  .walk-pill:hover { color: var(--ink); background: rgba(27,34,44,0.06); }
  .walk-pill.active { background: var(--ink); color: var(--paper-solid); }
  .walk-pill.exit { color: var(--accent); font-weight: 600; }
  #walk-hint {
    position: fixed; bottom: 72px; left: 50%; transform: translateX(-50%); z-index: 24;
    background: rgba(20, 26, 34, 0.72); color: #eef2f6; backdrop-filter: blur(8px);
    padding: 5px 14px; border-radius: 999px; font-size: 11px; letter-spacing: 0.4px;
    pointer-events: none; transition: opacity 0.25s;
  }
  #walk-hint.hidden { opacity: 0; }

  /* Photo Postcard Studio Mode */
  #photo-grid {
    position: fixed; inset: 0; z-index: 21; pointer-events: none;
    background-image:
      linear-gradient(to right, rgba(255,255,255,0.22) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255,255,255,0.22) 1px, transparent 1px);
    background-size: 33.333% 33.333%;
    border: 18px solid rgba(18, 22, 28, 0.18);
    transition: opacity 0.25s;
  }
  #photo-grid.hidden { opacity: 0; }
  #photo-bar {
    position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%); z-index: 26;
    display: flex; align-items: center; gap: 10px; padding: 7px 14px;
    background: var(--paper); backdrop-filter: blur(12px);
    border: 1px solid var(--line); border-radius: 999px;
    box-shadow: 0 8px 28px rgba(24, 30, 38, 0.16); transition: opacity 0.25s;
  }
  #photo-bar.hidden { opacity: 0; pointer-events: none; }
  .photo-lbl { font-size: 11px; color: var(--ink-muted); font-weight: 500; white-space: nowrap; }
  #fov-slider { width: 88px; accent-color: var(--ink); cursor: pointer; }
  body.photo-mode .masthead, body.photo-mode #directory, body.photo-mode .dock, body.photo-mode .credit, body.photo-mode #story-card, body.photo-mode #labels-layer {
    opacity: 0 !important; pointer-events: none !important;
  }
  body.walk-mode .masthead, body.walk-mode #directory, body.walk-mode #story-card,
  body.drone-mode .masthead, body.drone-mode #directory, body.drone-mode #story-card {
    opacity: 0 !important; pointer-events: none !important;
  }

  /* GTA-Style Bottom-Left Circular Minimap Radar (#15) */
  #minimap-wrap {
    position: fixed; bottom: 22px; left: 24px; z-index: 26;
    width: 156px; height: 156px; border-radius: 50%;
    background: rgba(15, 22, 31, 0.80); backdrop-filter: blur(10px);
    border: 2px solid rgba(255, 255, 255, 0.24);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28), inset 0 0 18px rgba(0, 0, 0, 0.45);
    overflow: hidden; transition: opacity 0.25s, transform 0.25s;
  }
  #minimap-wrap.hidden { opacity: 0; transform: scale(0.88); pointer-events: none; }
  #minimap-canvas { width: 156px; height: 156px; display: block; }
  .mm-north {
    position: absolute; top: 5px; left: 50%; transform: translateX(-50%);
    font-size: 9px; font-weight: 800; color: #facc15; letter-spacing: 0.5px;
    text-shadow: 0 1px 3px rgba(0,0,0,0.8); pointer-events: none;
  }

  /* Collectible Campus Badges Pill (#9) */
  #badge-pill {
    position: fixed; top: 22px; right: 24px; z-index: 24;
    display: flex; align-items: center; gap: 7px; padding: 7px 13px;
    background: var(--paper); backdrop-filter: blur(10px);
    border: 1px solid var(--line); border-radius: 999px; cursor: pointer;
    font-size: 12px; font-weight: 600; color: var(--ink);
    box-shadow: 0 4px 16px rgba(20, 26, 34, 0.10); transition: all 0.2s;
  }
  #badge-pill:hover { background: var(--ink); color: var(--paper-solid); }
  #badge-pill .b-star { color: #d98a16; font-size: 13px; }
  #badge-pill .b-near { font-size: 10.5px; font-weight: 500; opacity: 0.72; margin-left: 2px; }
  body.photo-mode #badge-pill { opacity: 0 !important; pointer-events: none !important; }

  /* FPV Campus Drone HUD (#3) */
  #drone-hud { position: fixed; inset: 0; z-index: 23; pointer-events: none; transition: opacity 0.25s; }
  #drone-hud.hidden { opacity: 0; }
  .dh-bracket { position: absolute; width: 26px; height: 26px; border: 2px solid rgba(255,255,255,0.62); }
  .dh-tl { top: 26px; left: 26px; border-right: none; border-bottom: none; }
  .dh-tr { top: 26px; right: 26px; border-left: none; border-bottom: none; }
  .dh-bl { bottom: 26px; left: 26px; border-right: none; border-top: none; }
  .dh-br { bottom: 26px; right: 26px; border-left: none; border-top: none; }
  .dh-cross {
    position: absolute; top: 50%; left: 50%; width: 28px; height: 28px; transform: translate(-50%, -50%);
    opacity: 0.55;
  }
  .dh-cross::before, .dh-cross::after { content: ""; position: absolute; background: #fff; box-shadow: 0 0 4px rgba(0,0,0,0.6); }
  .dh-cross::before { left: 13px; top: 0; width: 2px; height: 28px; }
  .dh-cross::after { top: 13px; left: 0; height: 2px; width: 28px; }
  #drone-bar {
    position: fixed; top: 20px; left: 50%; transform: translateX(-50%); z-index: 26;
    display: flex; align-items: center; gap: 10px; padding: 6px 14px;
    background: rgba(16, 22, 30, 0.80); color: #eef4fa; backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.18); border-radius: 999px;
    font-size: 11.5px; font-variant-numeric: tabular-nums; pointer-events: auto;
    transition: opacity 0.25s;
  }
  #drone-bar.hidden { opacity: 0; pointer-events: none; }
  .dh-tag { color: #38bdf8; font-weight: 700; letter-spacing: 0.8px; }
  .dh-btn {
    border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.10); color: #fff;
    padding: 4px 10px; border-radius: 999px; font-size: 11px; cursor: pointer;
  }
  .dh-btn:hover { background: rgba(255,255,255,0.22); }
  .dh-btn.exit { background: rgba(217, 75, 58, 0.85); border-color: transparent; }

  /* 3D Wish Lantern Modal & Floating Labels (#16) */
  #lantern-modal {
    position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); z-index: 40;
    width: 310px; background: var(--paper); backdrop-filter: blur(14px);
    border: 1px solid var(--line); border-radius: 10px; padding: 16px 18px;
    box-shadow: 0 18px 48px rgba(15, 22, 32, 0.26); transition: opacity 0.22s, transform 0.22s;
  }
  #lantern-modal.hidden { opacity: 0; transform: translate(-50%, -46%); pointer-events: none; }
  .lm-title { font-family: "Songti SC", "SimSun", serif; font-size: 16px; font-weight: 700; display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
  .lm-inp {
    width: 100%; border: 1px solid var(--line); background: var(--paper-solid); color: var(--ink);
    border-radius: 6px; padding: 8px 10px; font-size: 12.5px; margin-bottom: 8px; outline: none; font-family: inherit;
  }
  .lm-inp:focus { border-color: var(--accent); }
  #lantern-labels { position: fixed; inset: 0; pointer-events: none; z-index: 12; overflow: hidden; }
  .lantern-tag {
    position: absolute; transform: translate(-50%, -100%); white-space: nowrap;
    background: rgba(34, 24, 14, 0.78); color: #fde68a; border: 1px solid rgba(251, 191, 36, 0.42);
    padding: 3px 9px; border-radius: 999px; font-size: 10.5px; letter-spacing: 0.2px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.22); transition: opacity 0.2s;
  }
  body.photo-mode #lantern-labels { opacity: 0 !important; }

  /* Cinematic Promo-Film Tour Letterbox & Caption (#5) */
  .cinema-bar {
    position: fixed; left: 0; right: 0; height: 44px; z-index: 21; background: rgba(10, 14, 20, 0.92);
    pointer-events: none; transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
  }
  #cinema-top { top: 0; transform: translateY(-100%); }
  #cinema-bot { bottom: 0; transform: translateY(100%); }
  body.cinema-mode #cinema-top, body.cinema-mode #cinema-bot { transform: translateY(0); }
  body.cinema-mode .masthead, body.cinema-mode #directory, body.cinema-mode #story-card, body.cinema-mode #labels-layer, body.cinema-mode #badge-pill {
    opacity: 0 !important; pointer-events: none !important;
  }
  #cinema-cap {
    position: fixed; left: 32px; bottom: 64px; z-index: 22; pointer-events: none;
    color: #f8fafc; text-shadow: 0 2px 14px rgba(0,0,0,0.65);
    opacity: 0; transform: translateY(10px); transition: opacity 0.45s, transform 0.45s;
  }
  body.cinema-mode #cinema-cap { opacity: 1; transform: translateY(0); }
  #cinema-cap .cc-num { font-size: 11px; letter-spacing: 2.5px; color: #facc15; font-weight: 700; margin-bottom: 4px; }
  #cinema-cap .cc-title { font-family: "Songti SC", "SimSun", serif; font-size: 26px; font-weight: 700; letter-spacing: 2px; }
  #cinema-cap .cc-sub { font-size: 12px; opacity: 0.85; margin-top: 4px; letter-spacing: 0.8px; }

  /* Mobile Touch Virtual Joystick & Action Pad */
  #touch-controls { position: fixed; inset: 0; z-index: 28; pointer-events: none; display: none; }
  body.is-touch.walk-mode #touch-controls, body.is-touch.drone-mode #touch-controls { display: block; }
  #joy-zone {
    position: fixed; bottom: 68px; left: 16px; width: 106px; height: 106px; border-radius: 50%;
    background: rgba(16, 22, 32, 0.42); backdrop-filter: blur(8px);
    border: 2px solid rgba(255, 255, 255, 0.30); pointer-events: auto; touch-action: none;
    display: flex; align-items: center; justify-content: center;
  }
  #joy-knob {
    width: 44px; height: 44px; border-radius: 50%;
    background: rgba(255, 255, 255, 0.88); box-shadow: 0 4px 14px rgba(0,0,0,0.28);
    pointer-events: none; transition: transform 0.04s linear;
  }
  #touch-actions {
    position: fixed; bottom: 68px; right: 14px; display: grid; grid-template-columns: repeat(2, 52px);
    gap: 8px; pointer-events: auto; touch-action: none;
  }
  .ta-btn {
    width: 52px; height: 52px; border-radius: 50%; border: 1.5px solid rgba(255,255,255,0.34);
    background: rgba(16, 22, 32, 0.56); backdrop-filter: blur(8px); color: #fff;
    font-size: 11.5px; font-weight: 700; display: flex; align-items: center; justify-content: center;
    box-shadow: 0 6px 18px rgba(0,0,0,0.24); user-select: none; -webkit-tap-highlight-color: transparent;
  }
  .ta-btn.primary { background: rgba(155, 59, 46, 0.88); border-color: rgba(255,255,255,0.52); }
  .ta-btn.active { background: rgba(34, 197, 94, 0.86); border-color: #fff; }

  /* Responsive Mobile Layout (iPhone / Android Portrait & Landscape) */
  @media (max-width: 768px), (pointer: coarse) {
    .masthead { top: 10px; left: 10px; padding: 8px 12px; }
    .masthead h1 { font-size: 15px; letter-spacing: 1px; }
    .masthead .sub { display: none; }
    #badge-pill { top: 10px; right: 10px; padding: 6px 10px; font-size: 11px; }
    #directory { top: 52px; left: 10px; width: 214px; max-height: 56vh; overflow-y: auto; }
    .dock {
      bottom: 10px; max-width: calc(100vw - 14px); overflow-x: auto; scrollbar-width: none;
      -webkit-overflow-scrolling: touch; padding: 4px 6px; gap: 2px;
    }
    .dock::-webkit-scrollbar, #walk-hud::-webkit-scrollbar, #drone-bar::-webkit-scrollbar { display: none; }
    .dock-btn { padding: 6px 10px; font-size: 11.5px; flex-shrink: 0; }
    #walk-hud, #drone-bar {
      top: 10px; max-width: calc(100vw - 14px); overflow-x: auto; scrollbar-width: none;
      white-space: nowrap; padding: 4px 8px;
    }
    .walk-pill { padding: 5px 9px; font-size: 11px; flex-shrink: 0; }
    #walk-hint, .credit { display: none !important; }
    #minimap-wrap { top: 56px; bottom: auto; left: 10px; width: 92px; height: 92px; }
    #minimap-canvas { width: 92px; height: 92px; }
    #story-card { top: 54px; right: 10px; width: calc(100vw - 20px); max-width: 280px; }
    #sport-hud { top: 56px; right: 10px; transform: none; width: 156px; padding: 9px 10px; }
    #sport-hud.hidden { transform: translateX(20px); }
    .sp-title { font-size: 13px; }
    .sp-stats { margin: 6px 0; padding: 5px 6px; font-size: 10px; }
    .sp-stats b { font-size: 13px; }
    .sp-tip { display: none; }
    #cinema-cap { left: 16px; bottom: 56px; }
    #cinema-cap .cc-title { font-size: 20px; }
    #photo-bar { bottom: 10px; max-width: calc(100vw - 14px); overflow-x: auto; scrollbar-width: none; }
  }

  /* Sports Mini-Game HUD (NBA 2K Shot Meter & FIFA Power Bar) */
  #sport-hud {
    position: fixed; right: 24px; top: 50%; transform: translateY(-50%); z-index: 26;
    width: 210px; background: var(--paper); backdrop-filter: blur(12px);
    border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px;
    box-shadow: 0 10px 30px rgba(20, 26, 34, 0.16); transition: opacity 0.25s, transform 0.25s;
  }
  #sport-hud.hidden { opacity: 0; transform: translateY(-50%) translateX(20px); pointer-events: none; }
  .sp-title { font-family: "Songti SC", "SimSun", serif; font-size: 15px; font-weight: 700; color: var(--ink); display: flex; justify-content: space-between; align-items: center; }
  .sp-badge { font-family: sans-serif; font-size: 10px; font-weight: 700; background: var(--accent); color: #fff; padding: 2px 6px; border-radius: 4px; }
  .sp-stats { display: flex; justify-content: space-between; margin: 10px 0; padding: 8px 10px; background: rgba(27,34,44,0.045); border-radius: 6px; font-size: 11px; color: var(--ink-muted); }
  .sp-stats b { display: block; font-size: 16px; color: var(--ink); font-variant-numeric: tabular-nums; }
  .sp-meter-wrap { position: relative; height: 14px; background: #dfe3e8; border-radius: 999px; overflow: hidden; margin: 10px 0 6px; border: 1px solid rgba(0,0,0,0.08); }
  .sp-meter-green { position: absolute; left: 66%; width: 18%; top: 0; bottom: 0; background: rgba(34, 177, 76, 0.38); border-left: 1.5px solid #1b9a42; border-right: 1.5px solid #1b9a42; }
  .sp-meter-fill { position: absolute; left: 0; top: 0; bottom: 0; width: 0%; background: linear-gradient(90deg, #3b82f6, #22c55e 72%, #ef4444); transition: width 0.02s linear; }
  .sp-tip { font-size: 10.5px; color: var(--ink-muted); line-height: 1.5; margin-bottom: 10px; }
  .sp-btn-row { display: flex; gap: 6px; }
  .sp-btn { flex: 1; border: none; background: var(--ink); color: var(--paper-solid); padding: 7px 8px; border-radius: 6px; font-size: 11.5px; font-weight: 600; cursor: pointer; user-select: none; }
  .sp-btn.sec { flex: 0 0 auto; background: rgba(27,34,44,0.08); color: var(--ink); }
  #sport-toast {
    position: fixed; top: 82px; left: 50%; transform: translateX(-50%) scale(0.92); z-index: 28;
    background: rgba(20, 26, 34, 0.88); color: #fff; padding: 8px 20px; border-radius: 999px;
    font-size: 15px; font-weight: 700; letter-spacing: 1px; pointer-events: none;
    opacity: 0; transition: opacity 0.22s, transform 0.22s; box-shadow: 0 8px 24px rgba(0,0,0,0.22);
  }
  #sport-toast.show { opacity: 1; transform: translateX(-50%) scale(1); }
  #sport-toast.gold { background: linear-gradient(135deg, #c87b1a, #e59a24); }
  #webgl-err { display: none; position: fixed; inset: 0; z-index: 200; background: #f5f2ec; color: #1b222c; align-items: center; justify-content: center; text-align: center; padding: 24px; }
</style>
</head>
<body>
<div id="canvas-wrap"></div>
<div id="labels-layer"></div>

<div id="loading">
  <div style="font-family: 'Songti SC','SimSun',serif; font-size:20px; font-weight:700; letter-spacing:3px;">广东东软学院</div>
  <div style="font-size:11px; color:#646e7a; letter-spacing:1.5px; margin-top:6px;">正在载入全校区三维实景模型</div>
  <div class="load-bar"></div>
</div>

<div id="webgl-err">
  <div>
    <h2 style="margin-bottom:8px;">当前浏览器未启用 WebGL</h2>
    <p style="font-size:13px; color:#646e7a;">请使用新版 Edge、Chrome 或 Firefox 并开启硬件加速后打开。</p>
  </div>
</div>

<div class="masthead">
  <h1>广东东软学院</h1>
  <div class="sub">NEUSOFT INSTITUTE GUANGDONG · 3D CAMPUS</div>
</div>

<div id="directory">
  <div class="dir-head">
    <span>全校建筑导览</span>
    <span style="font-size:10px;">共 12 处</span>
  </div>
  <div class="dir-list" id="dir-list"></div>
</div>

<div class="dock">
  <button class="dock-btn active" id="mode-day">白昼</button>
  <button class="dock-btn" id="mode-dusk">暮色</button>
  <button class="dock-btn" id="mode-night">夜幕</button>
  <button class="dock-btn" id="btn-weather" title="切换天气：晴 / 岭南阵雨 / 落花">☀ 晴</button>
  <div class="dock-sep"></div>
  <button class="dock-btn" id="btn-overview">全校总览</button>
  <button class="dock-btn" id="btn-walk">漫步</button>
  <button class="dock-btn" id="btn-drone">无人机</button>
  <button class="dock-btn" id="btn-lantern" title="放飞校园 3D 许愿灯">🏮 许愿灯</button>
  <button class="dock-btn" id="btn-photo">拍照</button>
  <button class="dock-btn" id="btn-audio" title="开启校园环境音效与 Lo-Fi 电台">🔇 音效</button>
  <button class="dock-btn" id="btn-tour" title="一键电影级宣传片运镜">🎬 巡游</button>
  <button class="dock-btn active" id="btn-labels">标牌</button>
  <button class="dock-btn active" id="btn-dir">目录</button>
</div>

<div id="lantern-labels"></div>

<div id="touch-controls">
  <div id="joy-zone"><div id="joy-knob"></div></div>
  <div id="touch-actions">
    <button class="ta-btn" id="ta-sprint">冲刺</button>
    <button class="ta-btn" id="ta-cam">视角</button>
    <button class="ta-btn" id="ta-crouch">蹲下</button>
    <button class="ta-btn primary" id="ta-jump">跳跃</button>
  </div>
</div>

<div id="lantern-modal" class="hidden">
  <div class="lm-title">
    <span>🏮 放飞东软许愿灯</span>
    <button class="sc-close" id="lm-close" title="关闭">×</button>
  </div>
  <input id="lm-text" class="lm-inp" type="text" maxlength="36" placeholder="写下一句校园愿望或回忆（最多36字）…" />
  <input id="lm-author" class="lm-inp" type="text" maxlength="12" placeholder="署名（选填，默认：匿名东软人）" />
  <div class="sc-actions">
    <button class="sc-btn checked" id="lm-launch">放飞许愿灯</button>
    <button class="sc-btn" id="lm-night-view">切夜幕观赏</button>
  </div>
</div>

<button id="badge-pill" title="点击查看最近隐藏彩蛋方位">
  <span class="b-star">✦</span>
  <span>彩蛋 <b id="badge-count">0</b>/12</span>
  <span class="b-near" id="badge-near"></span>
</button>

<div id="minimap-wrap" class="hidden">
  <canvas id="minimap-canvas" width="156" height="156"></canvas>
  <div class="mm-north">N</div>
</div>

<div id="drone-hud" class="hidden">
  <div class="dh-bracket dh-tl"></div>
  <div class="dh-bracket dh-tr"></div>
  <div class="dh-bracket dh-bl"></div>
  <div class="dh-bracket dh-br"></div>
  <div class="dh-cross"></div>
</div>
<div id="cinema-top" class="cinema-bar"></div>
<div id="cinema-bot" class="cinema-bar"></div>
<div id="cinema-cap">
  <div class="cc-num" id="cc-num">SCENE 01 / 06</div>
  <div class="cc-title" id="cc-title">鹭湖全景</div>
  <div class="cc-sub" id="cc-sub">广东东软学院 · 三维实景宣传巡游</div>
</div>

<div id="drone-bar" class="hidden">
  <span class="dh-tag">FPV 穿越机</span>
  <span>ALT <b id="dh-alt">28m</b></span>
  <span>SPD <b id="dh-spd">0.0m/s</b></span>
  <span>BAT <b id="dh-bat">98%</b></span>
  <button class="dh-btn" id="drone-cam-toggle">追踪视角 (V)</button>
  <button class="dh-btn exit" id="drone-exit">返航退出</button>
</div>

<div id="story-card" class="hidden">
  <div class="sc-head">
    <div>
      <div class="sc-tag" id="sc-tag">校本部</div>
      <div class="sc-title" id="sc-title">图书馆</div>
    </div>
    <button class="sc-close" id="sc-close" title="关闭">×</button>
  </div>
  <div class="sc-desc" id="sc-desc"></div>
  <div class="sc-actions">
    <button class="sc-btn" id="sc-checkin">到此一游 · <span id="sc-count">0</span></button>
    <button class="sc-btn" id="sc-walk-here">降落此处漫步</button>
  </div>
</div>

<div id="walk-hud" class="hidden">
  <button class="walk-pill active" data-spawn="0">东南门</button>
  <button class="walk-pill" data-spawn="1">图书馆广场</button>
  <button class="walk-pill" data-spawn="2">400m 跑道</button>
  <button class="walk-pill" data-spawn="3">彩虹篮球场</button>
  <button class="walk-pill" data-spawn="4">东软小镇</button>
  <div class="dock-sep"></div>
  <button class="walk-pill active" id="walk-cam-toggle">第三人称 (V)</button>
  <button class="walk-pill exit" id="walk-exit">退出漫步</button>
</div>
<div id="walk-hint" class="hidden">W A S D 移动 · Shift 冲刺 · 空格 跳跃 · C 蹲下 · F 蓄力投篮/射门 · V 切换视角 · Esc 退出</div>

<div id="sport-hud" class="hidden">
  <div class="sp-title"><span id="sp-mode-name">🏀 彩虹球场投篮</span><span class="sp-badge" id="sp-dist">0.0m</span></div>
  <div class="sp-stats">
    <div>得分<b id="sp-score">0</b></div>
    <div>连中<b id="sp-streak">0</b></div>
    <div>出手<b id="sp-tries">0</b></div>
  </div>
  <div class="sp-meter-wrap">
    <div class="sp-meter-green"></div>
    <div class="sp-meter-fill" id="sp-meter-fill"></div>
  </div>
  <div class="sp-tip" id="sp-tip">已自动锁定最近篮筐并开启抛物线辅助：长按 <b>F</b> 或下方按钮蓄力，在<b>绿区</b>松手完美空心！</div>
  <div class="sp-btn-row">
    <button class="sp-btn" id="sp-shoot-btn">长按蓄力出手 (F)</button>
    <button class="sp-btn sec" id="sp-recall-btn" title="召回球 (R)">R</button>
    <button class="sp-btn sec" id="sp-drop-btn" title="放下球 (E)">放球</button>
  </div>
</div>
<div id="sport-toast"></div>

<div id="photo-grid" class="hidden"></div>
<div id="photo-bar" class="hidden">
  <span class="photo-lbl">焦距 <span id="fov-mm">35mm</span></span>
  <input id="fov-slider" type="range" min="24" max="62" value="40" />
  <div class="dock-sep"></div>
  <button class="walk-pill active" data-grade="none">原色</button>
  <button class="walk-pill" data-grade="sky">晴空</button>
  <button class="walk-pill" data-grade="film">暖胶片</button>
  <button class="walk-pill" data-grade="blue">蓝调</button>
  <div class="dock-sep"></div>
  <button class="dock-btn active" id="photo-snap">保存明信片</button>
  <button class="walk-pill exit" id="photo-exit">退出</button>
</div>

<div class="credit">
  底图 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap (ODbL)</a> · 卫星影像 Esri · <span id="fps-readout">-- FPS</span>
</div>

<script>__THREE_JS__</script>
<script>__ORBIT_CONTROLS_JS__</script>
<script>__GLTF_LOADER_JS__</script>
<script>
const GLB_BASE64 = "__GLB_BASE64__";
const AVATAR_GLB_B64 = "__AVATAR_GLB_B64__";
const SAT_WIDE_B64 = "__SAT_WIDE_B64__";
const SAT_Z18_B64 = "__SAT_Z18_B64__";

(function () {
  try {
    const tc = document.createElement("canvas");
    if (!tc.getContext("webgl2") && !tc.getContext("webgl")) {
      document.getElementById("webgl-err").style.display = "flex";
      document.getElementById("loading").classList.add("hidden");
      return;
    }
  } catch (e) {
    document.getElementById("webgl-err").style.display = "flex";
    return;
  }

  const wrap = document.getElementById("canvas-wrap");
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance", preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  wrap.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xb6d6ee);
  scene.fog = new THREE.FogExp2(0xc4dced, 0.00024);

  const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 1.5, 7000.0);
  // Iconic lakeside panorama capturing Main Campus + Neusoft Town skyline
  const DEFAULT_CAM = { pos: new THREE.Vector3(-340, 185, -255), target: new THREE.Vector3(65, 16, -65) };
  camera.position.copy(DEFAULT_CAM.pos);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.maxPolarAngle = Math.PI * 0.486;
  controls.minDistance = 24;
  controls.maxDistance = 2200;
  controls.target.copy(DEFAULT_CAM.target);
  controls.update();

  // Warm Natural Daylight Rig
  const hemiLight = new THREE.HemisphereLight(0xc8e4fa, 0x5d7254, 0.90);
  scene.add(hemiLight);

  const sunLight = new THREE.DirectionalLight(0xfff3dd, 1.72);
  sunLight.position.set(460, 620, 340);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 2048;
  sunLight.shadow.mapSize.height = 2048;
  sunLight.shadow.camera.near = 50;
  sunLight.shadow.camera.far = 2600;
  const dSh = 950;
  sunLight.shadow.camera.left = -dSh;
  sunLight.shadow.camera.right = dSh;
  sunLight.shadow.camera.top = dSh;
  sunLight.shadow.camera.bottom = -dSh;
  sunLight.shadow.bias = -0.0005;
  scene.add(sunLight);

  const fillLight = new THREE.DirectionalLight(0x9ac8e8, 0.36);
  fillLight.position.set(-450, 280, -400);
  scene.add(fillLight);

  // Sky Dome with Soft Drifting Clouds
  const skyGeo = new THREE.SphereGeometry(4200, 40, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      topColor: { value: new THREE.Color(0x2a76bd) },
      bottomColor: { value: new THREE.Color(0xd2e6f5) },
      cloudColor: { value: new THREE.Color(0xffffff) },
      cloudAlpha: { value: 0.30 },
      uTime: { value: 0.0 },
      offset: { value: 40.0 },
      exponent: { value: 0.62 },
    },
    vertexShader: `
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform vec3 topColor;
      uniform vec3 bottomColor;
      uniform vec3 cloudColor;
      uniform float cloudAlpha;
      uniform float uTime;
      uniform float offset;
      uniform float exponent;
      varying vec3 vWorldPos;
      float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
      float noise(vec2 p){
        vec2 i = floor(p); vec2 f = fract(p); f = f*f*(3.0-2.0*f);
        return mix(mix(hash(i), hash(i+vec2(1.0,0.0)), f.x), mix(hash(i+vec2(0.0,1.0)), hash(i+vec2(1.0,1.0)), f.x), f.y);
      }
      float fbm(vec2 p){
        float v = 0.0; float a = 0.5;
        for(int i=0;i<4;i++){ v += a*noise(p); p *= 2.04; a *= 0.5; }
        return v;
      }
      void main() {
        vec3 dir = normalize(vWorldPos + vec3(0.0, offset, 0.0));
        float h = max(dir.y, 0.0);
        vec3 sky = mix(bottomColor, topColor, pow(h, exponent));
        if (dir.y > 0.04) {
          vec2 uv = dir.xz / (dir.y + 0.22) * 1.5 + vec2(uTime * 0.007, uTime * 0.003);
          float c = smoothstep(0.50, 0.80, fbm(uv));
          sky = mix(sky, cloudColor, c * cloudAlpha * smoothstep(0.04, 0.28, dir.y));
        }
        gl_FragColor = vec4(sky, 1.0);
      }
    `,
  });
  scene.add(new THREE.Mesh(skyGeo, skyMat));

  // 1024x1024 Architectural Stone-Brick & Glass PBR Textures
  function makeCampusFacadeTex(wallHex, trimHex, windowHex, cols, rows, style) {
    const w = 1024, h = 1024;
    const cD = document.createElement("canvas"); cD.width = w; cD.height = h;
    const g = cD.getContext("2d");
    const cN = document.createElement("canvas"); cN.width = w; cN.height = h;
    const gn = cN.getContext("2d");
    gn.fillStyle = "#000000"; gn.fillRect(0, 0, w, h);

    g.fillStyle = wallHex; g.fillRect(0, 0, w, h);
    let bseed = cols * 97 + rows * 53;
    const brand = () => { bseed = (bseed * 16807) % 2147483647; return (bseed - 1) / 2147483646; };
    for (let y = 0; y < h; y += 12) {
      g.fillStyle = "rgba(0,0,0,0.075)"; g.fillRect(0, y, w, 1.5);
      for (let x = (y % 24 === 0 ? 0 : 16); x < w; x += 32) {
        if (brand() > 0.55) {
          g.fillStyle = brand() > 0.5 ? "rgba(255,255,255,0.045)" : "rgba(0,0,0,0.05)";
          g.fillRect(x, y + 1.5, 30, 10);
        }
      }
    }

    const cw = w / cols, rh = h / rows;
    let seed = cols * 37 + rows * 19;
    const rand = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    for (let r = 0; r < rows; r++) {
      const y = r * rh;
      g.fillStyle = trimHex; g.fillRect(0, y, w, rh * 0.13);
      g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, y + rh * 0.13, w, 4);
      for (let c = 0; c < cols; c++) {
        const x = c * cw;
        const padX = cw * 0.15, padY = rh * 0.22;
        const ww = cw - padX * 2, wh = rh * 0.62;
        g.fillStyle = "rgba(20,25,30,0.28)"; g.fillRect(x + padX - 4, y + padY - 4, ww + 8, wh + 8);
        g.fillStyle = "#f2efe9"; g.fillRect(x + padX - 2, y + padY - 2, ww + 4, wh + 4);
        const grad = g.createLinearGradient(x + padX, y + padY, x + padX, y + padY + wh);
        grad.addColorStop(0, "#1c364d"); grad.addColorStop(0.45, windowHex); grad.addColorStop(1, "#3f6d8f");
        g.fillStyle = grad; g.fillRect(x + padX, y + padY, ww, wh);
        g.fillStyle = "rgba(210,238,255,0.22)";
        g.beginPath(); g.moveTo(x + padX, y + padY); g.lineTo(x + padX + ww * 0.65, y + padY); g.lineTo(x + padX, y + padY + wh * 0.55); g.closePath(); g.fill();
        g.fillStyle = "rgba(242,238,230,0.82)";
        g.fillRect(x + padX + ww * 0.5 - 1.5, y + padY, 3, wh);
        g.fillRect(x + padX, y + padY + wh * 0.56, ww, 2.5);
        if (style === "dorm") {
          g.fillStyle = "#f4f4f2"; g.fillRect(x + padX - 6, y + padY - 4, ww + 12, wh + 8);
          g.fillStyle = "#262d33"; g.fillRect(x + padX, y + padY, ww * 0.42, wh);
          g.fillStyle = "rgba(255,255,255,0.14)";
          for (let ly = y + padY + 4; ly < y + padY + wh; ly += 6) g.fillRect(x + padX, ly, ww * 0.42, 1.5);
          g.fillStyle = "#334452"; g.fillRect(x + padX + ww * 0.46, y + padY + wh * 0.50, ww * 0.54, wh * 0.50);
          g.fillStyle = "#d9d7d2"; g.fillRect(x + padX + ww * 0.46, y + padY + wh * 0.50, ww * 0.54, 4);
        }
        if (rand() < (style === "dorm" ? 0.55 : 0.46)) {
          gn.fillStyle = style === "dorm" ? "rgba(255, 204, 122, 0.96)" : "rgba(255, 234, 188, 0.94)";
          gn.fillRect(x + padX + 3, y + padY + 3, ww - 6, wh - 6);
        }
      }
    }
    const map = new THREE.CanvasTexture(cD); map.wrapS = map.wrapT = THREE.RepeatWrapping; map.encoding = THREE.sRGBEncoding; map.anisotropy = 8;
    const emissiveMap = new THREE.CanvasTexture(cN); emissiveMap.wrapS = emissiveMap.wrapT = THREE.RepeatWrapping; emissiveMap.encoding = THREE.sRGBEncoding; emissiveMap.anisotropy = 8;
    return { map, emissiveMap };
  }

  function makeRoofTileTex(baseHex, ridgeHex) {
    const c = document.createElement("canvas"); c.width = 256; c.height = 256;
    const g = c.getContext("2d");
    g.fillStyle = baseHex; g.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 256; y += 16) {
      g.fillStyle = ridgeHex; g.fillRect(0, y, 256, 4);
      g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(0, y + 4, 256, 2);
    }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.encoding = THREE.sRGBEncoding;
    return t;
  }

  function makeLibraryFrontTex() {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 512;
    const g = c.getContext("2d");
    g.fillStyle = "#a69c93"; g.fillRect(0, 0, 1024, 512);
    for (let y = 0; y < 512; y += 12) {
      g.fillStyle = "rgba(0,0,0,0.08)"; g.fillRect(0, y, 1024, 1.5);
      for (let x = (y % 24 === 0 ? 0 : 18); x < 1024; x += 36) {
        g.fillStyle = ((x + y) % 72 === 0) ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.05)";
        g.fillRect(x + 1, y + 1.5, 34, 10);
      }
    }
    // Crisp white architectural recessed frame around the title (bing_library_1.jpg)
    g.strokeStyle = "#f2efe9"; g.lineWidth = 6;
    g.strokeRect(72, 68, 880, 210);
    // Golden Calligraphy "圖 書 館"
    g.font = 'bold 92px "STKaiti", "KaiTi", "Songti SC", "SimSun", serif';
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillStyle = "rgba(50,35,15,0.45)"; g.fillText("圖   書   館", 516, 174);
    g.fillStyle = "#e5be67"; g.fillText("圖   書   館", 512, 170);
    // Signature row of 12 small square windows above the entrance canopy (bing_library_1.jpg!)
    for (let i = 0; i < 12; i++) {
      const wx = 104 + i * 71;
      g.fillStyle = "#e8e3da"; g.fillRect(wx - 3, 332, 34, 34);
      g.fillStyle = "#2b4252"; g.fillRect(wx, 335, 28, 28);
    }
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }

  function makeRainbowCourtsTex() {
    // 5 side-by-side east-west basketball courts stacked north-to-south (verified from z18 tile_18_213369_113742.jpg!)
    const w = 512, h = 2048;
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const g = c.getContext("2d");
    // Base coral-peach & soft sky-blue art canvas matching satellite
    g.fillStyle = "#e89872"; g.fillRect(0, 0, w, h);
    // Sweeping rainbow geometric arcs matching tile_18_213369_113742.jpg
    const arcs = [
      { x: 110, y: 180, r: 260, col: "#4c94c8" },
      { x: 460, y: 520, r: 290, col: "#365c96" },
      { x: 420, y: 1050, r: 340, col: "#f2c64b" },
      { x: 100, y: 1080, r: 240, col: "#e98a6c" },
      { x: 240, y: 1620, r: 330, col: "#3c88b8" },
      { x: 260, y: 1960, r: 240, col: "#3fa08c" },
    ];
    arcs.forEach((a) => {
      g.fillStyle = a.col;
      g.beginPath(); g.arc(a.x, a.y, a.r, 0, Math.PI * 2); g.fill();
    });

    // Draw 5 crisp standard east-west basketball court markings!
    g.strokeStyle = "#ffffff";
    g.lineWidth = 5;
    const cellH = h / 5;
    for (let i = 0; i < 5; i++) {
      const y0 = i * cellH + 30;
      const ch = cellH - 60;
      const x0 = 36, cw = w - 72;
      const my = y0 + ch / 2, mx = x0 + cw / 2;
      // Outer boundary
      g.strokeRect(x0, y0, cw, ch);
      // Half-court vertical line & center circle
      g.beginPath(); g.moveTo(mx, y0); g.lineTo(mx, y0 + ch); g.stroke();
      g.beginPath(); g.arc(mx, my, 46, 0, Math.PI * 2); g.stroke();
      // Left (West) 3-point arc & key
      g.strokeRect(x0, my - 52, 108, 104);
      g.beginPath(); g.arc(x0 + 108, my, 40, -Math.PI / 2, Math.PI / 2); g.stroke();
      g.beginPath(); g.arc(x0 + 36, my, 128, -Math.PI * 0.44, Math.PI * 0.44); g.stroke();
      // Right (East) 3-point arc & key
      g.strokeRect(x0 + cw - 108, my - 52, 108, 104);
      g.beginPath(); g.arc(x0 + cw - 108, my, 40, Math.PI / 2, Math.PI * 1.5); g.stroke();
      g.beginPath(); g.arc(x0 + cw - 36, my, 128, Math.PI * 0.56, Math.PI * 1.44); g.stroke();
    }
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }

  function makeGateSignTex() {
    const c = document.createElement("canvas"); c.width = 1024; c.height = 256;
    const g = c.getContext("2d");
    g.fillStyle = "#3c4146"; g.fillRect(0, 0, 1024, 256);
    for (let y = 0; y < 256; y += 16) {
      g.fillStyle = "rgba(0,0,0,0.22)"; g.fillRect(0, y, 1024, 2);
      for (let x = (y % 32 === 0 ? 0 : 24); x < 1024; x += 48) {
        g.fillStyle = ((x + y) % 96 === 0) ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.08)";
        g.fillRect(x + 2, y + 2, 44, 12);
      }
    }
    g.font = 'bold 92px "STKaiti", "KaiTi", "FangSong", "Songti SC", serif';
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillStyle = "rgba(0,0,0,0.65)"; g.fillText("广  东  东  软  学  院", 516, 134);
    g.fillStyle = "#eef2f6"; g.fillText("广  东  东  软  学  院", 512, 130);
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
    return t;
  }

  // Satellite ground planes & ALL building/sign/court/pitch textures are baked directly inside Blender (.blend & .glb) for 100% parity!

  // Complete Greater GDNST Campus Directory with authentic stories & ground-level walk spawn points
  const LANDMARKS = [
    { id: "LM-GATE", name: "东南门校名墙 · D座钟楼", tag: "东南门", target: new THREE.Vector3(172, 10, 80), camPos: new THREE.Vector3(245, 34, 128), labelPos: new THREE.Vector3(175, 22, 80), walkPos: new THREE.Vector3(198, 1.68, 92), walkYaw: 0.92, baseCount: 128, desc: "新生报到第一眼见到的暖青灰文化石校名墙与三柱石砖岗亭，背后 D 座钟楼挂着标志性的「创新 融合 进取」竖幅。" },
    { id: "LM-CLOCK", name: "H座临湖钟楼 · J5座", tag: "校本部", target: new THREE.Vector3(45, 22, -215), camPos: new THREE.Vector3(-85, 62, -255), labelPos: new THREE.Vector3(52, 44, -228), walkPos: new THREE.Vector3(18, 1.68, -225), walkYaw: -1.35, baseCount: 76, desc: "H 座（HTML 楼）临湖塔楼与 11 层 J5 高层公寓相邻，J5 一楼即是人气极高的学四饭堂。" },
    { id: "LM-AB", name: "A座 / B座 · 5片彩虹篮球场", tag: "临湖区", target: new THREE.Vector3(-42, 4, -325), camPos: new THREE.Vector3(-125, 48, -325), labelPos: new THREE.Vector3(-42, 22, -325), walkPos: new THREE.Vector3(-68, 1.68, -312), walkYaw: -1.55, baseCount: 164, desc: "A/B 座临湖半岛西侧一字排开 5 片东西向全场彩虹篮球场，傍晚微风配湖景，是全校最有活力的球场。" },
    { id: "LM-LIB", name: "图书馆", tag: "校本部", target: new THREE.Vector3(-42.7, 11.5, 37.0), camPos: new THREE.Vector3(-106, 17, -14), labelPos: new THREE.Vector3(-42, 30, 37), walkPos: new THREE.Vector3(-76, 1.68, 10), walkYaw: -2.42, baseCount: 215, desc: "面向西北 400m 红跑道的主立面由实心暖石砖双翼合抱，金色繁体「圖 書 館」下排列 12 扇方窗，期末周一座难求。" },
    { id: "LM-C", name: "C座教学楼", tag: "教学区", target: new THREE.Vector3(41, 14, -57), camPos: new THREE.Vector3(175, 78, 55), labelPos: new THREE.Vector3(41, 32, -57), walkPos: new THREE.Vector3(62, 1.68, -14), walkYaw: 0.42, baseCount: 92, desc: "C++ 教学楼拥有极具辨识度的斜切顶暖石砖圆柱鼓楼与宽阔门前大台阶，是东软人课表上出现频率最高的教学楼之一。" },
    { id: "LM-STADIUM", name: "400m 田径场 · 三尖峰看台", tag: "运动区", target: new THREE.Vector3(-136.4, 9.0, -100.25), camPos: new THREE.Vector3(-64, 16, -54), labelPos: new THREE.Vector3(-136, 28, -100), walkPos: new THREE.Vector3(-84, 1.68, -68), walkYaw: 1.02, baseCount: 189, desc: "三座洁白张拉膜尖峰下是 8 级蓝色阶梯看台，深灰背墙镌刻校训「精勤博学 学以致用」，前方铺着深浅绿条纹草坪。" },
    { id: "LM-GYM", name: "体育馆", tag: "运动区", target: new THREE.Vector3(-33.5, 7.5, -149.9), camPos: new THREE.Vector3(-68, 12, -96), labelPos: new THREE.Vector3(-33, 22, -150), walkPos: new THREE.Vector3(-56, 1.68, -118), walkYaw: -0.58, baseCount: 84, desc: "紧邻足球场北端的石砖列柱厅，7 根浅色圆柱撑起通高蓝玻幕墙与银色「体育馆」上檐，室内球场与健身房俱全。" },
    { id: "LM-ADMIN", name: "行政楼 · 附楼", tag: "校务区", target: new THREE.Vector3(172, 7, -306), camPos: new THREE.Vector3(122, 18, -242), labelPos: new THREE.Vector3(176, 22, -306), walkPos: new THREE.Vector3(138, 1.68, -278), walkYaw: -0.82, baseCount: 53, desc: "二层半圆悬挑全景绿玻璃圆厅与底层车行柱廊相映，西侧四柱尖顶敞开楼梯角塔掩映在岭南绿荫之中。" },
    { id: "LM-DORMS", name: "E/F座 · J1–J4 / L / P座", tag: "南区", target: new THREE.Vector3(45, 16, 255), camPos: new THREE.Vector3(225, 105, 405), labelPos: new THREE.Vector3(45, 34, 255), walkPos: new THREE.Vector3(-42, 1.68, 222), walkYaw: 2.85, baseCount: 112, desc: "南区涵盖 ERLANG/FORTRAN 教学楼群与 J1–J4 学生公寓，暖石砖壁柱配纯白阳台与深炭灰百叶格栅。" },
    { id: "LM-TOWN", name: "东软小镇 1–26栋 · 学一食堂", tag: "东软小镇", target: new THREE.Vector3(730, 18, -610), camPos: new THREE.Vector3(490, 145, -370), labelPos: new THREE.Vector3(705, 44, -520), walkPos: new THREE.Vector3(648, 1.68, -518), walkYaw: -0.62, baseCount: 174, desc: "西片 1–10 栋为浅白墙深炭灰坡顶，东片 11–25 栋配标志性珊瑚橘红楼梯塔；旁有红陶砖东软学一食堂与 26 栋高层。" },
    { id: "LM-MALL", name: "创业 18MALL · IT创业园", tag: "商业区", target: new THREE.Vector3(765, 14, -810), camPos: new THREE.Vector3(960, 115, -620), labelPos: new THREE.Vector3(765, 32, -820), walkPos: new THREE.Vector3(810, 1.68, -760), walkYaw: 0.78, baseCount: 103, desc: "圆形全景玻璃圆馆顶着宽阔白色悬挑圆盘屋顶与蓝色「国家级众创空间 创业 18 MALL」招牌，咖啡餐饮一应俱全。" },
    { id: "LM-METRO", name: "南海大学城地铁站", tag: "交通", target: new THREE.Vector3(856, 8, -372), camPos: new THREE.Vector3(980, 72, -240), labelPos: new THREE.Vector3(856, 24, -372), walkPos: new THREE.Vector3(892, 1.68, -342), walkYaw: 0.85, baseCount: 141, desc: "佛山地铁 3 号线南海大学城站（F3 37），绯红金属门框与金黄三角 FMETRO 标志立柱紧邻校园东侧，出行极为便利。" },
  ];

  const WALK_SPAWNS = [
    { name: "东南门", pos: new THREE.Vector3(198, 0, 92), yaw: 0.92 },
    { name: "图书馆广场", pos: new THREE.Vector3(-76, 0, 10), yaw: -2.42 },
    { name: "400m 跑道", pos: new THREE.Vector3(-84, 0, -86), yaw: -0.58 },
    { name: "彩虹篮球场", pos: new THREE.Vector3(-54.5, 0, -313), yaw: -1.55 },
    { name: "东软小镇", pos: new THREE.Vector3(648, 0, -518), yaw: -0.62 },
  ];

  const nightLitMats = [], waterMats = [], clockMats = [], vehicleLightMats = [];
  const colliders = []; // 2D AABB building colliders for natural wall-sliding walk
  const walkableMeshes = []; // All walkable ground/court/pitch/plaza/sidewalk/step meshes for dynamic foot height
  const hoopRims = [];  // Exact 3D rim centers extracted directly from GLB!
  const footballGoals = []; // Exact 3D goal centers extracted directly from GLB!
  const groundRay = new THREE.Raycaster();
  const downDir = new THREE.Vector3(0, -1, 0);
  const rayOrig = new THREE.Vector3();
  function getGroundY(x, z, curY) {
    if (!walkableMeshes.length) return 0.02;
    const refY = (curY !== undefined ? curY : 0.5);
    rayOrig.set(x, refY + 1.45, z);
    groundRay.set(rayOrig, downDir);
    groundRay.far = 4.2;
    const hits = groundRay.intersectObjects(walkableMeshes, false);
    for (let i = 0; i < hits.length; i++) {
      if (hits[i].point.y <= refY + 1.05) return hits[i].point.y;
    }
    return 0.02;
  }
  let currentMode = "day", weatherMode = "clear", labelsVisible = true, dirVisible = (window.innerWidth > 768), focusedLmId = null, tourEnabled = false;
  let walkMode = false, droneMode = false, photoMode = false, activeGrade = "none";
  const isTouchDevice = window.matchMedia("(pointer: coarse)").matches || (window.innerWidth <= 900);
  if (isTouchDevice) document.body.classList.add("is-touch");
  if (!dirVisible) {
    document.getElementById("directory").classList.add("hidden");
    document.getElementById("btn-dir").classList.remove("active");
  }

  // Check-in persistence
  const CHECKIN_KEY = "nuit_3d_checkins_v1";
  let checkedMap = {};
  try { checkedMap = JSON.parse(localStorage.getItem(CHECKIN_KEY) || "{}"); } catch (e) {}
  const storyCard = document.getElementById("story-card");
  let activeLm = null;

  function showStoryCard(lm) {
    if (!lm || walkMode || photoMode) { storyCard.classList.add("hidden"); return; }
    activeLm = lm;
    document.getElementById("sc-tag").textContent = lm.tag;
    document.getElementById("sc-title").textContent = lm.name;
    document.getElementById("sc-desc").textContent = lm.desc;
    const isChecked = !!checkedMap[lm.id];
    const btn = document.getElementById("sc-checkin");
    btn.classList.toggle("checked", isChecked);
    btn.innerHTML = (isChecked ? "已打卡 · " : "到此一游 · ") + `<span id="sc-count">${lm.baseCount + (isChecked ? 1 : 0)}</span>`;
    storyCard.classList.remove("hidden");
  }

  document.getElementById("sc-close").addEventListener("click", () => storyCard.classList.add("hidden"));
  document.getElementById("sc-checkin").addEventListener("click", () => {
    if (!activeLm) return;
    checkedMap[activeLm.id] = !checkedMap[activeLm.id];
    try { localStorage.setItem(CHECKIN_KEY, JSON.stringify(checkedMap)); } catch (e) {}
    showStoryCard(activeLm);
  });
  document.getElementById("sc-walk-here").addEventListener("click", () => {
    if (!activeLm) return;
    enterWalkMode(activeLm.walkPos, activeLm.walkYaw);
  });

  const dirListEl = document.getElementById("dir-list");
  const labelsLayer = document.getElementById("labels-layer");
  const labelEls = [];

  LANDMARKS.forEach((lm, idx) => {
    const btn = document.createElement("button");
    btn.className = "dir-item";
    btn.dataset.id = lm.id;
    btn.innerHTML = `<span class="dir-num">${String(idx + 1).padStart(2, "0")}</span><span class="dir-name">${lm.name}</span><span class="dir-tag">${lm.tag}</span>`;
    btn.addEventListener("click", () => { if (walkMode) exitWalkMode(); flyTo(lm.camPos, lm.target, lm.id); showStoryCard(lm); });
    dirListEl.appendChild(btn);

    const lbl = document.createElement("div");
    lbl.className = "pin-label";
    lbl.textContent = lm.name;
    lbl.addEventListener("click", () => { if (walkMode) exitWalkMode(); flyTo(lm.camPos, lm.target, lm.id); showStoryCard(lm); });
    labelsLayer.appendChild(lbl);
    labelEls.push({ lm, el: lbl });
  });

  let flyState = null;
  function flyTo(destPos, destTarget, lmId) {
    focusedLmId = lmId || null;
    document.querySelectorAll(".dir-item").forEach((b) => b.classList.toggle("active", b.dataset.id === focusedLmId));
    labelEls.forEach(({ lm, el }) => el.classList.toggle("focused", lm.id === focusedLmId));
    flyState = { startPos: camera.position.clone(), startTarget: controls.target.clone(), endPos: destPos.clone(), endTarget: destTarget.clone(), t: 0, duration: 1.15 };
  }

  // --- LIVING CAMPUS ECOLOGY 1: 2 Electric Campus Shuttles on Real OSM Road Loop ---
  const roadLoopPts = [
    new THREE.Vector3(183.2, 0.28, 45.6),
    new THREE.Vector3(115.3, 0.28, -15.9),
    new THREE.Vector3(115.3, 0.28, -30.0),
    new THREE.Vector3(-17.2, 0.28, -4.8),
    new THREE.Vector3(-66.1, 0.28, 4.5),
    new THREE.Vector3(-128.4, 0.28, 21.1),
    new THREE.Vector3(-193.9, 0.28, 131.4),
    new THREE.Vector3(-170.5, 0.28, 320.7),
    new THREE.Vector3(-22.9, 0.28, 279.9),
    new THREE.Vector3(85.9, 0.28, 274.5),
    new THREE.Vector3(122.5, 0.28, 146.5),
    new THREE.Vector3(150.2, 0.28, 108.9),
  ];
  const shuttleCurve = new THREE.CatmullRomCurve3(roadLoopPts, true, "catmullrom", 0.35);
  const shuttles = [];
  function createShuttle(phase) {
    const g = new THREE.Group();
    const bodyMat = new THREE.MeshStandardMaterial({ color: 0xf4f1ea, roughness: 0.45, metalness: 0.1 });
    const stripeMat = new THREE.MeshStandardMaterial({ color: 0x2a6fb0, roughness: 0.4 });
    const glassMat = new THREE.MeshStandardMaterial({ color: 0x263848, roughness: 0.15, metalness: 0.5 });
    const tireMat = new THREE.MeshStandardMaterial({ color: 0x22262a, roughness: 0.85 });
    const headMat = new THREE.MeshStandardMaterial({ color: 0xfff8dc, emissive: 0xffe8a6, emissiveIntensity: 0.25 });
    const tailMat = new THREE.MeshStandardMaterial({ color: 0xcc2222, emissive: 0xff2222, emissiveIntensity: 0.3 });
    vehicleLightMats.push(headMat, tailMat);

    const chassis = new THREE.Mesh(new THREE.BoxGeometry(1.9, 1.35, 4.8), bodyMat); chassis.position.y = 1.05; chassis.castShadow = true; g.add(chassis);
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(1.94, 0.26, 4.82), stripeMat); stripe.position.y = 0.78; g.add(stripe);
    const win = new THREE.Mesh(new THREE.BoxGeometry(1.92, 0.62, 3.6), glassMat); win.position.set(0, 1.48, 0.1); g.add(win);
    const roof = new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.14, 4.4), bodyMat); roof.position.y = 1.88; g.add(roof);
    for (const [wx, wz] of [[-0.95, 1.4], [0.95, 1.4], [-0.95, -1.4], [0.95, -1.4]]) {
      const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.26, 12), tireMat);
      wh.rotation.z = Math.PI / 2; wh.position.set(wx, 0.36, wz); g.add(wh);
    }
    for (const lx of [-0.62, 0.62]) {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.18, 0.1), headMat); hl.position.set(lx, 0.72, 2.41); g.add(hl);
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.16, 0.1), tailMat); tl.position.set(lx, 0.74, -2.41); g.add(tl);
    }
    scene.add(g);
    // Natural station stops at u ≈ 0.0 (Southeast Gate) and u ≈ 0.30 (Library Plaza)
    return { group: g, u: phase, speed: 0.0052, stopTimer: 0, lastStopIdx: -1 };
  }
  shuttles.push(createShuttle(0.04), createShuttle(0.54));

  // --- LIVING CAMPUS ECOLOGY 2: 9 Organic Luhu Lake White Egrets (Flap-and-Glide) ---
  const birds = [];
  const birdMat = new THREE.MeshStandardMaterial({ color: 0xfbfaf6, roughness: 0.6, side: THREE.DoubleSide });
  for (let i = 0; i < 9; i++) {
    const bg = new THREE.Group();
    const body = new THREE.Mesh(new THREE.ConeGeometry(0.18, 1.05, 6), birdMat);
    body.rotation.x = Math.PI / 2; bg.add(body);
    const wGeo = new THREE.BufferGeometry();
    wGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array([0,0,0.22, 1.35,0,-0.08, 0,0,-0.25]), 3));
    wGeo.computeVertexNormals();
    const wL = new THREE.Mesh(wGeo, birdMat);
    const wR = new THREE.Mesh(wGeo, birdMat); wR.scale.x = -1;
    bg.add(wL, wR);
    scene.add(bg);
    birds.push({
      group: bg, wL, wR,
      cx: -145 + (i % 3) * 32, cz: -255 + Math.floor(i / 3) * 36,
      rx: 46 + (i * 7) % 34, rz: 36 + (i * 11) % 28,
      baseY: 20 + (i % 4) * 3.8,
      ang: (i / 9) * Math.PI * 2,
      spd: 0.13 + (i % 3) * 0.022,
      flapPhase: i * 1.4,
    });
  }

  // --- REALISTIC SKINNED HUMAN AVATAR WITH REAL MOCAP ANIMATIONS (Idle / Walk / Run) ---
  const avatar = {
    root: new THREE.Group(),
    model: null,
    shDisc: null,
    mixer: null,
    actions: { idle: null, walk: null, run: null },
  };
  avatar.shDisc = new THREE.Mesh(
    new THREE.CircleGeometry(0.46, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.30, depthWrite: false })
  );
  avatar.shDisc.rotation.x = -Math.PI / 2;
  avatar.shDisc.position.y = 0.04;
  avatar.root.add(avatar.shDisc);
  avatar.root.visible = false;
  scene.add(avatar.root);

  (function loadHumanAvatar() {
    const aStr = atob(AVATAR_GLB_B64);
    const aBytes = new Uint8Array(aStr.length);
    for (let i = 0; i < aStr.length; i++) aBytes[i] = aStr.charCodeAt(i);
    // Option C: Sleek Ice-Blue Glowing Optical Visor texture mapped flush onto vanguard_visor
    const vc = document.createElement("canvas"); vc.width = 512; vc.height = 512;
    const vg = vc.getContext("2d");
    vg.fillStyle = "#101620"; vg.fillRect(0, 0, 512, 512);
    vg.fillStyle = "#38bdf8"; vg.shadowColor = "#38bdf8"; vg.shadowBlur = 26;
    vg.fillRect(85, 225, 342, 42);
    vg.fillStyle = "#e0f2fe"; vg.fillRect(105, 236, 302, 18);
    const visorTex = new THREE.CanvasTexture(vc); visorTex.encoding = THREE.sRGBEncoding; visorTex.flipY = false;

    new THREE.GLTFLoader().parse(aBytes.buffer, "", (gltf) => {
      const m = gltf.scene;
      m.traverse((o) => {
        if (!o.isMesh || !o.material) return;
        o.castShadow = true; o.receiveShadow = true;
        const mn = o.material.name || "";
        if (mn.includes("Visor") || (o.name || "").includes("visor")) {
          const uv = o.geometry.attributes.uv;
          if (uv) {
            let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9;
            for (let i = 0; i < uv.count; i++) { u0 = Math.min(u0, uv.getX(i)); u1 = Math.max(u1, uv.getX(i)); v0 = Math.min(v0, uv.getY(i)); v1 = Math.max(v1, uv.getY(i)); }
            for (let i = 0; i < uv.count; i++) { uv.setXY(i, (uv.getX(i) - u0) / (u1 - u0 || 1), (uv.getY(i) - v0) / (v1 - v0 || 1)); }
            uv.needsUpdate = true;
          }
          o.material = new THREE.MeshStandardMaterial({
            map: visorTex, emissive: new THREE.Color(0xffffff), emissiveMap: visorTex,
            emissiveIntensity: 0.90, roughness: 0.12, metalness: 0.65,
          });
        } else {
          o.material.roughness = Math.max(0.55, o.material.roughness || 0.65);
          o.material.metalness = Math.min(0.18, o.material.metalness || 0.1);
        }
      });
      // Soldier.glb faces -Z locally; rotate Y by PI so +Z is forward matching walkState.charYaw!
      m.rotation.y = Math.PI;
      avatar.model = m;
      avatar.root.add(m);
      avatar.mixer = new THREE.AnimationMixer(m);
      gltf.animations.forEach((clip) => {
        const n = (clip.name || "").toLowerCase();
        if (n.includes("idle")) avatar.actions.idle = avatar.mixer.clipAction(clip);
        else if (n.includes("walk")) avatar.actions.walk = avatar.mixer.clipAction(clip);
        else if (n.includes("run")) avatar.actions.run = avatar.mixer.clipAction(clip);
      });
      // Start all 3 locomotion tracks simultaneously for silky GTA-style weight blending (zero pops!)
      ["idle", "walk", "run"].forEach((k) => {
        const act = avatar.actions[k];
        if (act) { act.enabled = true; act.setEffectiveWeight(k === "idle" ? 1 : 0); act.play(); }
      });
    });
  })();

  // --- GTA-STYLE THIRD-PERSON & FIRST-PERSON LOCOMOTION ENGINE ---
  const walkState = {
    pos: new THREE.Vector3(198, 0, 92),
    vel: new THREE.Vector3(),
    vy: 0, grounded: true, landSquash: 0,
    crouchT: 0, // 0 = standing, 1 = crouched
    thirdPerson: true,
    camYaw: 0.92, targetCamYaw: 0.92,
    camPitch: 0.24, targetCamPitch: 0.24,
    camDist: 5.2, targetCamDist: 5.2,
    camCurrentPos: new THREE.Vector3(),
    charYaw: 0.92 + Math.PI,
    stepPhase: 0, moveBlend: 0, runBlend: 0,
    keys: {}, dragging: false, lastX: 0, lastY: 0,
    savedPos: new THREE.Vector3(), savedTarget: new THREE.Vector3(),
  };

  function updateWalkCamLabel() {
    const b = document.getElementById("walk-cam-toggle");
    b.textContent = walkState.thirdPerson ? "第三人称 (V)" : "第一人称 (V)";
    avatar.root.visible = walkMode && walkState.thirdPerson;
  }

  function enterWalkMode(spawnPos, spawnYaw) {
    if (photoMode) exitPhotoMode();
    if (droneMode) exitDroneMode();
    if (!walkMode) {
      walkState.savedPos.copy(camera.position);
      walkState.savedTarget.copy(controls.target);
    }
    walkMode = true; flyState = null; tourEnabled = false; controls.autoRotate = false; controls.enabled = false;
    const sp = spawnPos || WALK_SPAWNS[0].pos;
    const sy = (spawnYaw !== undefined ? spawnYaw : WALK_SPAWNS[0].yaw);
    const startY = getGroundY(sp.x, sp.z, 0.5);
    walkState.pos.set(sp.x, startY, sp.z);
    walkState.vel.set(0, 0, 0); walkState.vy = 0; walkState.grounded = true; walkState.crouchT = 0; walkState.landSquash = 0;
    walkState.camYaw = walkState.targetCamYaw = sy;
    walkState.camPitch = walkState.targetCamPitch = walkState.thirdPerson ? 0.22 : -0.01;
    walkState.charYaw = sy + Math.PI;
    // Place camera immediately behind character so there's no first-frame jump
    walkState.camCurrentPos.set(
      walkState.pos.x + Math.sin(sy) * walkState.camDist,
      startY + 2.6,
      walkState.pos.z + Math.cos(sy) * walkState.camDist
    );
    avatar.root.position.copy(walkState.pos);
    avatar.root.rotation.y = walkState.charYaw;
    updateWalkCamLabel();
    document.body.classList.add("walk-mode");
    document.getElementById("walk-hud").classList.remove("hidden");
    document.getElementById("walk-hint").classList.remove("hidden");
    document.getElementById("minimap-wrap").classList.remove("hidden");
    document.getElementById("btn-walk").classList.add("active");
    document.getElementById("btn-tour").classList.remove("active");
    storyCard.classList.add("hidden");
    syncTouchPadLabels();
  }

  function exitWalkMode() {
    if (!walkMode) return;
    walkMode = false;
    avatar.root.visible = false;
    controls.enabled = true;
    camera.fov = 40; camera.updateProjectionMatrix();
    camera.rotation.z = 0;
    camera.position.copy(walkState.savedPos);
    controls.target.copy(walkState.savedTarget);
    controls.update();
    document.body.classList.remove("walk-mode");
    document.getElementById("walk-hud").classList.add("hidden");
    document.getElementById("walk-hint").classList.add("hidden");
    if (!droneMode) document.getElementById("minimap-wrap").classList.add("hidden");
    document.getElementById("btn-walk").classList.remove("active");
  }

  document.getElementById("btn-walk").addEventListener("click", () => walkMode ? exitWalkMode() : enterWalkMode(WALK_SPAWNS[1].pos, WALK_SPAWNS[1].yaw));
  document.getElementById("walk-exit").addEventListener("click", exitWalkMode);
  document.getElementById("walk-cam-toggle").addEventListener("click", () => {
    if (!walkMode) return;
    walkState.thirdPerson = !walkState.thirdPerson;
    walkState.targetCamPitch = walkState.thirdPerson ? 0.22 : -0.01;
    updateWalkCamLabel();
  });
  document.querySelectorAll("#walk-hud .walk-pill[data-spawn]").forEach((b) => {
    b.addEventListener("click", () => {
      document.querySelectorAll("#walk-hud .walk-pill[data-spawn]").forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      const sp = WALK_SPAWNS[Number(b.dataset.spawn)];
      enterWalkMode(sp.pos, sp.yaw);
    });
  });

  window.addEventListener("keydown", (e) => {
    if (document.activeElement && document.activeElement.tagName === "INPUT") {
      if (e.code === "Escape") document.getElementById("lantern-modal").classList.add("hidden");
      return;
    }
    walkState.keys[e.code] = true;
    if (walkMode && e.code === "Space") {
      e.preventDefault();
      if (walkState.grounded) { walkState.vy = 7.6; walkState.grounded = false; }
    }
    if (walkMode && e.code === "KeyV") {
      walkState.thirdPerson = !walkState.thirdPerson;
      walkState.targetCamPitch = walkState.thirdPerson ? 0.22 : -0.01;
      updateWalkCamLabel();
    }
    if (droneMode && e.code === "KeyV") {
      droneState.fpv = !droneState.fpv;
      document.getElementById("drone-cam-toggle").textContent = droneState.fpv ? "FPV 机头 (V)" : "追踪视角 (V)";
      droneGroup.visible = !droneState.fpv;
    }
    if (walkMode && e.code === "KeyF" && sportState.mode && !sportState.charging && sportState.holding) {
      sportState.charging = true; sportState.power = 0; sportState.powerDir = 1;
    }
    if (walkMode && e.code === "KeyR" && sportState.mode) { recallActiveBall(); }
    if (walkMode && e.code === "KeyE" && sportState.mode) { dropActiveBall(); }
    if (e.code === "Escape") {
      document.getElementById("lantern-modal").classList.add("hidden");
      if (tourEnabled) stopCinemaTour();
      if (walkMode) exitWalkMode(); if (droneMode) exitDroneMode(); if (photoMode) exitPhotoMode();
    }
  });
  window.addEventListener("keyup", (e) => {
    walkState.keys[e.code] = false;
    if (e.code === "KeyF" && sportState.charging) { releaseSportShot(); }
  });

  // Multi-touch virtual joystick & ergonomic action pad state
  const touchInput = { joyX: 0, joyY: 0, joyPid: null, camPid: null, sprint: false, crouch: false, ascend: false, descend: false };
  const joyZone = document.getElementById("joy-zone"), joyKnob = document.getElementById("joy-knob");
  function updateJoyFromPoint(cx, cy) {
    const rect = joyZone.getBoundingClientRect();
    const ox = rect.left + rect.width / 2, oy = rect.top + rect.height / 2;
    const maxR = rect.width * 0.38;
    let dx = cx - ox, dy = cy - oy;
    const d = Math.hypot(dx, dy);
    if (d > maxR) { dx = (dx / d) * maxR; dy = (dy / d) * maxR; }
    joyKnob.style.transform = `translate(${dx}px, ${dy}px)`;
    touchInput.joyX = dx / maxR;
    touchInput.joyY = -dy / maxR; // +1 forward, -1 backward
  }
  joyZone.addEventListener("pointerdown", (e) => {
    e.stopPropagation(); e.preventDefault();
    touchInput.joyPid = e.pointerId;
    joyZone.setPointerCapture(e.pointerId);
    updateJoyFromPoint(e.clientX, e.clientY);
  });
  joyZone.addEventListener("pointermove", (e) => {
    if (e.pointerId !== touchInput.joyPid) return;
    e.stopPropagation(); updateJoyFromPoint(e.clientX, e.clientY);
  });
  function resetJoy(e) {
    if (e.pointerId !== touchInput.joyPid) return;
    touchInput.joyPid = null; touchInput.joyX = 0; touchInput.joyY = 0;
    joyKnob.style.transform = "translate(0px, 0px)";
  }
  joyZone.addEventListener("pointerup", resetJoy);
  joyZone.addEventListener("pointercancel", resetJoy);

  function syncTouchPadLabels() {
    const bSp = document.getElementById("ta-sprint");
    const bCr = document.getElementById("ta-crouch");
    const bJp = document.getElementById("ta-jump");
    if (droneMode) {
      bSp.textContent = "涡轮"; bSp.classList.toggle("active", touchInput.sprint);
      bCr.textContent = "下降"; bCr.classList.toggle("active", touchInput.descend);
      bJp.textContent = "上升";
    } else {
      bSp.textContent = "冲刺"; bSp.classList.toggle("active", touchInput.sprint);
      bCr.textContent = "蹲下"; bCr.classList.toggle("active", touchInput.crouch);
      bJp.textContent = (sportState.mode && sportState.holding) ? (sportState.mode === "bball" ? "投篮" : "射门") : "跳跃";
    }
  }
  document.getElementById("ta-sprint").addEventListener("pointerdown", (e) => {
    e.stopPropagation(); e.preventDefault();
    touchInput.sprint = !touchInput.sprint; syncTouchPadLabels();
  });
  document.getElementById("ta-cam").addEventListener("pointerdown", (e) => {
    e.stopPropagation(); e.preventDefault();
    if (walkMode) {
      walkState.thirdPerson = !walkState.thirdPerson;
      walkState.targetCamPitch = walkState.thirdPerson ? 0.22 : -0.01;
      updateWalkCamLabel();
    } else if (droneMode) {
      droneState.fpv = !droneState.fpv;
      document.getElementById("drone-cam-toggle").textContent = droneState.fpv ? "FPV 机头 (V)" : "追踪视角 (V)";
      droneGroup.visible = !droneState.fpv;
    }
  });
  document.getElementById("ta-crouch").addEventListener("pointerdown", (e) => {
    e.stopPropagation(); e.preventDefault();
    if (droneMode) { touchInput.descend = true; }
    else { touchInput.crouch = !touchInput.crouch; }
    syncTouchPadLabels();
  });
  document.getElementById("ta-crouch").addEventListener("pointerup", () => { touchInput.descend = false; syncTouchPadLabels(); });
  document.getElementById("ta-crouch").addEventListener("pointercancel", () => { touchInput.descend = false; syncTouchPadLabels(); });
  document.getElementById("ta-jump").addEventListener("pointerdown", (e) => {
    e.stopPropagation(); e.preventDefault();
    if (droneMode) { touchInput.ascend = true; }
    else if (walkMode && sportState.mode && sportState.holding) {
      sportState.charging = true; sportState.power = 0; sportState.powerDir = 1;
    } else if (walkMode && walkState.grounded) {
      walkState.vy = 7.6; walkState.grounded = false;
    }
  });
  document.getElementById("ta-jump").addEventListener("pointerup", () => {
    touchInput.ascend = false;
    if (sportState.charging) releaseSportShot();
  });
  document.getElementById("ta-jump").addEventListener("pointercancel", () => {
    touchInput.ascend = false;
    if (sportState.charging) releaseSportShot();
  });

  renderer.domElement.addEventListener("pointerdown", (e) => {
    if (!walkMode && !droneMode) return;
    if (e.pointerId === touchInput.joyPid) return;
    walkState.dragging = true; touchInput.camPid = e.pointerId; walkState.lastX = e.clientX; walkState.lastY = e.clientY;
  });
  window.addEventListener("pointermove", (e) => {
    if ((!walkMode && !droneMode) || !walkState.dragging) return;
    if (touchInput.camPid !== null && e.pointerId !== touchInput.camPid) return;
    const dx = e.clientX - walkState.lastX, dy = e.clientY - walkState.lastY;
    walkState.lastX = e.clientX; walkState.lastY = e.clientY;
    if (droneMode) {
      droneState.targetYaw -= dx * 0.0052;
      droneState.targetPitch = Math.max(-0.85, Math.min(0.65, droneState.targetPitch - dy * 0.0040));
      return;
    }
    walkState.targetCamYaw -= dx * 0.0052;
    const minP = walkState.thirdPerson ? -0.18 : -0.55;
    const maxP = walkState.thirdPerson ? 0.95 : 0.65;
    walkState.targetCamPitch = Math.max(minP, Math.min(maxP, walkState.targetCamPitch + (walkState.thirdPerson ? dy * 0.0040 : -dy * 0.0036)));
  });
  window.addEventListener("pointerup", (e) => {
    if (touchInput.camPid === null || e.pointerId === touchInput.camPid) { walkState.dragging = false; touchInput.camPid = null; }
  });
  renderer.domElement.addEventListener("wheel", (e) => {
    if (!walkMode || !walkState.thirdPerson) return;
    walkState.targetCamDist = Math.max(2.8, Math.min(9.5, walkState.targetCamDist + e.deltaY * 0.0035));
  }, { passive: true });

  function hitsBuilding(nx, nz) {
    const r = 1.4;
    for (let i = 0; i < colliders.length; i++) {
      const c = colliders[i];
      if (nx + r > c.minX && nx - r < c.maxX && nz + r > c.minZ && nz - r < c.maxZ) return true;
    }
    return false;
  }

  // --- CINEMA POSTCARD PHOTO STUDIO ---
  const GRADE_FILTERS = {
    none: "none",
    sky: "contrast(1.06) saturate(1.18) brightness(1.03)",
    film: "contrast(1.05) sepia(0.18) saturate(1.08) brightness(1.02)",
    blue: "contrast(1.08) saturate(0.92) hue-rotate(-8deg) brightness(0.98)",
  };
  function enterPhotoMode() {
    if (walkMode) exitWalkMode();
    if (droneMode) exitDroneMode();
    photoMode = true;
    document.body.classList.add("photo-mode");
    document.getElementById("photo-grid").classList.remove("hidden");
    document.getElementById("photo-bar").classList.remove("hidden");
    document.getElementById("btn-photo").classList.add("active");
  }
  function exitPhotoMode() {
    if (!photoMode) return;
    photoMode = false;
    camera.fov = 40; camera.updateProjectionMatrix();
    renderer.domElement.style.filter = "none";
    document.body.classList.remove("photo-mode");
    document.getElementById("photo-grid").classList.add("hidden");
    document.getElementById("photo-bar").classList.add("hidden");
    document.getElementById("btn-photo").classList.remove("active");
  }
  document.getElementById("btn-photo").addEventListener("click", () => photoMode ? exitPhotoMode() : enterPhotoMode());
  document.getElementById("photo-exit").addEventListener("click", exitPhotoMode);
  document.getElementById("fov-slider").addEventListener("input", (e) => {
    const fov = Number(e.target.value);
    camera.fov = fov; camera.updateProjectionMatrix();
    const mm = Math.round(35 * (40 / fov));
    document.getElementById("fov-mm").textContent = mm + "mm";
  });
  document.querySelectorAll("#photo-bar .walk-pill[data-grade]").forEach((b) => {
    b.addEventListener("click", () => {
      document.querySelectorAll("#photo-bar .walk-pill[data-grade]").forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      activeGrade = b.dataset.grade;
      renderer.domElement.style.filter = GRADE_FILTERS[activeGrade] || "none";
    });
  });
  document.getElementById("photo-snap").addEventListener("click", () => {
    // --- UPDATE #14 RAIN AMBIENCE GAIN ---
    if (campusAudio.enabled && campusAudio.rainGain && campusAudio.ctx) {
      campusAudio.rainGain.gain.setTargetAtTime(weatherMode === "rain" ? 0.16 : 0.0, campusAudio.ctx.currentTime, 0.25);
    }

    // --- UPDATE #16 FLOATING 3D WISH LANTERNS & LABELS ---
    const vw = window.innerWidth, vh = window.innerHeight;
    wishLanterns.forEach((l) => {
      l.group.position.set(
        l.baseX + Math.sin(elapsed * 0.45 + l.ph) * 1.4,
        l.baseY + Math.sin(elapsed * 0.85 + l.ph) * 1.1,
        l.baseZ + Math.cos(elapsed * 0.38 + l.ph) * 1.4
      );
      l.group.rotation.y = elapsed * 0.4 + l.ph;
      projVec.copy(l.group.position).add(new THREE.Vector3(0, 0.9, 0)).project(camera);
      const dist = camera.position.distanceTo(l.group.position);
      if (projVec.z > 1.0 || dist > 260) {
        l.el.style.opacity = "0";
      } else {
        l.el.style.left = ((projVec.x * 0.5 + 0.5) * vw) + "px";
        l.el.style.top = ((-projVec.y * 0.5 + 0.5) * vh) + "px";
        l.el.style.opacity = dist < 130 ? "0.95" : "0.62";
      }
    });

    renderer.render(scene, camera);
    const src = renderer.domElement;
    const pad = 28, foot = 74;
    const out = document.createElement("canvas");
    out.width = src.width + pad * 2; out.height = src.height + pad + foot;
    const g = out.getContext("2d");
    g.fillStyle = "#f7f5f0"; g.fillRect(0, 0, out.width, out.height);
    g.filter = GRADE_FILTERS[activeGrade] || "none";
    g.drawImage(src, pad, pad);
    g.filter = "none";
    g.fillStyle = "#1a232e"; g.font = 'bold 24px "Songti SC","SimSun",serif';
    g.fillText("广东东软学院", pad, src.height + pad + 44);
    g.fillStyle = "#646e7a"; g.font = '12px "Microsoft YaHei",sans-serif';
    g.fillText("NEUSOFT INSTITUTE GUANGDONG · 3D CAMPUS", pad + 162, src.height + pad + 43);
    const dStr = new Date().toISOString().slice(0, 10);
    const locStr = activeLm ? activeLm.name : "全校区实景";
    g.textAlign = "right";
    g.fillText(`${locStr}  ·  ${dStr}`, out.width - pad, src.height + pad + 43);
    const a = document.createElement("a");
    a.download = `广东东软学院_3D明信片_${dStr}.png`;
    a.href = out.toDataURL("image/png");
    a.click();
  });

  // Decode & Load Blender 5.0 GLB
  const binStr = atob(GLB_BASE64);
  const bytes = new Uint8Array(binStr.length);
  for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);

  new THREE.GLTFLoader().parse(bytes.buffer, "", (gltf) => {
    const root = gltf.scene;
    root.traverse((obj) => {
      if (!obj.isMesh) return;
      if ((obj.name && obj.name.includes("Canteen4")) || (obj.material && (obj.material.name || "").includes("Canteen4"))) {
        obj.visible = false;
        return;
      }
      obj.castShadow = true; obj.receiveShadow = true;
      const mat = obj.material; if (!mat) return;
      const mn = mat.name || "";
      if (mat.map) { mat.map.anisotropy = 8; }

      const objBox = new THREE.Box3().setFromObject(obj);
      const onL = (obj.name || "").toLowerCase();
      const mnL = mn.toLowerCase();
      const isNonWalk = /water|lake|tree|foliage|bush|hedge|fence|pole|post|lamp|hoop|rim|backboard|goal|net|sign|car|bench|facade_/.test(onL + " " + mnL);
      if (!isNonWalk && objBox.max.y <= 2.2 && objBox.max.y >= -0.5 && (objBox.max.x - objBox.min.x) > 1.5 && (objBox.max.z - objBox.min.z) > 1.5) {
        walkableMeshes.push(obj);
      }

      // Keep 100% of Blender's packed textures verbatim; only tune shadow/water/night-glow properties!
      if (mn.includes("Facade_")) {
        mat.emissive = new THREE.Color(0xffd89c); mat.emissiveIntensity = 0.0; nightLitMats.push({ mat, maxE: 0.35 });
        // Register solid building footprint for natural wall-sliding collision in Walk Mode
        if (objBox.max.y > 3.0 && (objBox.max.x - objBox.min.x) < 180) {
          colliders.push({ minX: objBox.min.x, maxX: objBox.max.x, minZ: objBox.min.z, maxZ: objBox.max.z });
        }
      } else if (obj.name && obj.name.includes("Rim_")) {
        const c = objBox.getCenter(new THREE.Vector3());
        hoopRims.push(c);
      } else if (obj.name && obj.name.includes("Crossbar")) {
        const c = objBox.getCenter(new THREE.Vector3());
        footballGoals.push({ pos: new THREE.Vector3(c.x, 1.25, c.z), isNorth: c.z < -72 });
      } else if (mn.includes("Sat_") || mn.includes("Rainbow_CourtDeck") || mn.includes("Football_PitchTurf") || mn.includes("Sidewalk_RedBrick") || mn.includes("Lawn") || mn.includes("Forest")) {
        obj.castShadow = false;
      } else if (mn.includes("Lake_Luhu_Water")) {
        mat.color.setHex(0x2d6870); mat.transparent = true; mat.opacity = 0.42; mat.roughness = 0.08; mat.metalness = 0.55; obj.castShadow = false; waterMats.push(mat);
      } else if (mn.includes("Floodlight_Glow") || mn.includes("Clock_Face")) {
        mat.emissive = new THREE.Color(0xfff3d1); mat.emissiveIntensity = 0.22; clockMats.push(mat);
      }
      mat.needsUpdate = true;
    });
    scene.add(root);
    // Snap sport balls, pickup rings, hidden badges & active avatar cleanly onto exact court/pitch deck surfaces!
    const bbGy = getGroundY(bballHome.x, bballHome.z, 1.0);
    bballHome.y = bbGy + 0.18; bballMesh.position.y = bballHome.y; bballRing.position.y = bbGy + 0.03;
    const fbGy = getGroundY(fballHome.x, fballHome.z, 1.0);
    fballHome.y = fbGy + 0.17; fballMesh.position.y = fballHome.y; fballRing.position.y = fbGy + 0.03;
    campusBadges.forEach((b) => {
      b.baseY = getGroundY(b.x, b.z, 1.0) + 1.35;
      b.group.position.set(b.x, b.baseY, b.z);
    });
    if (walkMode) walkState.pos.y = getGroundY(walkState.pos.x, walkState.pos.z, 0.5);
    document.getElementById("loading").classList.add("hidden");
  });

  function setMode(mode) {
    currentMode = mode;
    document.body.classList.toggle("night-ui", mode === "night");
    document.getElementById("mode-day").classList.toggle("active", mode === "day");
    document.getElementById("mode-dusk").classList.toggle("active", mode === "dusk");
    document.getElementById("mode-night").classList.toggle("active", mode === "night");
    if (mode === "day") {
      skyMat.uniforms.topColor.value.setHex(0x2a76bd); skyMat.uniforms.bottomColor.value.setHex(0xd2e6f5);
      skyMat.uniforms.cloudColor.value.setHex(0xffffff); skyMat.uniforms.cloudAlpha.value = 0.30;
      scene.fog.color.setHex(0xc4dced); scene.fog.density = 0.00024;
      sunLight.color.setHex(0xfff3dd); sunLight.intensity = 1.72; sunLight.position.set(460, 620, 340);
      hemiLight.color.setHex(0xc8e4fa); hemiLight.groundColor.setHex(0x5d7254); hemiLight.intensity = 0.90;
      renderer.toneMappingExposure = 1.12;
      nightLitMats.forEach((x) => { x.mat.emissiveIntensity = 0.0; });
      clockMats.forEach((m) => { m.emissiveIntensity = 0.22; });
      vehicleLightMats.forEach((m) => { m.emissiveIntensity = 0.25; });
    } else if (mode === "dusk") {
      skyMat.uniforms.topColor.value.setHex(0x2d3f6e); skyMat.uniforms.bottomColor.value.setHex(0xe89970);
      skyMat.uniforms.cloudColor.value.setHex(0xffd2b3); skyMat.uniforms.cloudAlpha.value = 0.34;
      scene.fog.color.setHex(0xc28e7c); scene.fog.density = 0.00032;
      sunLight.color.setHex(0xff9d5c); sunLight.intensity = 1.45; sunLight.position.set(-560, 190, 260);
      hemiLight.color.setHex(0xffcca8); hemiLight.groundColor.setHex(0x3a483a); hemiLight.intensity = 0.68;
      renderer.toneMappingExposure = 1.06;
      nightLitMats.forEach((x) => { x.mat.emissiveIntensity = x.maxE * 0.45; });
      clockMats.forEach((m) => { m.emissiveIntensity = 1.3; });
      vehicleLightMats.forEach((m) => { m.emissiveIntensity = 1.4; });
    } else {
      skyMat.uniforms.topColor.value.setHex(0x080f20); skyMat.uniforms.bottomColor.value.setHex(0x182b4a);
      skyMat.uniforms.cloudColor.value.setHex(0x2d4368); skyMat.uniforms.cloudAlpha.value = 0.22;
      scene.fog.color.setHex(0x111f38); scene.fog.density = 0.00034;
      sunLight.color.setHex(0x8bb4f0); sunLight.intensity = 0.42; sunLight.position.set(-300, 480, -280);
      hemiLight.color.setHex(0x3b5d99); hemiLight.groundColor.setHex(0x0e1824); hemiLight.intensity = 0.48;
      renderer.toneMappingExposure = 1.15;
      nightLitMats.forEach((x) => { x.mat.emissiveIntensity = x.maxE; });
      clockMats.forEach((m) => { m.emissiveIntensity = 2.6; });
      vehicleLightMats.forEach((m) => { m.emissiveIntensity = 2.4; });
    }
    applyWeatherMood();
  }

  document.getElementById("mode-day").addEventListener("click", () => setMode("day"));
  document.getElementById("mode-dusk").addEventListener("click", () => setMode("dusk"));
  document.getElementById("mode-night").addEventListener("click", () => setMode("night"));
  document.getElementById("btn-overview").addEventListener("click", () => flyTo(DEFAULT_CAM.pos, DEFAULT_CAM.target, null));
  // --- #5 CINEMATIC PROMO-FILM AUTOPILOT TOUR (6 Curated Shots) ---
  const CINEMA_SHOTS = [
    { title: "鹭湖全景 · 临湖校园", sub: "NEUSOFT INSTITUTE GUANGDONG · LUHU LAKE", dur: 7.5, p0: new THREE.Vector3(-280, 125, -240), p1: new THREE.Vector3(-140, 68, -280), t0: new THREE.Vector3(30, 14, -130), t1: new THREE.Vector3(40, 18, -210) },
    { title: "图书馆 · 黄金书韵", sub: "UNIVERSITY LIBRARY · CLASSIC STONE FACADE", dur: 7.5, p0: new THREE.Vector3(-126, 16, -24), p1: new THREE.Vector3(-82, 26, 26), t0: new THREE.Vector3(-42, 11, 37), t1: new THREE.Vector3(-42, 14, 37) },
    { title: "五片彩虹篮球场", sub: "LAKESIDE RAINBOW BASKETBALL COURTS", dur: 7.5, p0: new THREE.Vector3(-102, 42, -262), p1: new THREE.Vector3(-104, 30, -372), t0: new THREE.Vector3(-44, 4, -318), t1: new THREE.Vector3(-44, 6, -330) },
    { title: "400m 田径场 · 三尖峰看台", sub: "ATHLETICS STADIUM · 精勤博学 学以致用", dur: 7.5, p0: new THREE.Vector3(-46, 22, -48), p1: new THREE.Vector3(-86, 32, -148), t0: new THREE.Vector3(-136, 9, -100), t1: new THREE.Vector3(-118, 10, -82) },
    { title: "东软小镇 · 创业 18MALL", sub: "NEUSOFT TOWN & INNOVATION 18MALL", dur: 7.5, p0: new THREE.Vector3(520, 118, -395), p1: new THREE.Vector3(840, 88, -680), t0: new THREE.Vector3(720, 18, -595), t1: new THREE.Vector3(765, 16, -800) },
    { title: "东南门 · D座钟楼", sub: "MAIN GATE · 创新 融合 进取", dur: 7.5, p0: new THREE.Vector3(256, 36, 132), p1: new THREE.Vector3(198, 22, 92), t0: new THREE.Vector3(168, 12, 72), t1: new THREE.Vector3(154, 16, 56) },
  ];
  let cinemaIdx = 0, cinemaT = 0;
  function startCinemaTour() {
    if (walkMode) exitWalkMode();
    if (droneMode) exitDroneMode();
    if (photoMode) exitPhotoMode();
    tourEnabled = true; flyState = null; cinemaIdx = 0; cinemaT = 0;
    document.body.classList.add("cinema-mode");
    document.getElementById("btn-tour").classList.add("active");
    syncCinemaCaption();
  }
  function stopCinemaTour() {
    tourEnabled = false;
    document.body.classList.remove("cinema-mode");
    document.getElementById("btn-tour").classList.remove("active");
  }
  function syncCinemaCaption() {
    const s = CINEMA_SHOTS[cinemaIdx % CINEMA_SHOTS.length];
    document.getElementById("cc-num").textContent = `SCENE 0${(cinemaIdx % CINEMA_SHOTS.length) + 1} / 0${CINEMA_SHOTS.length}`;
    document.getElementById("cc-title").textContent = s.title;
    document.getElementById("cc-sub").textContent = s.sub;
  }
  document.getElementById("btn-tour").addEventListener("click", () => { tourEnabled ? stopCinemaTour() : startCinemaTour(); });
  renderer.domElement.addEventListener("pointerdown", () => { if (tourEnabled) stopCinemaTour(); });
  document.getElementById("btn-labels").addEventListener("click", (e) => {
    labelsVisible = !labelsVisible; e.currentTarget.classList.toggle("active", labelsVisible);
    labelsLayer.style.display = labelsVisible ? "block" : "none";
  });
  document.getElementById("btn-dir").addEventListener("click", (e) => {
    dirVisible = !dirVisible; e.currentTarget.classList.toggle("active", dirVisible);
    document.getElementById("directory").classList.toggle("hidden", !dirVisible);
  });

  // --- NBA 2K BASKETBALL & FIFA FOOTBALL INTERACTIVE MINI-GAMES ---
  function makeSportBallTex(kind) {
    const c = document.createElement("canvas"); c.width = 256; c.height = 128;
    const g = c.getContext("2d");
    if (kind === "bball") {
      g.fillStyle = "#d95b1e"; g.fillRect(0, 0, 256, 128);
      g.strokeStyle = "#1f1c1a"; g.lineWidth = 5;
      g.beginPath(); g.moveTo(0, 64); g.lineTo(256, 64); g.moveTo(128, 0); g.lineTo(128, 128); g.stroke();
      g.beginPath(); g.arc(64, 64, 42, -1.2, 1.2); g.stroke();
      g.beginPath(); g.arc(192, 64, 42, Math.PI - 1.2, Math.PI + 1.2); g.stroke();
    } else {
      g.fillStyle = "#f4f6f8"; g.fillRect(0, 0, 256, 128);
      g.fillStyle = "#1e232a";
      for (let y = 16; y < 128; y += 36) {
        for (let x = ((y / 36) % 2) * 24; x < 256; x += 48) {
          g.beginPath(); g.arc(x + 12, y, 10, 0, Math.PI * 2); g.fill();
        }
      }
    }
    const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; return t;
  }

  const bballHome = new THREE.Vector3(-50.0, 0.36, -313.0);
  const fballHome = new THREE.Vector3(-78.5, 0.30, -94.0);
  const bballMesh = new THREE.Mesh(new THREE.SphereGeometry(0.18, 18, 14), new THREE.MeshStandardMaterial({ map: makeSportBallTex("bball"), roughness: 0.55 }));
  bballMesh.position.copy(bballHome); bballMesh.castShadow = true; scene.add(bballMesh);
  const fballMesh = new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 14), new THREE.MeshStandardMaterial({ map: makeSportBallTex("fball"), roughness: 0.45 }));
  fballMesh.position.copy(fballHome); fballMesh.castShadow = true; scene.add(fballMesh);

  function makeGlowRing(pos, colHex) {
    const r = new THREE.Mesh(new THREE.RingGeometry(0.55, 0.85, 28), new THREE.MeshBasicMaterial({ color: colHex, transparent: true, opacity: 0.72, side: THREE.DoubleSide }));
    r.rotation.x = -Math.PI / 2; r.position.set(pos.x, 0.27, pos.z); scene.add(r); return r;
  }
  const bballRing = makeGlowRing(bballHome, 0xf59e0b);
  const fballRing = makeGlowRing(fballHome, 0x22c55e);

  // Target hoop/goal glowing halo + 3D dotted parabolic aim trajectory assist!
  const targetHalo = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.62, 28), new THREE.MeshBasicMaterial({ color: 0xfacc15, transparent: true, opacity: 0.85, side: THREE.DoubleSide }));
  targetHalo.rotation.x = -Math.PI / 2; targetHalo.visible = false; scene.add(targetHalo);

  const arcDots = [];
  const arcDotMat = new THREE.MeshBasicMaterial({ color: 0xfef08a, transparent: true, opacity: 0.88 });
  for (let i = 0; i < 18; i++) {
    const d = new THREE.Mesh(new THREE.SphereGeometry(0.085, 8, 8), arcDotMat);
    d.visible = false; scene.add(d); arcDots.push(d);
  }

  const sportState = {
    mode: null, // 'bball' | 'fball' | null
    holding: false,
    charging: false, power: 0, powerDir: 1,
    flying: false, ballVel: new THREE.Vector3(), flightT: 0, scoredThisShot: false,
    targetPos: new THREE.Vector3(), shotPts: 2,
    stats: { bball: { score: 0, streak: 0, tries: 0 }, fball: { score: 0, streak: 0, tries: 0 } },
    toastTimer: 0,
  };

  function showSportToast(msg, isGold) {
    const el = document.getElementById("sport-toast");
    el.textContent = msg;
    el.className = "show" + (isGold ? " gold" : "");
    sportState.toastTimer = 2.4;
  }

  function syncSportHud() {
    const hud = document.getElementById("sport-hud");
    if (!walkMode || !sportState.mode) { hud.classList.add("hidden"); return; }
    hud.classList.remove("hidden");
    const isB = sportState.mode === "bball";
    const st = sportState.stats[sportState.mode];
    document.getElementById("sp-mode-name").textContent = isB ? "🏀 彩虹球场投篮" : "⚽ 足球场射门";
    document.getElementById("sp-score").textContent = st.score;
    document.getElementById("sp-streak").textContent = st.streak;
    document.getElementById("sp-tries").textContent = st.tries;
    document.getElementById("sp-tip").innerHTML = isB
      ? "已锁定最近篮筐并开启<b>抛物线辅助</b>：长按 <b>F</b> 蓄力，<b>绿区</b>松手完美空心（三分线外 +3）！"
      : "已锁定最近球门并开启<b>弧线瞄准辅助</b>：长按 <b>F</b> 蓄力，<b>绿区</b>松手兜射死角破门！";
    document.getElementById("sp-shoot-btn").textContent = isB ? "长按蓄力投篮 (F)" : "长按蓄力射门 (F)";
    syncTouchPadLabels();
  }

  function findNearestTarget(mode, fromPos) {
    if (mode === "bball") {
      const list = hoopRims.length ? hoopRims : [new THREE.Vector3(-39.5, 3.08, -313.0), new THREE.Vector3(-60.5, 3.08, -313.0)];
      let best = list[0], bestD = 1e9;
      for (const r of list) { const d = fromPos.distanceTo(r); if (d < bestD) { bestD = d; best = r; } }
      return { pos: best.clone(), dist: bestD };
    } else {
      const list = footballGoals.length ? footballGoals : [{ pos: new THREE.Vector3(-65.6, 1.25, -114.3), isNorth: true }, { pos: new THREE.Vector3(-119.5, 1.25, -30.3), isNorth: false }];
      let best = list[0], bestD = 1e9;
      for (const g of list) { const d = fromPos.distanceTo(g.pos); if (d < bestD) { bestD = d; best = g; } }
      return { pos: best.pos.clone(), dist: bestD };
    }
  }

  function computeBallisticVel(start, end, grav, flightTime) {
    return new THREE.Vector3(
      (end.x - start.x) / flightTime,
      (end.y - start.y - 0.5 * grav * flightTime * flightTime) / flightTime,
      (end.z - start.z) / flightTime
    );
  }

  function releaseSportShot() {
    if (!sportState.charging || !sportState.holding || !sportState.mode) return;
    sportState.charging = false; sportState.holding = false; sportState.flying = true; sportState.flightT = 0; sportState.scoredThisShot = false;
    const isB = sportState.mode === "bball";
    const ball = isB ? bballMesh : fballMesh;
    const st = sportState.stats[sportState.mode];
    st.tries++;

    const pwr = sportState.power;
    const inGreen = pwr >= 0.66 && pwr <= 0.84;
    const err = inGreen ? 0 : (pwr < 0.66 ? (pwr - 0.66) * 2.2 : (pwr - 0.84) * 3.0);
    const start = ball.position.clone();
    const tgt = sportState.targetPos.clone();
    sportState.shotPts = isB ? (start.distanceTo(tgt) > 6.75 ? 3 : 2) : 1;

    if (isB) {
      // Basketball parabolic shot: perfect green lands dead-center in rim; off-green deflects slightly!
      const aimEnd = tgt.clone().add(new THREE.Vector3(err * 1.1, err * 0.45, (Math.random() - 0.5) * Math.abs(err) * 0.8));
      const tFlight = Math.max(0.72, Math.min(1.38, start.distanceTo(tgt) * 0.082 + 0.42));
      sportState.ballVel.copy(computeBallisticVel(start, aimEnd, -15.5, tFlight));
    } else {
      // Football curved shot into goal mouth (aim offset controlled subtly by player yaw!)
      const aimEnd = tgt.clone().add(new THREE.Vector3((Math.random() - 0.5) * (inGreen ? 1.8 : 4.2), inGreen ? 0.35 : Math.max(-0.6, err * 2.4), 0));
      const tFlight = Math.max(0.55, Math.min(1.45, start.distanceTo(tgt) * 0.036 + 0.25));
      sportState.ballVel.copy(computeBallisticVel(start, aimEnd, -14.5, tFlight));
    }
    document.getElementById("sp-meter-fill").style.width = "0%";
    syncSportHud();
  }

  function recallActiveBall() {
    if (!sportState.mode) return;
    sportState.flying = false; sportState.holding = true; sportState.charging = false; sportState.power = 0;
    document.getElementById("sp-meter-fill").style.width = "0%";
    syncSportHud();
  }

  function dropActiveBall() {
    sportState.mode = null; sportState.holding = false; sportState.charging = false; sportState.flying = false;
    targetHalo.visible = false;
    arcDots.forEach((d) => { d.visible = false; });
    bballMesh.position.copy(bballHome); fballMesh.position.copy(fballHome);
    syncSportHud();
  }

  const shootBtn = document.getElementById("sp-shoot-btn");
  shootBtn.addEventListener("pointerdown", (e) => { e.stopPropagation(); if (sportState.mode && sportState.holding) { sportState.charging = true; sportState.power = 0; sportState.powerDir = 1; } });
  window.addEventListener("pointerup", () => { if (sportState.charging) releaseSportShot(); });
  document.getElementById("sp-recall-btn").addEventListener("click", recallActiveBall);
  document.getElementById("sp-drop-btn").addEventListener("click", dropActiveBall);

  // --- #3 FPV CAMPUS DRONE (Sleek DJI/Cinewhoop 3D Quadcopter + High-Speed FPV Physics) ---
  const droneGroup = new THREE.Group();
  const droneRotors = [];
  let droneTurboGlow = null;
  (function buildDroneMesh() {
    const shellMat = new THREE.MeshStandardMaterial({ color: 0xf1f4f8, roughness: 0.25, metalness: 0.18 });
    const carbonMat = new THREE.MeshStandardMaterial({ color: 0x1e242c, roughness: 0.42, metalness: 0.65 });
    const copperMat = new THREE.MeshStandardMaterial({ color: 0xc88a3c, roughness: 0.28, metalness: 0.85 });
    const accentMat = new THREE.MeshStandardMaterial({ color: 0xd94b3a, roughness: 0.28, metalness: 0.25 });
    const glassMat = new THREE.MeshStandardMaterial({ color: 0x09131f, roughness: 0.06, metalness: 0.95 });
    const propDiscMat = new THREE.MeshBasicMaterial({ color: 0xbae6fd, transparent: true, opacity: 0.26, side: THREE.DoubleSide });
    const ledCyanMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
    const ledRedMat = new THREE.MeshBasicMaterial({ color: 0xf43f5e });
    const ledGreenMat = new THREE.MeshBasicMaterial({ color: 0x22c55e });

    // Streamlined sculpted aerodynamic fuselage (pearl-white upper shell + carbon belly)
    const upperBody = new THREE.Mesh(new THREE.SphereGeometry(0.28, 18, 12), shellMat);
    upperBody.scale.set(0.82, 0.34, 1.55); upperBody.position.set(0, 0.04, 0.02); droneGroup.add(upperBody);
    const lowerChassis = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.07, 0.56), carbonMat);
    lowerChassis.position.set(0, -0.02, 0.02); droneGroup.add(lowerChassis);
    const racingStripe = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.025, 0.46), accentMat);
    racingStripe.position.set(0, 0.125, 0.04); droneGroup.add(racingStripe);

    // Front 3-axis gimbal & reflective sapphire camera lens
    const gimbal = new THREE.Mesh(new THREE.SphereGeometry(0.095, 14, 10), carbonMat);
    gimbal.position.set(0, -0.02, -0.36); droneGroup.add(gimbal);
    const lensRing = new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.068, 0.06, 16), copperMat);
    lensRing.rotation.x = Math.PI / 2; lensRing.position.set(0, -0.02, -0.43); droneGroup.add(lensRing);
    const lensGlass = new THREE.Mesh(new THREE.CircleGeometry(0.052, 16), glassMat);
    lensGlass.rotation.y = Math.PI; lensGlass.position.set(0, -0.02, -0.462); droneGroup.add(lensGlass);

    // Rear smart battery pack with 4 green status LEDs + turbo thruster glow
    const batt = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.085, 0.16), carbonMat);
    batt.position.set(0, 0.02, 0.34); droneGroup.add(batt);
    for (let i = 0; i < 4; i++) {
      const bLed = new THREE.Mesh(new THREE.BoxGeometry(0.028, 0.018, 0.015), ledGreenMat);
      bLed.position.set(-0.06 + i * 0.04, 0.04, 0.422); droneGroup.add(bLed);
    }
    droneTurboGlow = new THREE.Mesh(
      new THREE.SphereGeometry(0.11, 10, 8),
      new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.0 })
    );
    droneTurboGlow.scale.set(1.2, 0.55, 1.8); droneTurboGlow.position.set(0, 0.01, 0.47);
    droneGroup.add(droneTurboGlow);

    // Twin sleek landing skids
    for (const sx of [-0.16, 0.16]) {
      const skid = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.48, 8), carbonMat);
      skid.rotation.x = Math.PI / 2; skid.position.set(sx, -0.14, 0.02); droneGroup.add(skid);
      for (const sz of [-0.14, 0.16]) {
        const strut = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.13, 6), carbonMat);
        strut.position.set(sx * 0.88, -0.08, sz); strut.rotation.z = sx > 0 ? 0.25 : -0.25; droneGroup.add(strut);
      }
    }

    // 4 swept carbon arms + brushless copper motors + Cinewhoop ducted guards + spinning rotors
    const armDirs = [[-1, -1], [1, -1], [-1, 1], [1, 1]];
    armDirs.forEach(([sx, sz]) => {
      const arm = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.026, 0.68), carbonMat);
      arm.position.set(sx * 0.26, 0.01, sz * 0.24);
      arm.rotation.y = sx * sz > 0 ? Math.PI / 4 : -Math.PI / 4;
      droneGroup.add(arm);

      const mx = sx * 0.47, mz = sz * 0.43;
      const motorBase = new THREE.Mesh(new THREE.CylinderGeometry(0.056, 0.062, 0.055, 14), carbonMat);
      motorBase.position.set(mx, 0.035, mz); droneGroup.add(motorBase);
      const stator = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.058, 0.022, 14), copperMat);
      stator.position.set(mx, 0.05, mz); droneGroup.add(stator);
      const spinner = new THREE.Mesh(new THREE.ConeGeometry(0.026, 0.04, 10), shellMat);
      spinner.position.set(mx, 0.095, mz); droneGroup.add(spinner);

      // Cinewhoop protective rotor duct ring
      const duct = new THREE.Mesh(new THREE.TorusGeometry(0.245, 0.016, 8, 28), carbonMat);
      duct.rotation.x = Math.PI / 2; duct.position.set(mx, 0.072, mz); droneGroup.add(duct);

      // Dual-blade rotor + translucent motion-blur disc
      const rGrp = new THREE.Group();
      rGrp.position.set(mx, 0.078, mz);
      const disc = new THREE.Mesh(new THREE.CircleGeometry(0.23, 22), propDiscMat); disc.rotation.x = -Math.PI / 2; rGrp.add(disc);
      const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.008, 0.036), carbonMat); rGrp.add(b1);
      const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.036, 0.008, 0.44), carbonMat); rGrp.add(b2);
      droneGroup.add(rGrp); droneRotors.push(rGrp);

      // Front cyan / rear crimson navigation LEDs under motor pods
      const led = new THREE.Mesh(new THREE.SphereGeometry(0.028, 8, 8), sz < 0 ? ledCyanMat : ledRedMat);
      led.position.set(mx, -0.005, mz); droneGroup.add(led);
    });
    droneGroup.scale.setScalar(1.18);
    droneGroup.visible = false;
    scene.add(droneGroup);
  })();

  const droneState = {
    pos: new THREE.Vector3(-82, 26, -150),
    vel: new THREE.Vector3(),
    yaw: -0.45, targetYaw: -0.45,
    pitch: -0.18, targetPitch: -0.18,
    fpv: false, battery: 99.0,
    camCurrentPos: new THREE.Vector3(),
    savedPos: new THREE.Vector3(), savedTarget: new THREE.Vector3(),
  };

  function enterDroneMode(startPos, startYaw) {
    if (walkMode) exitWalkMode();
    if (photoMode) exitPhotoMode();
    if (!droneMode) {
      droneState.savedPos.copy(camera.position);
      droneState.savedTarget.copy(controls.target);
    }
    droneMode = true; flyState = null; tourEnabled = false; controls.autoRotate = false; controls.enabled = false;
    const sp = startPos || new THREE.Vector3(-82, 26, -150);
    droneState.pos.copy(sp);
    droneState.vel.set(0, 0, 0);
    droneState.yaw = droneState.targetYaw = (startYaw !== undefined ? startYaw : -0.45);
    droneState.pitch = droneState.targetPitch = -0.16;
    droneState.fpv = false;
    droneState.camCurrentPos.set(sp.x + Math.sin(droneState.yaw) * 4.2, sp.y + 1.4, sp.z + Math.cos(droneState.yaw) * 4.2);
    droneGroup.position.copy(sp);
    droneGroup.visible = true;
    document.getElementById("drone-cam-toggle").textContent = "追踪视角 (V)";
    document.body.classList.add("drone-mode");
    document.getElementById("drone-hud").classList.remove("hidden");
    document.getElementById("drone-bar").classList.remove("hidden");
    document.getElementById("minimap-wrap").classList.remove("hidden");
    document.getElementById("walk-hint").textContent = "W A S D 飞行 · 空格/R 上升 · C 下降 · Shift 涡轮冲刺 · 鼠标拖拽转向 · V 切换视角 · Esc 返航";
    document.getElementById("walk-hint").classList.remove("hidden");
    document.getElementById("btn-drone").classList.add("active");
    document.getElementById("btn-tour").classList.remove("active");
    storyCard.classList.add("hidden");
    syncTouchPadLabels();
  }

  function exitDroneMode() {
    if (!droneMode) return;
    droneMode = false;
    droneGroup.visible = false;
    controls.enabled = true;
    camera.fov = 40; camera.updateProjectionMatrix();
    camera.rotation.z = 0;
    camera.position.copy(droneState.savedPos);
    controls.target.copy(droneState.savedTarget);
    controls.update();
    document.body.classList.remove("drone-mode");
    document.getElementById("drone-hud").classList.add("hidden");
    document.getElementById("drone-bar").classList.add("hidden");
    if (!walkMode) document.getElementById("minimap-wrap").classList.add("hidden");
    document.getElementById("walk-hint").textContent = "W A S D 移动 · Shift 冲刺 · 空格 跳跃 · C 蹲下 · F 蓄力投篮/射门 · V 切换视角 · Esc 退出";
    document.getElementById("walk-hint").classList.add("hidden");
    document.getElementById("btn-drone").classList.remove("active");
  }

  document.getElementById("btn-drone").addEventListener("click", () => droneMode ? exitDroneMode() : enterDroneMode());
  document.getElementById("drone-exit").addEventListener("click", exitDroneMode);
  document.getElementById("drone-cam-toggle").addEventListener("click", () => {
    if (!droneMode) return;
    droneState.fpv = !droneState.fpv;
    document.getElementById("drone-cam-toggle").textContent = droneState.fpv ? "FPV 机头 (V)" : "追踪视角 (V)";
    droneGroup.visible = !droneState.fpv;
  });

  // --- #9 12 HIDDEN CAMPUS BADGES / MEMORY SHARDS ---
  const BADGE_KEY = "nuit_3d_badges_v1";
  let collectedBadges = {};
  try { collectedBadges = JSON.parse(localStorage.getItem(BADGE_KEY) || "{}"); } catch (e) {}

  const BADGE_DEFS = [
    { id: "B01", name: "东南门校名墙", note: "新生报到的第一张合照", x: 190, z: 86 },
    { id: "B02", name: "D座钟楼广场", note: "抬头看见「创新 · 融合 · 进取」", x: 148, z: 54 },
    { id: "B03", name: "图书馆大台阶", note: "期末周清晨六点的长队", x: -64, z: 18 },
    { id: "B04", name: "三尖峰看台前", note: "精勤博学 · 学以致用", x: -120, z: -90 },
    { id: "B05", name: "体育馆列柱厅", note: "室内球场与傍晚微风", x: -48, z: -126 },
    { id: "B06", name: "彩虹篮球场", note: "五片球场的橘色夕阳", x: -48, z: -328 },
    { id: "B07", name: "鹭湖亲水岸", note: "白鹭掠过湖面的瞬间", x: -82, z: -268 },
    { id: "B08", name: "H座临湖钟楼", note: "学四饭堂的烟火气", x: 32, z: -220 },
    { id: "B09", name: "C座圆柱鼓楼", note: "C++ 教学楼的早八铃声", x: 56, z: -32 },
    { id: "B10", name: "行政楼柱廊", note: "岭南绿荫与全景圆厅", x: 146, z: -286 },
    { id: "B11", name: "东软小镇学一食堂", note: "小镇夜宵与晚归灯火", x: 668, z: -536 },
    { id: "B12", name: "南海大学城地铁站", note: "佛山三号线出发去远方", x: 876, z: -356 },
  ];

  const badgeCoreMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, emissive: 0xd97706, emissiveIntensity: 0.75, roughness: 0.18, metalness: 0.85 });
  const badgeRingMat = new THREE.MeshBasicMaterial({ color: 0xfef08a, transparent: true, opacity: 0.72, side: THREE.DoubleSide });
  const badgeBeamMat = new THREE.MeshBasicMaterial({ color: 0xfde047, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });

  const campusBadges = BADGE_DEFS.map((def) => {
    const g = new THREE.Group();
    const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.52, 0), badgeCoreMat); g.add(gem);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.70, 0.84, 24), badgeRingMat); ring.rotation.x = Math.PI / 2; g.add(ring);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.45, 7.5, 10, 1, true), badgeBeamMat); beam.position.y = 3.2; g.add(beam);
    g.position.set(def.x, 1.4, def.z);
    g.visible = !collectedBadges[def.id];
    scene.add(g);
    return { ...def, group: g, gem, baseY: 1.4 };
  });

  function updateBadgeCounterUI() {
    const cnt = campusBadges.filter((b) => collectedBadges[b.id]).length;
    document.getElementById("badge-count").textContent = cnt;
  }
  updateBadgeCounterUI();

  document.getElementById("badge-pill").addEventListener("click", () => {
    const refPos = droneMode ? droneState.pos : (walkMode ? walkState.pos : controls.target);
    let best = null, bestD = 1e9;
    for (const b of campusBadges) {
      if (collectedBadges[b.id]) continue;
      const d = Math.hypot(b.x - refPos.x, b.z - refPos.z);
      if (d < bestD) { bestD = d; best = b; }
    }
    if (!best) {
      showSportToast("🏆 已集齐全部 12 枚东软校园彩蛋！", true);
    } else {
      const dx = best.x - refPos.x, dz = best.z - refPos.z;
      const dir = (dz < -20 ? "北" : (dz > 20 ? "南" : "")) + (dx > 20 ? "东" : (dx < -20 ? "西" : "")) || "附近";
      showSportToast(`✦ 最近彩蛋：${best.name}（${dir}方 ${Math.round(bestD)}m）`, false);
      if (!walkMode && !droneMode) {
        flyTo(new THREE.Vector3(best.x + 42, 26, best.z + 42), new THREE.Vector3(best.x, 2, best.z), null);
      }
    }
  });

  // --- #12 DYNAMIC WEATHER SYSTEM (Clear / Lingnan Rain / Falling Petals) ---
  const RAIN_COUNT = 1600;
  const rainPos = new Float32Array(RAIN_COUNT * 6);
  const rainOffsets = [];
  for (let i = 0; i < RAIN_COUNT; i++) {
    rainOffsets.push({
      x: (Math.random() - 0.5) * 120,
      y: Math.random() * 64,
      z: (Math.random() - 0.5) * 120,
      spd: 26 + Math.random() * 14,
    });
  }
  const rainGeo = new THREE.BufferGeometry();
  rainGeo.setAttribute("position", new THREE.BufferAttribute(rainPos, 3));
  const rainLines = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({ color: 0xcfe4f8, transparent: true, opacity: 0.42 }));
  rainLines.frustumCulled = false; rainLines.visible = false;
  scene.add(rainLines);

  const PETAL_COUNT = 850;
  const petalPos = new Float32Array(PETAL_COUNT * 3);
  const petalData = [];
  for (let i = 0; i < PETAL_COUNT; i++) {
    petalData.push({
      x: (Math.random() - 0.5) * 110,
      y: Math.random() * 48,
      z: (Math.random() - 0.5) * 110,
      spd: 1.5 + Math.random() * 1.4,
      ph: Math.random() * Math.PI * 2,
    });
  }
  const petalGeo = new THREE.BufferGeometry();
  petalGeo.setAttribute("position", new THREE.BufferAttribute(petalPos, 3));
  const petalTex = (function () {
    const c = document.createElement("canvas"); c.width = 32; c.height = 32;
    const g = c.getContext("2d");
    const gr = g.createRadialGradient(16, 16, 2, 16, 16, 14);
    gr.addColorStop(0, "rgba(255,212,222,1)"); gr.addColorStop(0.65, "rgba(246,158,178,0.9)"); gr.addColorStop(1, "rgba(246,158,178,0)");
    g.fillStyle = gr; g.beginPath(); g.ellipse(16, 16, 13, 8, 0.4, 0, Math.PI * 2); g.fill();
    return new THREE.CanvasTexture(c);
  })();
  const petalPoints = new THREE.Points(petalGeo, new THREE.PointsMaterial({ map: petalTex, size: 0.72, transparent: true, opacity: 0.9, depthWrite: false }));
  petalPoints.frustumCulled = false; petalPoints.visible = false;
  scene.add(petalPoints);

  function applyWeatherMood() {
    rainLines.visible = weatherMode === "rain";
    petalPoints.visible = weatherMode === "petals";
    const btn = document.getElementById("btn-weather");
    btn.textContent = weatherMode === "rain" ? "🌧 阵雨" : (weatherMode === "petals" ? "🌸 落花" : "☀ 晴");
    btn.classList.toggle("active", weatherMode !== "clear");
    if (weatherMode === "rain") {
      if (currentMode === "day") {
        skyMat.uniforms.topColor.value.setHex(0x526478); skyMat.uniforms.bottomColor.value.setHex(0xa8b8c8);
        scene.fog.color.setHex(0x9eb0c0); scene.fog.density = 0.00058;
        sunLight.intensity = 0.85; renderer.toneMappingExposure = 0.96;
      } else {
        scene.fog.density = 0.00062;
      }
    }
  }

  function setWeather(w) {
    weatherMode = w;
    setMode(currentMode);
  }
  document.getElementById("btn-weather").addEventListener("click", () => {
    setWeather(weatherMode === "clear" ? "rain" : (weatherMode === "rain" ? "petals" : "clear"));
  });

  // --- #15 GTA-STYLE CIRCULAR MINIMAP RADAR ---
  const mmCtx = document.getElementById("minimap-canvas").getContext("2d");
  const mmNorthEl = document.querySelector(".mm-north");
  function drawMinimap(px, pz, yaw) {
    const W = 156, H = 156, cx = W / 2, cy = H / 2, R = 74;
    const scale = 0.36; // 1m = 0.36px (~205m radius visible!)
    mmCtx.clearRect(0, 0, W, H);
    mmCtx.save();
    mmCtx.beginPath(); mmCtx.arc(cx, cy, R, 0, Math.PI * 2); mmCtx.clip();

    // Subtle radar grid
    mmCtx.strokeStyle = "rgba(255,255,255,0.10)"; mmCtx.lineWidth = 1;
    [28, 54].forEach((rr) => { mmCtx.beginPath(); mmCtx.arc(cx, cy, rr, 0, Math.PI * 2); mmCtx.stroke(); });

    const cosY = Math.cos(yaw), sinY = Math.sin(yaw);
    const toRadar = (wx, wz) => {
      const dx = wx - px, dz = wz - pz;
      const rx = dx * cosY - dz * sinY;
      const ry = dx * sinY + dz * cosY;
      return [cx + rx * scale, cy + ry * scale];
    };

    // Luhu Lake water blotch on radar
    const [lx, ly] = toRadar(-120, -255);
    mmCtx.fillStyle = "rgba(45, 138, 162, 0.36)";
    mmCtx.beginPath(); mmCtx.ellipse(lx, ly, 42, 32, -yaw, 0, Math.PI * 2); mmCtx.fill();

    // Nearby building footprints
    mmCtx.fillStyle = "rgba(203, 213, 225, 0.28)";
    for (let i = 0; i < colliders.length; i++) {
      const c = colliders[i];
      const mx = (c.minX + c.maxX) * 0.5, mz = (c.minZ + c.maxZ) * 0.5;
      if (Math.abs(mx - px) > 230 || Math.abs(mz - pz) > 230) continue;
      const [rx, ry] = toRadar(mx, mz);
      const bw = Math.max(3, (c.maxX - c.minX) * scale);
      const bh = Math.max(3, (c.maxZ - c.minZ) * scale);
      mmCtx.save(); mmCtx.translate(rx, ry); mmCtx.rotate(yaw);
      mmCtx.fillRect(-bw / 2, -bh / 2, bw, bh);
      mmCtx.restore();
    }

    // Basketball & Football spots
    const [bx, by] = toRadar(bballHome.x, bballHome.z);
    mmCtx.fillStyle = "#f59e0b"; mmCtx.beginPath(); mmCtx.arc(bx, by, 3.8, 0, Math.PI * 2); mmCtx.fill();
    const [fx, fy] = toRadar(fballHome.x, fballHome.z);
    mmCtx.fillStyle = "#22c55e"; mmCtx.beginPath(); mmCtx.arc(fx, fy, 3.8, 0, Math.PI * 2); mmCtx.fill();

    // Live Campus Shuttles (cyan)
    shuttles.forEach((sh) => {
      const [sx, sy] = toRadar(sh.group.position.x, sh.group.position.z);
      mmCtx.fillStyle = "#38bdf8"; mmCtx.beginPath(); mmCtx.arc(sx, sy, 3.4, 0, Math.PI * 2); mmCtx.fill();
    });

    // Uncollected Hidden Badges (pulsing gold diamonds)
    const pulse = 3.2 + Math.sin(elapsed * 4.5) * 0.9;
    campusBadges.forEach((b) => {
      if (collectedBadges[b.id]) return;
      const [gx, gy] = toRadar(b.x, b.z);
      mmCtx.fillStyle = "#facc15";
      mmCtx.beginPath();
      mmCtx.moveTo(gx, gy - pulse); mmCtx.lineTo(gx + pulse, gy);
      mmCtx.lineTo(gx, gy + pulse); mmCtx.lineTo(gx - pulse, gy);
      mmCtx.closePath(); mmCtx.fill();
    });

    // Forward FOV cone + center player/drone arrow
    mmCtx.fillStyle = "rgba(255, 255, 255, 0.14)";
    mmCtx.beginPath(); mmCtx.moveTo(cx, cy); mmCtx.arc(cx, cy, 34, -Math.PI * 0.68, -Math.PI * 0.32); mmCtx.closePath(); mmCtx.fill();
    mmCtx.fillStyle = "#ffffff";
    mmCtx.beginPath(); mmCtx.moveTo(cx, cy - 6.5); mmCtx.lineTo(cx + 4.8, cy + 5); mmCtx.lineTo(cx, cy + 2.5); mmCtx.lineTo(cx - 4.8, cy + 5); mmCtx.closePath(); mmCtx.fill();
    mmCtx.restore();

    // Rotate North indicator around rim
    const nAng = yaw - Math.PI / 2;
    mmNorthEl.style.left = (78 + Math.cos(nAng) * 66) + "px";
    mmNorthEl.style.top = (78 + Math.sin(nAng) * 66 - 6) + "px";
  }

  // --- #14 PURE WEB AUDIO SPATIAL SFX & LO-FI CAMPUS RADIO (ZERO EXTERNAL FILES!) ---
  const campusAudio = {
    ctx: null, enabled: false, rainGain: null, bgmTimer: null, chordIdx: 0, lastStepIdx: -1,
    init() {
      if (this.ctx) return;
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      this.ctx = new AC();
      // Continuous soft Lingnan rain pink-noise generator
      const bufLen = this.ctx.sampleRate * 2;
      const buf = this.ctx.createBuffer(1, bufLen, this.ctx.sampleRate);
      const data = buf.getChannelData(0);
      let b0 = 0, b1 = 0, b2 = 0;
      for (let i = 0; i < bufLen; i++) {
        const w = Math.random() * 2 - 1;
        b0 = 0.997 * b0 + w * 0.029; b1 = 0.985 * b1 + w * 0.032; b2 = 0.950 * b2 + w * 0.048;
        data[i] = (b0 + b1 + b2 + w * 0.02) * 0.45;
      }
      const src = this.ctx.createBufferSource(); src.buffer = buf; src.loop = true;
      const filt = this.ctx.createBiquadFilter(); filt.type = "bandpass"; filt.frequency.value = 1150; filt.Q.value = 0.7;
      this.rainGain = this.ctx.createGain(); this.rainGain.gain.value = 0.0;
      src.connect(filt); filt.connect(this.rainGain); this.rainGain.connect(this.ctx.destination);
      src.start();
    },
    toggle() {
      this.init();
      if (!this.ctx) return;
      if (this.ctx.state === "suspended") this.ctx.resume();
      this.enabled = !this.enabled;
      const btn = document.getElementById("btn-audio");
      btn.textContent = this.enabled ? "🔊 音效" : "🔇 音效";
      btn.classList.toggle("active", this.enabled);
      if (this.enabled) {
        this.startBgm();
        this.playChime([523.25, 659.25, 783.99], 0.08);
      } else {
        if (this.bgmTimer) { clearInterval(this.bgmTimer); this.bgmTimer = null; }
        if (this.rainGain) this.rainGain.gain.setTargetAtTime(0, this.ctx.currentTime, 0.15);
      }
    },
    startBgm() {
      if (this.bgmTimer) clearInterval(this.bgmTimer);
      const chords = [
        [261.63, 329.63, 392.00, 493.88], // Cmaj7
        [220.00, 261.63, 329.63, 392.00], // Am7
        [174.61, 220.00, 261.63, 329.63], // Fmaj7
        [196.00, 246.94, 293.66, 392.00], // G6
      ];
      const playChord = () => {
        if (!this.enabled || !this.ctx) return;
        const now = this.ctx.currentTime;
        const notes = chords[this.chordIdx % chords.length];
        this.chordIdx++;
        notes.forEach((freq, idx) => {
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          const lp = this.ctx.createBiquadFilter();
          osc.type = idx === 0 ? "sine" : "triangle";
          osc.frequency.value = freq;
          lp.type = "lowpass"; lp.frequency.value = 680;
          gain.gain.setValueAtTime(0.0001, now + idx * 0.07);
          gain.gain.linearRampToValueAtTime(0.022, now + idx * 0.07 + 0.35);
          gain.gain.exponentialRampToValueAtTime(0.0001, now + 3.8);
          osc.connect(lp); lp.connect(gain); gain.connect(this.ctx.destination);
          osc.start(now + idx * 0.07); osc.stop(now + 3.95);
        });
      };
      playChord();
      this.bgmTimer = setInterval(playChord, 4100);
    },
    playFootstep() {
      if (!this.enabled || !this.ctx) return;
      const now = this.ctx.currentTime;
      const osc = this.ctx.createOscillator(), g = this.ctx.createGain();
      osc.type = "sine"; osc.frequency.setValueAtTime(115 + Math.random() * 25, now);
      osc.frequency.exponentialRampToValueAtTime(42, now + 0.065);
      g.gain.setValueAtTime(0.055, now); g.gain.exponentialRampToValueAtTime(0.001, now + 0.07);
      osc.connect(g); g.connect(this.ctx.destination); osc.start(now); osc.stop(now + 0.08);
    },
    playBounce() {
      if (!this.enabled || !this.ctx) return;
      const now = this.ctx.currentTime;
      const osc = this.ctx.createOscillator(), g = this.ctx.createGain();
      osc.type = "triangle"; osc.frequency.setValueAtTime(165, now);
      osc.frequency.exponentialRampToValueAtTime(58, now + 0.11);
      g.gain.setValueAtTime(0.11, now); g.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
      osc.connect(g); g.connect(this.ctx.destination); osc.start(now); osc.stop(now + 0.13);
    },
    playChime(freqs, vol) {
      if (!this.enabled || !this.ctx) return;
      const now = this.ctx.currentTime;
      freqs.forEach((f, i) => {
        const osc = this.ctx.createOscillator(), g = this.ctx.createGain();
        osc.type = "sine"; osc.frequency.value = f;
        g.gain.setValueAtTime(0.0001, now + i * 0.075);
        g.gain.linearRampToValueAtTime(vol || 0.09, now + i * 0.075 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.075 + 0.55);
        osc.connect(g); g.connect(this.ctx.destination);
        osc.start(now + i * 0.075); osc.stop(now + i * 0.075 + 0.6);
      });
    },
    playMeow() {
      if (!this.enabled || !this.ctx) return;
      const now = this.ctx.currentTime;
      const osc = this.ctx.createOscillator(), g = this.ctx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(620, now);
      osc.frequency.linearRampToValueAtTime(940, now + 0.12);
      osc.frequency.exponentialRampToValueAtTime(480, now + 0.36);
      g.gain.setValueAtTime(0.001, now); g.gain.linearRampToValueAtTime(0.11, now + 0.05);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.38);
      osc.connect(g); g.connect(this.ctx.destination); osc.start(now); osc.stop(now + 0.4);
    },
  };
  document.getElementById("btn-audio").addEventListener("click", () => campusAudio.toggle());

  // --- #16 3D FLOATING WISH LANTERNS / SHARED CAMPUS MESSAGE WALL ---
  const LANTERN_KEY = "nuit_3d_lanterns_v1";
  const LANTERN_API = (location.protocol.startsWith("http") ? "/api/lanterns" : null);
  const DEFAULT_LANTERNS = [
    { text: "愿期末高数和计组一次全过！", author: "图书馆常客", x: -58, y: 15, z: 12 },
    { text: "鹭湖傍晚的风永远温柔", author: "A座学姐", x: -92, y: 18, z: -248 },
    { text: "今晚彩虹球场三分必进！", author: "东软库里", x: -46, y: 16, z: -316 },
    { text: "希望四年后还能一起回东软看一看", author: "2024级新生", x: 184, y: 14, z: 82 },
    { text: "学一食堂的宵夜太香了", author: "东软小镇居民", x: 666, y: 18, z: -530 },
    { text: "精勤博学，学以致用，冲鸭！", author: "三尖峰看台", x: -118, y: 17, z: -88 },
  ];
  let savedLanterns = [];
  try { savedLanterns = JSON.parse(localStorage.getItem(LANTERN_KEY) || "[]"); } catch (e) {}
  const lanternLayer = document.getElementById("lantern-labels");
  const wishLanterns = [];
  const lanternShellMat = new THREE.MeshStandardMaterial({ color: 0xfb923c, emissive: 0xf59e0b, emissiveIntensity: 1.35, roughness: 0.45, transparent: true, opacity: 0.92 });
  const lanternCoreMat = new THREE.MeshBasicMaterial({ color: 0xfef3c7 });

  function spawnWishLantern(item) {
    const g = new THREE.Group();
    const shell = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.30, 0.88, 10, 1, false), lanternShellMat); g.add(shell);
    const core = new THREE.Mesh(new THREE.SphereGeometry(0.18, 8, 8), lanternCoreMat); core.position.y = -0.18; g.add(core);
    g.position.set(item.x, item.y, item.z);
    scene.add(g);
    const el = document.createElement("div");
    el.className = "lantern-tag";
    el.textContent = `🏮 「${item.text}」— ${item.author}`;
    lanternLayer.appendChild(el);
    wishLanterns.push({ group: g, el, baseX: item.x, baseY: item.y, baseZ: item.z, ph: Math.random() * Math.PI * 2 });
  }
  [...DEFAULT_LANTERNS, ...savedLanterns].forEach(spawnWishLantern);
  // Automatically pull real shared campus lanterns when hosted on chenqiyue.kdns.fr!
  if (LANTERN_API) {
    fetch(LANTERN_API).then((r) => r.ok ? r.json() : []).then((list) => {
      if (Array.isArray(list)) list.forEach((it) => { if (it && it.text) spawnWishLantern(it); });
    }).catch(() => {});
  }

  const lanternModal = document.getElementById("lantern-modal");
  document.getElementById("btn-lantern").addEventListener("click", () => {
    lanternModal.classList.toggle("hidden");
    if (!lanternModal.classList.contains("hidden")) document.getElementById("lm-text").focus();
  });
  document.getElementById("lm-close").addEventListener("click", () => lanternModal.classList.add("hidden"));
  document.getElementById("lm-night-view").addEventListener("click", () => { setMode("night"); lanternModal.classList.add("hidden"); });
  document.getElementById("lm-launch").addEventListener("click", () => {
    const txt = (document.getElementById("lm-text").value || "").trim();
    if (!txt) { showSportToast("请先写下你的愿望或留言 ~", false); return; }
    const author = (document.getElementById("lm-author").value || "").trim() || "匿名东软人";
    const ref = droneMode ? droneState.pos : (walkMode ? walkState.pos : controls.target);
    const newL = { text: txt, author, x: Math.round((ref.x + (Math.random() - 0.5) * 6) * 10) / 10, y: Math.round(Math.max(8, ref.y + 4) * 10) / 10, z: Math.round((ref.z + (Math.random() - 0.5) * 6) * 10) / 10 };
    savedLanterns.push(newL);
    try { localStorage.setItem(LANTERN_KEY, JSON.stringify(savedLanterns.slice(-30))); } catch (e) {}
    spawnWishLantern(newL);
    if (LANTERN_API) {
      fetch(LANTERN_API, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(newL) }).catch(() => {});
    }
    campusAudio.playChime([392, 523.25, 659.25, 783.99], 0.09);
    document.getElementById("lm-text").value = "";
    lanternModal.classList.add("hidden");
    showSportToast(`🏮 许愿灯已升空：「${txt}」`, true);
  });

  if (location.hash === "#night") setTimeout(() => setMode("night"), 250);
  else if (location.hash === "#town") setTimeout(() => { const lm = LANDMARKS[9]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#metro") setTimeout(() => { const lm = LANDMARKS[11]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#mall") setTimeout(() => { const lm = LANDMARKS[10]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#library") setTimeout(() => { const lm = LANDMARKS[3]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#courts") setTimeout(() => { const lm = LANDMARKS[2]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#grandstand") setTimeout(() => { const lm = LANDMARKS[5]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#gym") setTimeout(() => { const lm = LANDMARKS[6]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#admin") setTimeout(() => { const lm = LANDMARKS[7]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#gate") setTimeout(() => { const lm = LANDMARKS[0]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); }, 300);
  else if (location.hash === "#walk") setTimeout(() => enterWalkMode(WALK_SPAWNS[1].pos, WALK_SPAWNS[1].yaw), 400);
  else if (location.hash === "#bball") setTimeout(() => { enterWalkMode(new THREE.Vector3(-50.8, 0, -313.0), -1.55); }, 450);
  else if (location.hash === "#fball") setTimeout(() => { enterWalkMode(new THREE.Vector3(-79.2, 0, -93.5), -0.58); }, 450);
  else if (location.hash === "#drone") setTimeout(() => { enterDroneMode(new THREE.Vector3(-68, 28, -225), -0.55); }, 450);
  else if (location.hash === "#rain") setTimeout(() => { setWeather("rain"); enterWalkMode(WALK_SPAWNS[1].pos, WALK_SPAWNS[1].yaw); }, 450);
  else if (location.hash === "#lantern") setTimeout(() => { setMode("night"); camera.position.set(-96, 20, -20); controls.target.set(-55, 14, 15); controls.update(); }, 450);
  else if (location.hash === "#cinema") setTimeout(() => { startCinemaTour(); }, 450);
  else if (location.hash === "#avatar-front") setTimeout(() => { enterWalkMode(new THREE.Vector3(-74, 0, 14), 0.25); walkState.charYaw = 0.25; walkState.targetCamDist = 2.6; walkState.camDist = 2.6; walkState.targetCamPitch = 0.08; walkState.camPitch = 0.08; }, 450);
  else if (location.hash === "#mobile-walk") setTimeout(() => { document.body.classList.add("is-touch"); enterWalkMode(new THREE.Vector3(-50.8, 0, -313.0), -1.55); syncTouchPadLabels(); }, 450);
  else if (location.hash === "#story") setTimeout(() => { const lm = LANDMARKS[3]; camera.position.copy(lm.camPos); controls.target.copy(lm.target); controls.update(); showStoryCard(lm); }, 400);

  window.addEventListener("resize", () => {
    camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  let lastTime = performance.now(), elapsed = 0, fpsFrames = 0, fpsTimer = 0;
  const fpsEl = document.getElementById("fps-readout"), projVec = new THREE.Vector3();

  function animate(now) {
    requestAnimationFrame(animate);
    const dt = Math.min(0.1, (now - lastTime) / 1000); lastTime = now; elapsed += dt;

    if (flyState) {
      flyState.t += dt / flyState.duration;
      const raw = Math.min(1.0, flyState.t);
      const ease = raw < 0.5 ? 4 * raw * raw * raw : 1 - Math.pow(-2 * raw + 2, 3) / 2;
      camera.position.lerpVectors(flyState.startPos, flyState.endPos, ease);
      controls.target.lerpVectors(flyState.startTarget, flyState.endTarget, ease);
      if (raw >= 1.0) flyState = null;
    }

    skyMat.uniforms.uTime.value = elapsed;
    waterMats.forEach((m) => { m.roughness = 0.07 + 0.04 * Math.sin(elapsed * 1.8); });

    // Update organic Campus Shuttles (natural curve braking + 3.5s passenger stops at Southeast Gate & Library)
    shuttles.forEach((sh) => {
      const stopUs = [0.005, 0.31];
      let nearStop = -1;
      for (let s = 0; s < stopUs.length; s++) {
        if (Math.abs(sh.u - stopUs[s]) < 0.006 && sh.lastStopIdx !== s) { nearStop = s; break; }
      }
      if (nearStop >= 0) { sh.stopTimer = 3.5; sh.lastStopIdx = nearStop; }
      if (sh.stopTimer > 0) {
        sh.stopTimer -= dt;
        sh.speed += (0 - sh.speed) * Math.min(1, dt * 4.5);
      } else {
        const t1 = shuttleCurve.getTangentAt(sh.u % 1);
        const t2 = shuttleCurve.getTangentAt((sh.u + 0.025) % 1);
        const turnSharpness = 1 - Math.max(0, t1.dot(t2));
        const targetSpd = Math.max(0.0022, 0.0054 - turnSharpness * 0.018);
        sh.speed += (targetSpd - sh.speed) * Math.min(1, dt * 2.2);
        sh.u = (sh.u + sh.speed * dt) % 1;
        if (Math.abs(sh.u - stopUs[0]) > 0.05 && Math.abs(sh.u - stopUs[1]) > 0.05) sh.lastStopIdx = -1;
      }
      const p = shuttleCurve.getPointAt(sh.u);
      const ahead = shuttleCurve.getPointAt((sh.u + 0.004) % 1);
      sh.group.position.copy(p);
      sh.group.lookAt(ahead);
    });

    // Update organic Luhu Lake White Egrets (natural flap-and-glide wing rhythm + turn banking)
    birds.forEach((b) => {
      b.ang += b.spd * dt;
      const nx = b.cx + Math.cos(b.ang) * b.rx;
      const nz = b.cz + Math.sin(b.ang) * b.rz;
      const ny = b.baseY + Math.sin(b.ang * 2.0 + b.flapPhase) * 2.2;
      const vx = -Math.sin(b.ang) * b.rx, vz = Math.cos(b.ang) * b.rz;
      b.group.position.set(nx, ny, nz);
      b.group.rotation.y = Math.atan2(vx, vz);
      b.group.rotation.z = -0.18 - 0.08 * Math.sin(b.ang);
      const cycle = (elapsed * 1.15 + b.flapPhase) % 5.0;
      const wingAng = cycle < 2.2 ? Math.sin(cycle * 9.0) * 0.52 : 0.08 * Math.sin(cycle * 1.5);
      b.wL.rotation.z = wingAng; b.wR.rotation.z = -wingAng;
    });

    // Update GTA-Style Third-Person / First-Person Character Controller (Sprint, Jump, Crouch, Natural Articulated Animation)
    if (walkMode) {
      const smooth = 1 - Math.exp(-11 * dt);
      walkState.camYaw += (walkState.targetCamYaw - walkState.camYaw) * smooth;
      walkState.camPitch += (walkState.targetCamPitch - walkState.camPitch) * smooth;
      walkState.camDist += (walkState.targetCamDist - walkState.camDist) * smooth;

      const isCrouch = !!(walkState.keys["KeyC"] || walkState.keys["ControlLeft"] || touchInput.crouch);
      const isSprint = !!(walkState.keys["ShiftLeft"] || walkState.keys["ShiftRight"] || touchInput.sprint || Math.hypot(touchInput.joyX, touchInput.joyY) > 0.86) && !isCrouch;
      walkState.crouchT += ((isCrouch ? 1 : 0) - walkState.crouchT) * Math.min(1, dt * 10);

      // Camera-relative movement direction (true GTA feel + multi-touch virtual joystick!)
      const fwd = new THREE.Vector3(-Math.sin(walkState.camYaw), 0, -Math.cos(walkState.camYaw));
      const right = new THREE.Vector3(Math.cos(walkState.camYaw), 0, -Math.sin(walkState.camYaw));
      const wish = new THREE.Vector3();
      if (walkState.keys["KeyW"] || walkState.keys["ArrowUp"]) wish.add(fwd);
      if (walkState.keys["KeyS"] || walkState.keys["ArrowDown"]) wish.sub(fwd);
      if (walkState.keys["KeyD"] || walkState.keys["ArrowRight"]) wish.add(right);
      if (walkState.keys["KeyA"] || walkState.keys["ArrowLeft"]) wish.sub(right);
      if (Math.abs(touchInput.joyY) > 0.08) wish.addScaledVector(fwd, touchInput.joyY);
      if (Math.abs(touchInput.joyX) > 0.08) wish.addScaledVector(right, touchInput.joyX);

      const maxSpd = isCrouch ? 2.1 : (isSprint ? 8.6 : 3.6);
      if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(maxSpd);

      // Weighted athletic momentum (fast responsive acceleration, natural deceleration)
      const accelRate = wish.lengthSq() > 0 ? (walkState.grounded ? 9.5 : 3.2) : (walkState.grounded ? 11.0 : 1.2);
      walkState.vel.lerp(wish, 1 - Math.exp(-accelRate * dt));

      const nextX = walkState.pos.x + walkState.vel.x * dt;
      const nextZ = walkState.pos.z + walkState.vel.z * dt;
      if (!hitsBuilding(nextX, walkState.pos.z)) walkState.pos.x = nextX;
      if (!hitsBuilding(walkState.pos.x, nextZ)) walkState.pos.z = nextZ;

      // Dynamic Ground-Height Raycasting + Vertical Jump & Gravity Physics (feet NEVER sink into raised courts/pitches/steps!)
      const gY = getGroundY(walkState.pos.x, walkState.pos.z, walkState.pos.y);
      if (walkState.grounded && walkState.vy <= 0) {
        walkState.pos.y += (gY - walkState.pos.y) * Math.min(1, dt * 18);
        if (Math.abs(gY - walkState.pos.y) < 0.004) walkState.pos.y = gY;
      } else {
        walkState.vy -= 21.5 * dt;
        walkState.pos.y += walkState.vy * dt;
        if (walkState.pos.y <= gY) {
          walkState.pos.y = gY;
          walkState.landSquash = Math.min(1, Math.abs(walkState.vy) / 10.0);
          walkState.vy = 0;
          walkState.grounded = true;
        }
      }
      walkState.landSquash *= Math.exp(-10 * dt);

      // Smoothly turn character body into movement direction (GTA angular momentum)
      const spd = Math.hypot(walkState.vel.x, walkState.vel.z);
      if (spd > 0.25) {
        const targetCharYaw = Math.atan2(walkState.vel.x, walkState.vel.z);
        let diff = targetCharYaw - walkState.charYaw;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        walkState.charYaw += diff * Math.min(1, dt * 11.5);
      }

      // Real Motion-Captured GTA Blend Tree (Idle <-> Walk <-> Run + Crouch Stance + Jump Air-Control)
      const targetMove = Math.min(1, spd / 1.8);
      const targetRun = Math.max(0, Math.min(1, (spd - 4.0) / 3.8));
      walkState.moveBlend += (targetMove - walkState.moveBlend) * Math.min(1, dt * 10);
      walkState.runBlend += (targetRun - walkState.runBlend) * Math.min(1, dt * 8);
      const mb = walkState.moveBlend, rb = walkState.runBlend, cr = walkState.crouchT;
      if (walkState.grounded) {
        walkState.stepPhase += dt * (2.8 + spd * 1.15);
        const sIdx = Math.floor(walkState.stepPhase / Math.PI);
        if (spd > 0.8 && sIdx !== campusAudio.lastStepIdx) { campusAudio.lastStepIdx = sIdx; campusAudio.playFootstep(); }
      }
      const ph = walkState.stepPhase;

      avatar.root.position.set(walkState.pos.x, walkState.pos.y, walkState.pos.z);
      avatar.root.rotation.y = walkState.charYaw;
      avatar.shDisc.position.y = (gY - walkState.pos.y) + 0.025;
      const airH = Math.max(0, walkState.pos.y - gY);
      const shScale = Math.max(0.45, 1 - airH * 0.22);
      avatar.shDisc.scale.set(shScale, shScale, 1);

      if (avatar.model && avatar.mixer) {
        // Crouch & landing-squash vertical compression + natural sprint forward lean
        const squashY = 1.0 - cr * 0.24 - walkState.landSquash * 0.12;
        avatar.model.scale.set(1.0 + cr * 0.04, squashY, 1.0 + cr * 0.04);
        avatar.model.position.y = 0;
        avatar.model.rotation.x = rb * 0.10 + cr * 0.14 + (walkState.grounded ? 0 : -0.08);
        avatar.model.rotation.z = 0;

        // Smooth GTA 3-way locomotion weights (zero abrupt transitions!)
        const wIdle = Math.max(0, 1 - mb);
        const wRun = mb * rb;
        const wWalk = mb * (1 - rb);
        if (avatar.actions.idle) avatar.actions.idle.setEffectiveWeight(wIdle);
        if (avatar.actions.walk) {
          avatar.actions.walk.setEffectiveWeight(wWalk);
          avatar.actions.walk.setEffectiveTimeScale(walkState.grounded ? Math.max(0.75, spd / 2.2) : 0.35);
        }
        if (avatar.actions.run) {
          avatar.actions.run.setEffectiveWeight(wRun);
          avatar.actions.run.setEffectiveTimeScale(walkState.grounded ? Math.max(0.95, spd / 5.4) : 0.45);
        }
        avatar.mixer.update(dt);
      }

      // Dynamic GTA Sprint FOV widening (40° -> 48° when sprinting!)
      const targetFov = 40 + rb * 8.5;
      if (Math.abs(camera.fov - targetFov) > 0.05) {
        camera.fov += (targetFov - camera.fov) * Math.min(1, dt * 6);
        camera.updateProjectionMatrix();
      }

      if (walkState.thirdPerson) {
        // Spring-damped GTA Over-The-Shoulder Follow Camera
        const lookH = 1.48 - cr * 0.38;
        const focus = new THREE.Vector3(
          walkState.pos.x + right.x * 0.38,
          walkState.pos.y + lookH,
          walkState.pos.z + right.z * 0.38
        );
        const hDist = Math.cos(walkState.camPitch) * walkState.camDist;
        const vDist = Math.sin(walkState.camPitch) * walkState.camDist;
        const desiredCam = new THREE.Vector3(
          focus.x + Math.sin(walkState.camYaw) * hDist,
          Math.max(gY + 0.6, focus.y + vDist),
          focus.z + Math.cos(walkState.camYaw) * hDist
        );
        walkState.camCurrentPos.lerp(desiredCam, 1 - Math.exp(-9.5 * dt));
        camera.position.copy(walkState.camCurrentPos);
        camera.lookAt(focus);
      } else {
        // First-Person Eye-Level Camera with organic figure-8 head-bob
        const bobY = walkState.grounded ? Math.sin(ph * 2.0) * 0.042 * mb : 0;
        const bobSway = walkState.grounded ? Math.cos(ph) * 0.02 * mb : 0;
        camera.position.set(
          walkState.pos.x + right.x * bobSway,
          walkState.pos.y + 1.66 - cr * 0.52 + bobY,
          walkState.pos.z + right.z * bobSway
        );
        camera.rotation.order = "YXZ";
        camera.rotation.y = walkState.camYaw;
        camera.rotation.x = walkState.camPitch;
        camera.rotation.z = walkState.grounded ? Math.cos(ph) * 0.004 * mb : 0;
      }
      drawMinimap(walkState.pos.x, walkState.pos.z, walkState.camYaw);
    } else if (droneMode) {
      // Update #3 FPV Campus Drone Flight Physics & Telemetry HUD
      if (walkState.keys["KeyQ"]) droneState.targetYaw += dt * 1.9;
      if (walkState.keys["KeyE"]) droneState.targetYaw -= dt * 1.9;
      const dsmooth = 1 - Math.exp(-9 * dt);
      droneState.yaw += (droneState.targetYaw - droneState.yaw) * dsmooth;
      droneState.pitch += (droneState.targetPitch - droneState.pitch) * dsmooth;

      const dFwd = new THREE.Vector3(-Math.sin(droneState.yaw), 0, -Math.cos(droneState.yaw));
      const dRight = new THREE.Vector3(Math.cos(droneState.yaw), 0, -Math.sin(droneState.yaw));
      const wish = new THREE.Vector3();
      if (walkState.keys["KeyW"] || walkState.keys["ArrowUp"]) wish.add(dFwd);
      if (walkState.keys["KeyS"] || walkState.keys["ArrowDown"]) wish.sub(dFwd);
      if (walkState.keys["KeyD"] || walkState.keys["ArrowRight"]) wish.add(dRight);
      if (walkState.keys["KeyA"] || walkState.keys["ArrowLeft"]) wish.sub(dRight);
      if (Math.abs(touchInput.joyY) > 0.08) wish.addScaledVector(dFwd, touchInput.joyY);
      if (Math.abs(touchInput.joyX) > 0.08) wish.addScaledVector(dRight, touchInput.joyX);
      const turbo = !!(walkState.keys["ShiftLeft"] || walkState.keys["ShiftRight"] || touchInput.sprint);
      const dSpd = turbo ? 58.0 : 26.0;
      if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(dSpd);
      if (walkState.keys["Space"] || walkState.keys["KeyR"] || touchInput.ascend) wish.y += turbo ? 32.0 : 16.0;
      if (walkState.keys["KeyC"] || walkState.keys["ControlLeft"] || touchInput.descend) wish.y -= turbo ? 32.0 : 16.0;

      droneState.vel.lerp(wish, 1 - Math.exp(-6.5 * dt));
      droneState.pos.addScaledVector(droneState.vel, dt);
      const minH = getGroundY(droneState.pos.x, droneState.pos.z, droneState.pos.y) + 1.4;
      droneState.pos.y = Math.max(minH, Math.min(280, droneState.pos.y));

      // Aerodynamic banking, turbo thruster glow & high-RPM spinning rotors
      const localFwdV = droneState.vel.dot(dFwd);
      const localRightV = droneState.vel.dot(dRight);
      droneGroup.position.copy(droneState.pos);
      droneGroup.rotation.order = "YXZ";
      droneGroup.rotation.y = droneState.yaw;
      droneGroup.rotation.x = Math.max(-0.48, Math.min(0.48, -localFwdV * 0.012));
      droneGroup.rotation.z = Math.max(-0.48, Math.min(0.48, -localRightV * 0.014));
      const rpm = turbo ? 68 : 42;
      droneRotors.forEach((r, idx) => { r.rotation.y += dt * (idx % 2 === 0 ? rpm : -rpm); });
      if (droneTurboGlow) {
        const targetGlow = (turbo && droneState.vel.length() > 12) ? (0.55 + Math.sin(elapsed * 28) * 0.15) : 0.0;
        droneTurboGlow.material.opacity += (targetGlow - droneTurboGlow.material.opacity) * Math.min(1, dt * 12);
      }

      const targetFov = 46 + Math.min(22, droneState.vel.length() * 0.42);
      camera.fov += (targetFov - camera.fov) * Math.min(1, dt * 6);
      camera.updateProjectionMatrix();

      if (droneState.fpv) {
        camera.position.copy(droneState.pos);
        camera.rotation.order = "YXZ";
        camera.rotation.y = droneState.yaw;
        camera.rotation.x = droneState.pitch;
        camera.rotation.z = Math.max(-0.22, Math.min(0.22, -localRightV * 0.012));
      } else {
        const backDist = 3.8 + Math.min(1.6, droneState.vel.length() * 0.06);
        const desiredCam = new THREE.Vector3(
          droneState.pos.x + Math.sin(droneState.yaw) * backDist,
          droneState.pos.y + 1.15 - Math.sin(droneState.pitch) * 1.6,
          droneState.pos.z + Math.cos(droneState.yaw) * backDist
        );
        droneState.camCurrentPos.lerp(desiredCam, 1 - Math.exp(-8.5 * dt));
        camera.position.copy(droneState.camCurrentPos);
        camera.lookAt(
          droneState.pos.x - Math.sin(droneState.yaw) * 14,
          droneState.pos.y + Math.sin(droneState.pitch) * 14,
          droneState.pos.z - Math.cos(droneState.yaw) * 14
        );
      }

      droneState.battery = Math.max(12, droneState.battery - dt * 0.04);
      document.getElementById("dh-alt").textContent = Math.max(0, droneState.pos.y).toFixed(1) + "m";
      document.getElementById("dh-spd").textContent = droneState.vel.length().toFixed(1) + "m/s";
      document.getElementById("dh-bat").textContent = Math.round(droneState.battery) + "%";
      drawMinimap(droneState.pos.x, droneState.pos.z, droneState.yaw);
    } else if (tourEnabled) {
      // Update #5 Cinematic Promo-Film Tour
      const shot = CINEMA_SHOTS[cinemaIdx % CINEMA_SHOTS.length];
      cinemaT += dt / shot.dur;
      if (cinemaT >= 1.0) { cinemaT = 0; cinemaIdx = (cinemaIdx + 1) % CINEMA_SHOTS.length; syncCinemaCaption(); }
      const s2 = CINEMA_SHOTS[cinemaIdx % CINEMA_SHOTS.length];
      const u = cinemaT < 0.5 ? 2 * cinemaT * cinemaT : 1 - Math.pow(-2 * cinemaT + 2, 2) / 2;
      camera.position.lerpVectors(s2.p0, s2.p1, u);
      controls.target.lerpVectors(s2.t0, s2.t1, u);
      camera.lookAt(controls.target);
    } else {
      controls.update();
    }

    // --- UPDATE #9 12 HIDDEN CAMPUS BADGES (Spin + Hover + Proximity Collect) ---
    let nearBadgeD = 1e9;
    const collectorPos = droneMode ? droneState.pos : (walkMode ? walkState.pos : null);
    const collectRadius = droneMode ? 4.8 : 2.8;
    for (let i = 0; i < campusBadges.length; i++) {
      const b = campusBadges[i];
      if (collectedBadges[b.id]) continue;
      b.gem.rotation.y = elapsed * 1.8 + i;
      b.group.position.y = b.baseY + Math.sin(elapsed * 2.4 + i) * 0.22;
      if (collectorPos) {
        const d = Math.hypot(b.x - collectorPos.x, b.z - collectorPos.z);
        if (d < nearBadgeD) nearBadgeD = d;
        if (d < collectRadius && Math.abs(collectorPos.y - b.baseY) < (droneMode ? 5.5 : 2.6)) {
          collectedBadges[b.id] = true;
          b.group.visible = false;
          try { localStorage.setItem(BADGE_KEY, JSON.stringify(collectedBadges)); } catch (e) {}
          updateBadgeCounterUI();
          campusAudio.playChime([523.25, 659.25, 783.99, 1046.5], 0.10);
          const doneCnt = campusBadges.filter((x) => collectedBadges[x.id]).length;
          showSportToast(doneCnt === 12
            ? `🏆 全部 12/12 彩蛋集齐！· ${b.name}「${b.note}」`
            : `✦ 收集彩蛋 ${doneCnt}/12 · ${b.name}「${b.note}」`, true);
        }
      }
    }
    const nearEl = document.getElementById("badge-near");
    nearEl.textContent = (collectorPos && nearBadgeD < 60) ? `· ${Math.round(nearBadgeD)}m` : "";

    // --- UPDATE #12 DYNAMIC WEATHER PARTICLES ---
    if (weatherMode === "rain") {
      const arr = rainGeo.attributes.position.array;
      const cx = camera.position.x, cy = camera.position.y, cz = camera.position.z;
      for (let i = 0; i < RAIN_COUNT; i++) {
        const o = rainOffsets[i];
        o.y -= o.spd * dt;
        o.x -= 2.6 * dt;
        if (o.y < -12) { o.y = 52; o.x = (Math.random() - 0.5) * 120; o.z = (Math.random() - 0.5) * 120; }
        const wx = cx + o.x, wy = Math.max(0.1, cy + o.y - 20), wz = cz + o.z;
        const k = i * 6;
        arr[k] = wx; arr[k + 1] = wy; arr[k + 2] = wz;
        arr[k + 3] = wx - 0.14; arr[k + 4] = wy - 1.35; arr[k + 5] = wz;
      }
      rainGeo.attributes.position.needsUpdate = true;
    } else if (weatherMode === "petals") {
      const arr = petalGeo.attributes.position.array;
      const cx = camera.position.x, cy = camera.position.y, cz = camera.position.z;
      for (let i = 0; i < PETAL_COUNT; i++) {
        const p = petalData[i];
        p.y -= p.spd * dt;
        p.x += Math.sin(elapsed * 1.4 + p.ph) * 1.2 * dt;
        p.z += Math.cos(elapsed * 1.1 + p.ph) * 0.9 * dt;
        if (p.y < -10) { p.y = 38; p.x = (Math.random() - 0.5) * 110; p.z = (Math.random() - 0.5) * 110; }
        arr[i * 3] = cx + p.x; arr[i * 3 + 1] = Math.max(0.2, cy + p.y - 16); arr[i * 3 + 2] = cz + p.z;
      }
      petalGeo.attributes.position.needsUpdate = true;
    }

    // --- UPDATE INTERACTIVE BASKETBALL & FOOTBALL MINI-GAMES ---
    bballRing.visible = !(sportState.mode === "bball" && (sportState.holding || sportState.flying));
    fballRing.visible = !(sportState.mode === "fball" && (sportState.holding || sportState.flying));
    bballRing.scale.setScalar(1 + 0.14 * Math.sin(elapsed * 3.2));
    fballRing.scale.setScalar(1 + 0.14 * Math.sin(elapsed * 3.2 + 1.5));
    if (sportState.toastTimer > 0) {
      sportState.toastTimer -= dt;
      if (sportState.toastTimer <= 0) document.getElementById("sport-toast").className = "";
    }

    if (walkMode) {
      // Auto-pickup trigger when walking near basketball or touching football!
      if (!sportState.holding && !sportState.flying) {
        if (walkState.pos.distanceTo(bballMesh.position) < 2.6) {
          sportState.mode = "bball"; sportState.holding = true;
          showSportToast("🏀 已捡起篮球 · 长按 F 投篮！", false);
          syncSportHud();
        } else if (walkState.pos.distanceTo(fballMesh.position) < 2.3) {
          sportState.mode = "fball"; sportState.holding = true;
          showSportToast("⚽ 已控球 · 长按 F 蓄力射门！", false);
          syncSportHud();
        }
      }

      if (sportState.mode) {
        const isB = sportState.mode === "bball";
        const ball = isB ? bballMesh : fballMesh;
        const fwdChar = new THREE.Vector3(Math.sin(walkState.charYaw), 0, Math.cos(walkState.charYaw));
        const rightChar = new THREE.Vector3(Math.cos(walkState.charYaw), 0, -Math.sin(walkState.charYaw));

        if (sportState.holding) {
          if (isB) {
            // Natural dribbling bounce beside right hand when moving, raised to chest when charging shot!
            const dribbleY = sportState.charging ? 1.52 : (0.18 + Math.abs(Math.sin(elapsed * 6.5)) * 0.78);
            ball.position.set(
              walkState.pos.x + rightChar.x * 0.42 + fwdChar.x * 0.35,
              walkState.pos.y + dribbleY,
              walkState.pos.z + rightChar.z * 0.42 + fwdChar.z * 0.35
            );
            ball.rotation.x += dt * 4;
          } else {
            // FIFA soft boot-dribble rolling naturally right ahead of feet!
            ball.position.set(
              walkState.pos.x + fwdChar.x * 0.72,
              walkState.pos.y + 0.17,
              walkState.pos.z + fwdChar.z * 0.72
            );
            const spd = Math.hypot(walkState.vel.x, walkState.vel.z);
            ball.rotation.x += spd * dt * 3.5;
          }

          // Auto-lock nearest hoop or goal & render glowing 3D parabolic trajectory assist!
          const near = findNearestTarget(sportState.mode, ball.position);
          sportState.targetPos.copy(near.pos);
          document.getElementById("sp-dist").textContent = near.dist.toFixed(1) + "m";
          targetHalo.position.set(near.pos.x, isB ? near.pos.y + 0.05 : 0.24, near.pos.z);
          targetHalo.visible = true;

          const gAcc = isB ? -15.5 : -14.5;
          const tPreview = isB ? Math.max(0.72, Math.min(1.38, near.dist * 0.082 + 0.42)) : Math.max(0.55, Math.min(1.45, near.dist * 0.036 + 0.25));
          const vPrev = computeBallisticVel(ball.position, near.pos, gAcc, tPreview);
          for (let i = 0; i < arcDots.length; i++) {
            const tt = ((i + 1) / (arcDots.length + 1)) * tPreview;
            arcDots[i].position.set(
              ball.position.x + vPrev.x * tt,
              ball.position.y + vPrev.y * tt + 0.5 * gAcc * tt * tt,
              ball.position.z + vPrev.z * tt
            );
            arcDots[i].visible = true;
          }

          // Oscillating NBA 2K / FIFA Power Timing Meter while holding F
          if (sportState.charging) {
            sportState.power += dt * 1.15 * sportState.powerDir;
            if (sportState.power >= 1.0) { sportState.power = 1.0; sportState.powerDir = -1; }
            if (sportState.power <= 0.0) { sportState.power = 0.0; sportState.powerDir = 1; }
            document.getElementById("sp-meter-fill").style.width = Math.round(sportState.power * 100) + "%";
          }
        } else if (sportState.flying) {
          arcDots.forEach((d) => { d.visible = false; });
          sportState.flightT += dt;
          const gAcc = isB ? -15.5 : -14.5;
          sportState.ballVel.y += gAcc * dt;
          ball.position.addScaledVector(sportState.ballVel, dt);
          ball.rotation.x += dt * 10; ball.rotation.z += dt * 6;

          // Floor bounce physics using dynamic surface height
          const minY = getGroundY(ball.position.x, ball.position.z, ball.position.y) + (isB ? 0.18 : 0.17);
          if (ball.position.y < minY) {
            ball.position.y = minY;
            if (Math.abs(sportState.ballVel.y) > 1.2) campusAudio.playBounce();
            sportState.ballVel.y = Math.abs(sportState.ballVel.y) * 0.58;
            sportState.ballVel.x *= 0.78; sportState.ballVel.z *= 0.78;
          }

          // Exact 3D Rim / Goal Scoring Detection!
          if (!sportState.scoredThisShot) {
            if (isB) {
              const dRim = Math.hypot(ball.position.x - sportState.targetPos.x, ball.position.z - sportState.targetPos.z);
              if (dRim < 0.75 && Math.abs(ball.position.y - sportState.targetPos.y) < 0.55 && sportState.ballVel.y < 0) {
                sportState.scoredThisShot = true;
                sportState.stats.bball.score += sportState.shotPts;
                sportState.stats.bball.streak++;
                campusAudio.playChime([587.33, 739.99, 880, 1174.66], 0.11);
                showSportToast(sportState.shotPts === 3 ? "🔥 空心三分球！+3" : "🏀 完美空心命中！+2", true);
                syncSportHud();
              }
            } else {
              const dGoal = Math.hypot(ball.position.x - sportState.targetPos.x, ball.position.z - sportState.targetPos.z);
              if (dGoal < 3.7 && ball.position.y < 2.65 && sportState.flightT > 0.22) {
                sportState.scoredThisShot = true;
                sportState.stats.fball.score++;
                sportState.stats.fball.streak++;
                campusAudio.playChime([523.25, 659.25, 783.99, 1046.5], 0.12);
                showSportToast("⚽ GOAL!! 精彩破门得分！", true);
                syncSportHud();
              }
            }
          }

          // End flight after ball settles or 2.8s -> ready to rebound or press R
          if (sportState.flightT > 2.8 || (sportState.flightT > 0.9 && sportState.ballVel.length() < 0.6)) {
            sportState.flying = false;
            if (!sportState.scoredThisShot) {
              sportState.stats[sportState.mode].streak = 0;
              showSportToast(isB ? "打铁偏出！跑过去捡球或按 R 召回" : "射门偏出！按 R 召回足球再踢", false);
              syncSportHud();
            } else {
              // Auto-return ball cleanly after a made basket/goal so player can keep shooting!
              setTimeout(() => { if (walkMode && sportState.mode) recallActiveBall(); }, 900);
            }
          }
        }
      }
    } else {
      targetHalo.visible = false;
      arcDots.forEach((d) => { d.visible = false; });
      document.getElementById("sport-hud").classList.add("hidden");
    }
    // --- UPDATE #14 RAIN AMBIENCE GAIN ---
    if (campusAudio.enabled && campusAudio.rainGain && campusAudio.ctx) {
      campusAudio.rainGain.gain.setTargetAtTime(weatherMode === "rain" ? 0.16 : 0.0, campusAudio.ctx.currentTime, 0.25);
    }

    // --- UPDATE #16 FLOATING 3D WISH LANTERNS & LABELS ---
    const vw = window.innerWidth, vh = window.innerHeight;
    wishLanterns.forEach((l) => {
      l.group.position.set(
        l.baseX + Math.sin(elapsed * 0.45 + l.ph) * 1.4,
        l.baseY + Math.sin(elapsed * 0.85 + l.ph) * 1.1,
        l.baseZ + Math.cos(elapsed * 0.38 + l.ph) * 1.4
      );
      l.group.rotation.y = elapsed * 0.4 + l.ph;
      projVec.copy(l.group.position).add(new THREE.Vector3(0, 0.9, 0)).project(camera);
      const dist = camera.position.distanceTo(l.group.position);
      if (projVec.z > 1.0 || dist > 260) {
        l.el.style.opacity = "0";
      } else {
        l.el.style.left = ((projVec.x * 0.5 + 0.5) * vw) + "px";
        l.el.style.top = ((-projVec.y * 0.5 + 0.5) * vh) + "px";
        l.el.style.opacity = dist < 130 ? "0.95" : "0.62";
      }
    });

    renderer.render(scene, camera);

    if (labelsVisible) {
      const w = window.innerWidth, h = window.innerHeight, placed = [];
      labelEls.forEach(({ lm, el }) => {
        projVec.copy(lm.labelPos).project(camera);
        if (projVec.z > 1.0) { el.style.opacity = "0"; return; }
        const sx = (projVec.x * 0.5 + 0.5) * w;
        let sy = (-projVec.y * 0.5 + 0.5) * h;
        for (let k = 0; k < placed.length; k++) {
          if (Math.abs(sx - placed[k].x) < 155 && Math.abs(sy - placed[k].y) < 25) sy = placed[k].y - 26;
        }
        placed.push({ x: sx, y: sy });
        const dist = camera.position.distanceTo(lm.labelPos);
        el.style.left = sx + "px"; el.style.top = sy + "px";
        el.style.opacity = (lm.id === focusedLmId || dist < 1750) ? "1" : "0.22";
      });
    }

    fpsFrames++; fpsTimer += dt;
    if (fpsTimer >= 0.6) { fpsEl.textContent = Math.round(fpsFrames / fpsTimer) + " FPS"; fpsFrames = 0; fpsTimer = 0; }
  }
  requestAnimationFrame(animate);
})();
</script>
</body>
</html>
"""


def main():
    with open(os.path.join(VENDOR_DIR, "three.min.js"), "r", encoding="utf-8") as f:
        three_js = f.read()
    with open(os.path.join(VENDOR_DIR, "OrbitControls.js"), "r", encoding="utf-8") as f:
        orbit_js = f.read()
    with open(os.path.join(VENDOR_DIR, "GLTFLoader.js"), "r", encoding="utf-8") as f:
        gltf_js = f.read()
    with open(GLB_PATH, "rb") as f:
        glb_b64 = base64.b64encode(f.read()).decode("ascii")
    with open(os.path.join(PROJECT_DIR, "web", "assets", "avatar_human.glb"), "rb") as f:
        avatar_b64 = base64.b64encode(f.read()).decode("ascii")
    with open(os.path.join(PROJECT_DIR, "web", "assets", "gdnst_sat_wide.jpg"), "rb") as f:
        sat_wide_b64 = base64.b64encode(f.read()).decode("ascii")
    with open(os.path.join(PROJECT_DIR, "web", "assets", "gdnst_sat_z18.jpg"), "rb") as f:
        sat_z18_b64 = base64.b64encode(f.read()).decode("ascii")

    html = (
        HTML_TEMPLATE
        .replace("__THREE_JS__", three_js)
        .replace("__ORBIT_CONTROLS_JS__", orbit_js)
        .replace("__GLTF_LOADER_JS__", gltf_js)
        .replace("__GLB_BASE64__", glb_b64)
        .replace("__AVATAR_GLB_B64__", avatar_b64)
        .replace("__SAT_WIDE_B64__", sat_wide_b64)
        .replace("__SAT_Z18_B64__", sat_z18_b64)
    )
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[Built Editorial Offline Campus HTML] {OUT_HTML} ({os.path.getsize(OUT_HTML) / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
