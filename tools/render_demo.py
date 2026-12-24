"""Render an illustrative, silent GIF of the model switch and Telegram route."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "assets" / "hybrid-agent-demo.gif"
OUT.parent.mkdir(exist_ok=True)
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"
TITLE = ImageFont.truetype(FONT, 32)
BODY = ImageFont.truetype(FONT, 22)
SMALL = ImageFont.truetype(FONT, 17)
CODE = ImageFont.truetype(MONO, 20)

scenes = [
    ("Start local inference", "$ ./scripts/serve-local.sh", "Ornith-9B on Metal", "Local model", "Awaiting message", "local"),
    ("Point Hermes to local", "$ ./scripts/use-local.sh", "Hermes -> 127.0.0.1:8080", "Local model", "Message sent to Hermes", "local"),
    ("Ask through Telegram", "", "GBrain retrieves vault notes", "Local model", "Route: Telegram -> Hermes -> local", "local"),
    ("Switch to OpenRouter", "$ ./scripts/use-cloud.sh", "Hermes -> OpenRouter", "OpenRouter", "Same Telegram conversation", "cloud"),
    ("Continue the conversation", "", "Same memory and sandbox", "OpenRouter", "Route: Telegram -> Hermes -> cloud", "cloud"),
]


def frame(scene):
    heading, command, detail, destination, phone_text, mode = scene
    im = Image.new("RGB", (1120, 600), "#f7f9fc")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 1100, 580), radius=26, fill="white", outline="#d7e0ec", width=2)
    d.text((52, 40), "HYBRID AI AGENT", font=TITLE, fill="#17365b")
    d.text((52, 85), "Illustrative workflow • no live chat data", font=SMALL, fill="#61758e")
    d.rounded_rectangle((52, 140, 666, 491), radius=20, fill="#152235")
    d.text((76, 165), "Mac terminal", font=SMALL, fill="#a8c0de")
    d.text((76, 204), heading, font=TITLE, fill="white")
    if command:
        d.rounded_rectangle((72, 265, 645, 322), radius=8, fill="#223953")
        d.text((88, 282), command, font=CODE, fill="#9de7c0")
    d.text((76, 367), detail, font=BODY, fill="#d9e4f2")
    d.rounded_rectangle((76, 422, 275, 465), radius=14,
                        fill="#288c70" if mode == "local" else "#344963")
    d.text((95, 430), "Local model", font=BODY, fill="white")
    d.rounded_rectangle((305, 422, 502, 465), radius=14,
                        fill="#457cbb" if mode == "cloud" else "#344963")
    d.text((321, 430), "OpenRouter", font=BODY, fill="white")
    d.rounded_rectangle((720, 140, 1058, 510), radius=30, fill="#e8f1fb", outline="#9ab5d3", width=3)
    d.rounded_rectangle((753, 159, 1027, 205), radius=12, fill="#4389c7")
    d.text((776, 170), "Telegram", font=BODY, fill="white")
    d.rounded_rectangle((743, 254, 1026, 345), radius=18, fill="white")
    d.text((760, 269), "Message to Hermes", font=BODY, fill="#17365b")
    d.rounded_rectangle((743, 365, 1026, 457), radius=18, fill="#cce9dc")
    # Wrap the path at the arrows so the label fits within the phone.
    path = phone_text.replace(" -> ", "\n") if len(phone_text) > 27 else phone_text
    d.multiline_text((760, 379), path, font=SMALL, fill="#1e5344", spacing=3)
    d.text((52, 531), f"Model selected: {destination}    •    Memory: GBrain    •    Tools: Docker sandbox",
           font=SMALL, fill="#415874")
    return im


frames = [frame(s).convert("P", palette=Image.Palette.ADAPTIVE, colors=96) for s in scenes]
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=[1500] * len(frames),
               loop=0, optimize=True, disposal=2)
print(OUT)
