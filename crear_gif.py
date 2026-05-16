from PIL import Image
import imageio.v3 as iio
from pathlib import Path

video = Path("visualizacion/render/video_contenedor_animado.mp4")
gif = Path("visualizacion/render/video_contenedor_animado.gif")

frames = []
step = 3
max_width = 960

for i, frame in enumerate(iio.imiter(video, plugin="FFMPEG")):
    if i % step == 0:
        img = Image.fromarray(frame)
        w, h = img.size

        if w > max_width:
            new_h = int(h * max_width / w)
            img = img.resize((max_width, new_h))

        frames.append(img)

if not frames:
    raise RuntimeError("No se pudieron extraer frames del video.")

frames[0].save(
    gif,
    save_all=True,
    append_images=frames[1:],
    duration=100,
    loop=0,
    optimize=True
)

print(f"GIF creado correctamente: {gif}")
print(f"Frames usados: {len(frames)}")