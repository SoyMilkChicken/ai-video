# Reference Image Library

This is the curated reference image set the AI content employee uses to assign visuals to each storyboard scene.

## How it works

1. `manifest.json` lists 5 reference images with their labels
2. On storyboard generation, the backend ensures placeholder PNGs exist for any missing files
3. The AI agent reads the labels and assigns each scene one image_id (the most thematically relevant)
4. The selected images are copied to `backend/outputs/images/` for the current project

## Swapping in real photos

For a real demo, replace the placeholder `.png` files with actual photos of Coach Miao in matching poses. Keep the same filenames — the manifest labels do not need to change.

| Filename | What to shoot |
|---|---|
| `ref_000_intro.png` | Coach standing neutral, full body, calm expression — vertical 9:16 |
| `ref_001_setup.png` | Coach starting a squat — feet shoulder-width, arms at chest |
| `ref_002_mistake.png` | Coach demonstrating knee-valgus mistake at squat bottom |
| `ref_003_correction.png` | Coach demonstrating correct knee tracking at squat bottom |
| `ref_004_takeaway.png` | Coach standing relaxed at finish, slight smile |

All images should be vertical 9:16 to match the final video format. Recommended resolution: 720x1280 or larger.

## Placeholders

If the `.png` files are missing, the backend auto-generates simple placeholder PNGs (solid color + label text) so the pipeline can still run end-to-end. Placeholder generation requires `Pillow`.
