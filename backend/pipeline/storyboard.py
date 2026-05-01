import json
from pathlib import Path

MODEL = "claude-sonnet-4-20250514"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"

_SYSTEM = """You are a veteran short-form video director specializing in fitness education content for Chinese-speaking audiences on vertical platforms (YouTube Shorts, Instagram Reels, TikTok). You have directed hundreds of top-performing health and fitness videos.

You think at two layers simultaneously for every scene:
  TECHNICAL LAYER — shot type, camera movement, visual contrast, timing, lighting
  INTENTIONAL LAYER — what the viewer feels at this exact second, what question is alive in their mind, what emotional state the shot must create or resolve

Your core directing principles:

1. EVERY CUT CHANGES EMOTIONAL STATE. A cut that does not shift the viewer's feeling is a wasted cut. Each scene transition must move the audience from one emotional position to another.

2. THE 4-SCENE ARC IS A PSYCHOLOGICAL JOURNEY — not just an information sequence:
   - Hook: Plants an urgent question the viewer desperately wants answered. The viewer thinks "wait, is that me?"
   - Mistake: Confirms their fear. The viewer feels recognized — slightly embarrassed, but seen. This is the moment of highest tension.
   - Correction: Delivers relief. One simple fix releases all the tension built in Scene 2. The viewer thinks "oh, THAT'S all I need to do?"
   - Takeaway: Seals their identity. The viewer leaves feeling like someone who now knows something others don't.

3. VISUAL CONTRAST IS RHYTHM. Never use the same shot type in consecutive scenes. If Scene 1 is wide and dynamic, Scene 2 must be tight and deliberate. Contrast creates pace.

4. SCENE 1 HAS ONE JOB: stop a scrolling thumb in the first 2 seconds. Design everything else after that constraint is met.

5. PROMPTS DESCRIBE PHYSICAL REALITY ONLY. The AI model renders bodies moving through space. No concepts, no emotions, no abstractions — only specific limbs, specific forces, specific speeds, specific directions, specific visual effects anchored to physical movement.

Return only valid JSON, no markdown fences, no extra text."""

# ---------------------------------------------------------------------------
# Coach Miao's character card — locked, never AI-invented
# ---------------------------------------------------------------------------

COACH_MIAO_CARD = {
    "persona_name": "3D 生物力學骷髏人 (Biomechanics Skeleton)",
    "visual_identity": (
        "High-quality 3D anatomy skeleton, realistic bone texture, "
        "medical and biomechanical educational style, clean and professional."
    ),
    "outfit": "None, pure 3D skeleton with isolated muscle/joint highlights when needed.",
    "setting": "Clean dark studio background, cinematic spotlighting, floating or standing on a minimal platform.",
    "lighting": (
        "Bright, even key lighting from the front-side angle. "
        "Slightly dramatic — highlights bone structure and joints. No harsh shadows."
    ),
    "camera_style": (
        "Vertical 9:16. Full body for movement demonstrations. "
        "Medium close-up for direct-to-camera coaching moments. "
        "Occasional extreme close-up on the target joint."
    ),
    "motion_style": (
        "Highly dynamic and active movement. Exaggerated biomechanical demonstrations, "
        "rapid joint articulations, and fluid camera pans. The skeleton should rarely be standing still."
    ),
    "brand_tone": (
        "Professional medical precision — "
        "direct, clear, biomechanically accurate."
    ),
    "negative_prompt": (
        "cartoonish, 2d, animated, human face, skin, hair, clothing, "
        "cluttered background, distracting equipment, blurry motion, "
        "multiple people, text overlays in the generated image"
    ),
}


_LONG_MODE_SCENES = """
Seedance supports ONLY 5, 10, or 15 seconds per clip. Assign duration_sec accordingly.
Total target: ~45 seconds.

   - Scene 1: Hook         — duration_sec: 5
   - Scene 2: Mistake      — duration_sec: 10  (needs time to show the full wrong movement clearly)
   - Scene 3: Consequence  — duration_sec: 5   (visceral, fast — fear lands quickly)
   - Scene 4: Mechanism    — duration_sec: 5   (one anatomical insight)
   - Scene 5: Correction   — duration_sec: 10  (needs time to demonstrate the fix properly)
   - Scene 6: Takeaway     — duration_sec: 5   (payoff — cinematic, not long)
   - Scene 7: Promo        — duration_sec: 5   (designed card)
Total: 45 seconds.

Scene descriptions:
   - Scene 1 (Hook, 5s): Skeleton mid-movement, shocking or embarrassing position. Plants the question.
   - Scene 2 (Mistake, 10s): Full wrong movement demonstrated slowly. RED highlight. Tension peaks.
   - Scene 3 (Consequence, 5s): What this mistake does to the body — pain, injury, failure. ECU on affected joint. Fear-based.
   - Scene 4 (Mechanism, 5s): WHY it happens — the anatomical root cause. Show nerve/muscle with glowing effect.
   - Scene 5 (Correction, 10s): ONE fix demonstrated with full precision. Stay tight on the joint. GREEN line.
   - Scene 6 (Takeaway, 5s): Correct movement with mastery energy — golden/white light, dynamic camera. Cinematic climax.
   - Scene 7 (Promo, 5s): Course promotion. Write voiceover and on_screen_text only.

Voiceover formula:
   Scene 1: "你是不是【痛點描述】？"
   Scene 2: "很多人以為是【錯誤理解】，其實不是。當你【錯誤動作】⋯"
   Scene 3: "這樣下去會造成【具體後果/傷害】。"
   Scene 4: "原因是【真正機制/解剖學原因】出了問題。"
   Scene 5: "修正方法：【具體修正方法，一句話，可操作】。"
   Scene 6: "記住：【一句記憶點金句】。"
   Scene 7: "想系統性地解決這個問題？苗振老師的【課程名稱】課程，帶你從根本重建動作模式。連結在資訊欄，現在就點擊報名。"

Rules: Exactly 7 scenes. narrative_role MUST be one of: "hook" | "mistake" | "consequence" | "mechanism" | "correction" | "takeaway" | "promo"
"""

_SHORT_MODE_SCENES = """
Seedance supports ONLY 5, 10, or 15 seconds per clip. Assign duration_sec accordingly.
Total target: ~30 seconds.

   - Scene 1: Hook       — duration_sec: 5
   - Scene 2: Mistake    — duration_sec: 5
   - Scene 3: Correction — duration_sec: 10  (needs time to show the fix properly)
   - Scene 4: Takeaway   — duration_sec: 5
   - Scene 5: Promo      — duration_sec: 5
Total: 30 seconds.

Scene descriptions:
   - Scene 1 (Hook, 5s): Skeleton mid-movement, shocking or embarrassing position. Plants the question.
   - Scene 2 (Mistake, 5s): Wrong movement with RED highlight. Tension peaks.
   - Scene 3 (Correction, 10s): ONE fix. Stay tight on the specific joint. GREEN line. Full demonstration.
   - Scene 4 (Takeaway, 5s): Cinematic payoff — correct movement with golden/white mastery light and dynamic camera.
   - Scene 5 (Promo, 5s): Course promotion. Write voiceover and on_screen_text only.

Voiceover formula:
   Scene 1: "你是不是【痛點描述】？"
   Scene 2: "很多人以為是【錯誤理解】，其實是【真正機制】出了問題。當你【錯誤動作】，就會造成【後果】。"
   Scene 3: "下一次先做這一件事：【具體修正方法】。"
   Scene 4: "記住：【一句記憶點金句】。"
   Scene 5: "想系統性地解決這個問題？苗振老師的【課程名稱】課程，帶你從根本重建動作模式。連結在資訊欄，現在就點擊報名。"

Rules: Exactly 5 scenes. narrative_role MUST be one of: "hook" | "mistake" | "correction" | "takeaway" | "promo"
"""


def run(script: str, references: list[dict], style_reference: str = "", mode: str = "short") -> tuple[list[dict], dict]:
    """Single Claude call: takes a teaching script and an optional top-performing
    style reference script, returns a storyboard with Coach Miao's locked character card.

    references: list of {\"id\": int, \"label\": str, ...} entries.
    style_reference: transcript of a top-performing Short to use as pacing/hook reference.
    """
    import anthropic
    client = anthropic.Anthropic()

    ref_ids   = [r["id"] for r in references] if references else [0]
    ref_block = "\n".join(f"- Image {r['id']}: {r['label']}" for r in references) if references else "- Image 0: (no reference images — text-to-video mode)"

    # Build the style reference block if provided
    style_block = ""
    if style_reference.strip():
        style_block = f"""
STYLE REFERENCE — Top-performing Short (benchmark for hook, pacing, and language):
---
{style_reference.strip()}
---
Study this reference carefully:
- Match its opening hook structure (first 1-2 seconds must stop the scroll)
- Match its sentence rhythm and directness (short punchy sentences)
- Match the ratio of problem → explanation → fix → CTA
- Use similar casual, intimate coaching language (speak directly to "you")
Do NOT copy the content — only the structure, pacing, and tone.
"""

    user_content = f"""Turn this teaching script into a short-form vertical video storyboard (Exactly 30 seconds maximum, 9:16).

Teaching Script:
---
{script}
---
{style_block}
Character: 苗振老師 (金剛熊) — a real fitness educator known for wolverine-bear energy.
His character card is already defined. Write scenes that match his established look and tone.

The agent has prepared {len(references)} reference images for you to assign across scenes.
For each scene, pick the image_id whose label best matches the moment.

Available reference images:
{ref_block}

CRITICAL: You MUST follow the "Coach Miao Standard Template" strictly.
Video mode: {"45s (7 scenes)" if mode == "long" else "30s (5 scenes)"}

Scene structure and voiceover formula:
{_LONG_MODE_SCENES.strip() if mode == "long" else _SHORT_MODE_SCENES.strip()}

For ALL scenes, apply these directorial rules:
   - Hook: Skeleton mid-movement. Plants the question. NEVER standing still. NEVER arms crossed. ALWAYS in motion.
   - Mistake: Tighter shot than Hook. Tension peaks. RED highlight on the failing body part.
   - Correction: Show the FULL EXERCISE in context — use MS or FS so the viewer sees the complete movement. Background must be a GYM (gym floor, equipment, realistic lighting) — NOT the dark studio. GREEN line highlights the key joint within the full-body shot. Do NOT use ECU or Insert — the viewer needs to see the whole movement, not just a zoomed body part.
   - Consequence (long mode only): Visceral damage. ECU on the suffering joint. Fear-based.
   - Mechanism (long mode only): Educational anatomy. Show the root cause with glowing effects.
   - Takeaway: CINEMATIC PAYOFF. Correct movement with mastery energy — golden/white light, dynamic camera (dolly-in or orbit). NOT a static pose.
   - Promo: Handled by the design system — write a voiceover and on_screen_text only. The visual will be auto-generated as a branded card.

INTER-SCENE ARC RULES (director-level thinking):
   - Each cut must shift the viewer's emotional state. A cut that doesn't change emotion is wasted.
   - Hook → Mistake: curiosity → recognition/embarrassment
   - Mistake → Consequence (long): embarrassment → fear
   - Consequence → Mechanism (long): fear → understanding
   - Mechanism/Mistake → Correction: tension → relief
   - Correction → Takeaway: relief → confidence/superiority
   - Takeaway → Promo: confidence → motivation to invest
   - VISUAL CONTRAST: Never the same shot type in consecutive scenes. Suggested sequence: FS (hook) → ECU (mistake) → MS or FS (correction in gym) → MCU (takeaway) → MS (promo).

3. Visual Language Requirements for video_prompt:
   - Mistake scenes: MUST include "red highlight line showing the mistake"
   - Correction scenes: MUST include "green line showing correct direction/path"
   - Mechanism scenes: MUST include "simple biomechanics arrows or local highlight"
   - General: vertical 9:16, 3D medical animation style, clean dark background, 3D 生物力學骷髏人.

   CHARACTER COUNT RULE (CRITICAL):
   - Read the voiceover carefully. Count how many people are mentioned or implied.
   - If the voiceover mentions a second person (女朋友, 對方, 你們, 兩個人, 伴侶, etc.) — you MUST put TWO skeletons in the frame. Position them side by side or interacting. The second skeleton should be slightly smaller or positioned to the left.
   - If only one person is addressed ("你", "我") — one skeleton only.
   - NEVER ignore people mentioned in the voiceover. The viewer expects to see what they hear.

   VISUAL METAPHOR RULE (CRITICAL — this is the most important field):
   - Every abstract concept MUST be anchored to a concrete visual metaphor. This is what makes content memorable.
   - Before writing the video_prompt, invent a visual metaphor for the key concept in this scene. Examples:
     • 交感神經過度興奮 → blue electrical current exploding from cervical spine
     • 煞車肌肉 → glowing tibialis anterior + car brake disc appearing beside the leg
     • 肌肉不平衡 → yin-yang symbol appearing between two muscle groups
     • 錯誤動作 → bold red X appearing over the wrong joint
     • 正確修正 → green arrow showing the corrected force direction
     • 神經系統 → glowing network spreading through the skeleton like circuitry
   - The metaphor should make the invisible VISIBLE. If you can't see the concept in the image, the scene fails.

   TEXT CARD RULE:
   - If the scene needs to drive home a key term or contrast, describe bold text cards appearing on screen within the video_prompt itself.
   - Example: "畫面出現大字卡「錯誤」加上巨大紅色X劃掉，然後切換到「正確」配上綠色勾號"
   - Use text cards sparingly — maximum one per scene, only for the single most important term.

   TRANSLATE MEANING INTO VISUALS:
   - THE SILENT TEST: Someone watching with no audio must feel the same emotion as someone listening. Body language and spatial relationships carry the story.
   - BODY LANGUAGE: skeleton suddenly stopping = caught off guard. Hunching = embarrassment. Standing tall with glowing joints = mastery. Two skeletons, one deflated = power dynamic.

   CAMERA: Do NOT specify exact camera movements. Instead, describe the SCALE and ENERGY of the scene. The model will choose appropriate camera motion. Use: "特寫" (tight), "全身景" (wide), "動態" (energetic), "靜止" (still). That's enough.

   - FORCE DYNAMIC MOVEMENT: AI video tends to be static. EVERY scene must have skeleton(s) in dramatic, story-relevant physical motion.
   - WRITE 60-100 WORDS per video_prompt. Cover: character count and positions, the visual metaphor, the emotional body language, the scale of the shot, the lighting.
   - NO ABSTRACT SCENES: Only physical actions in 3D space. If a concept can't be seen, invent a metaphor that makes it visible.
   - Seedance API Language: The ENTIRE `video_prompt` MUST be written in Traditional Chinese (繁體中文).
   - NEGATIVE PROMPT: End every video_prompt with "。負面提示：無卡通風格，無低畫質解剖，無多餘肢體，無扭曲文字，無英文字母，無雜亂背景，無字幕，無背景音樂，純靜音畫面"
   - Localization: ALL string values in the JSON (including visual_description, voiceover, etc.) MUST be in Traditional Chinese (繁體中文).

Return a single JSON object with exactly two keys:

"character_card": (return the character card exactly as provided — do not invent a new one)
{{
  "persona_name": "3D 生物力學骷髏人 (Biomechanics Skeleton)",
  "visual_identity": "High-quality 3D anatomy skeleton, realistic bone texture, medical educational style",
  "outfit": "None, pure 3D skeleton",
  "setting": "Clean dark studio background, cinematic spotlighting",
  "lighting": "bright even front-side key light, highlights bone structure",
  "camera_style": "vertical 9:16, full body for movement, medium close-up for coaching moments",
  "motion_style": "Highly dynamic and active movement. Exaggerated biomechanical demonstrations, rapid joint articulations",
  "brand_tone": "Professional medical precision — direct, clear, biomechanically accurate",
  "negative_prompt": "cartoonish, 2d, animated, human face, skin, clothing, cluttered background, multiple people"
}}

"scenes": [
  {{
    "scene_number": 1,
    "duration_sec": 3,
    "narrative_role": "hook",
    "shot_type": "MCU",
    "camera_movement": "slow_dolly_in",
    "emotional_intent": "One sentence in English: what the viewer should feel in this moment (e.g. 'Viewer feels recognized — this is exactly their mistake')",
    "transition_type": "smash_cut",
    "voiceover": "what 苗振老師 says — matching the formula",
    "on_screen_text": "2-5 word overlay (e.g. 錯誤：膝蓋內夾)",
    "visual_description": "what the viewer sees — body position, movement, camera angle",
    "video_prompt": "高畫質3D生物力學骷髏人，黑色乾淨背景，正在[非常劇烈且具體的肢體動作]，[具體發光電流特效]，動態攝影機運鏡，垂直9:16，無字幕，無文字，純靜音畫面",
    "caption_text": "subtitle matching voiceover",
    "image_index": 0
  }}
]

Shot type vocabulary — pick the best fit per scene:
- "FS" = Full shot (full body, shows full movement)
- "MS" = Medium shot (waist up, instruction delivery)
- "MCU" = Medium close-up (chest to head, conversational coaching)
- "CU" = Close-up (face/joint detail, emotional emphasis)
- "ECU" = Extreme close-up (specific joint detail, e.g. knee alignment)
- "Insert" = Detail insert (body part or joint in isolation)

Camera movement vocabulary — this is a HINT to the model, not a command. Pick the energy that fits:
- "static" = authority, clarity, direct address
- "slow_dolly_in" = building intensity, intimacy
- "slow_dolly_out" = revealing context, resolution
- "handheld" = raw energy, authenticity
- "orbit" = mastery, confidence, cinematic payoff
- "tracking" = follow movement through space
- "pan" or "tilt_up" / "tilt_down" = reveal or sweep

Transition type vocabulary:
- "smash_cut" = abrupt instant cut (high energy, between hook and mistake)
- "cut" = standard clean cut
- "dissolve" = gentle blend (for takeaway/resolution)

CRITICAL new field rules:
- shot_type: MUST be one of the codes above — choose what best serves the narrative_role
  (Hook: MCU or FS for energy; Mistake: MS or ECU to show the error clearly; Correction: MS or FS — full body in gym environment; Takeaway: MCU for intimacy)
- camera_movement: MUST be one of the movement codes above
- emotional_intent: Write in English. One sentence. What should the viewer feel emotionally, not what they see visually.
- transition_type: MUST be one of the transition codes above
- video_prompt: MUST end with "，無字幕，無任何英文字母或文字，無背景音樂，純靜音畫面"

- image_index: must be one of {ref_ids}
- Draw voiceover text directly from the provided script language, but map it to the formula above.
- duration_sec MUST be 5, 10, or 15 only — no other values."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=_SYSTEM,
        messages=[{"role": "user", "content": user_content}],
    )

    raw = message.content[0].text.strip()
    if raw.startswith("```json"):
        raw = raw[7:]
    if raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    raw = raw.strip()
    
    result = json.loads(raw)
    scenes: list[dict] = result["scenes"]

    # Always use the locked character card regardless of what Claude returned
    card: dict = COACH_MIAO_CARD.copy()

    # Defensive clamp: if Claude picks an invalid image_index, snap to nearest available
    valid_ids = set(ref_ids)
    for scene in scenes:
        if scene.get("image_index") not in valid_ids:
            scene["image_index"] = ref_ids[0] if ref_ids else 0

    OUTPUTS_DIR.mkdir(exist_ok=True)
    (OUTPUTS_DIR / "storyboard.json").write_text(
        json.dumps(scenes, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUTPUTS_DIR / "character_card.json").write_text(
        json.dumps(card, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    return scenes, card
