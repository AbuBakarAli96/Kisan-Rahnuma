# Kisan Rahnuma — Original 3D animated farm

The scene consists of editable Blender meshes, material colors, orthographic camera and keyframed roots/head/arm. There are 60 rendered frames at 15 fps for a four-second loop. It is a stylized original farm diorama, not a stock photo or a video of a real farm. The wheat and rice leaves and cotton bolls sway while the farmer moves his magnifying glass. There is no soundtrack.

Open Kisan_Rahnuma_Farm.blend in Blender 4.3+ and press Space to preview the animation. The browser does not need Blender, since it uses the rendered MP4.

To rebuild from the procedural scene Python source:

1. Run `blender -b --python create_farm_scene.py -- ./farm-output`.
2. Run `blender -b ./farm-output/Kisan_Rahnuma_Farm.blend -o ./farm-output/farm_ -a`.
3. Use FFmpeg to package the frames: `ffmpeg -framerate 15 -i farm-output/farm_%04d.png -frames:v 60 -vf crop=960:280:0:65,format=yuv420p -c:v libx264 -crf 23 -movflags +faststart -an farm-loop.mp4`.
4. Use `ffmpeg -i farm-output/preview.png -vf crop=960:280:0:65 -q:v 3 farm-poster.jpg`.
5. Copy those two outputs into `frontend/src/assets/animation/` and rebuild the React frontend.

The Blender files are supplied for editing and demonstration, not necessary at runtime.
