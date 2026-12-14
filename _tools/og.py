"""draws assets/img/og.png, the 1200x630 card that shows when someone shares a link.
run from the repo root:  python3 _tools/og.py
needs:  pip3 install pillow fonttools brotli"""
import io, os, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

@lru_cache(None)
def _ttf(name):
    t = TTFont(os.path.join("assets/fonts", name.replace(".ttf", ".woff2"))); t.flavor = None
    b = io.BytesIO(); t.save(b); return b.getvalue()
def font(name, size): return ImageFont.truetype(io.BytesIO(_ttf(name)), size)

M = dict(crust="#11111b", base="#1e1e2e", surface0="#313244", surface1="#45475a", overlay0="#6c7086",
         text="#cdd6f4", sub="#a6adc8", mauve="#cba6f7", blue="#89b4fa", green="#a6e3a1", pink="#f5c2e7",
         red="#f38ba8", yellow="#f9e2af", teal="#94e2d5", lav="#b4befe")

def card(cfg, avatar, out):
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), M["crust"])
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for _ in range(140):
        x, y = rnd.randrange(W), rnd.randrange(H)
        c = rnd.choice(["#45475a", "#585b70", "#6c7086"])
        d.point((x, y), fill=c)
    # window
    x0, y0, x1, y1 = 46, 41, 1154, 589
    d.rounded_rectangle((x0, y0, x1, y1), 16, fill=M["base"], outline=M["mauve"], width=3)
    d.line((x0 + 3, 95, x1 - 3, 95), fill=M["surface0"], width=2)
    b, r = font(cfg.get("bold", "iosevka-700-normal.ttf"), 22), font(cfg.get("mono", "iosevka-400-normal.ttf"), 22)
    d.text((71, 57), cfg["bar_l"][0], font=b, fill=M["mauve"])
    d.text((71 + d.textlength(cfg["bar_l"][0] + " ", font=b), 57), cfg["bar_l"][1], font=r, fill=M["sub"])
    d.text((x1 - 25 - d.textlength(cfg["bar_r"], font=r), 57), cfg["bar_r"], font=r, fill=M["sub"])
    mono = font("iosevka-400-normal.ttf", 26)
    if cfg.get("prompt"):
        d.text((84, 124), "~ ", font=mono, fill=M["blue"])
        d.text((84 + d.textlength("~ ", font=mono), 124), "> ", font=mono, fill=M["green"])
        d.text((84 + d.textlength("~ > ", font=mono), 124), cfg["prompt"], font=mono, fill=M["text"])
    # avatar
    av = Image.open(avatar).convert("RGB")
    s = min(av.size); av = av.crop(((av.width - s) // 2, (av.height - s) // 2, (av.width + s) // 2, (av.height + s) // 2)).resize((280, 280), Image.LANCZOS)
    mask = Image.new("L", (280, 280), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 279, 279), 18, fill=255)
    im.paste(av, (84, 176), mask)
    tx = 408
    h1 = font(cfg.get("h1_font", "iosevka-700-normal.ttf"), cfg.get("h1_size", 54))
    d.text((tx, 186), cfg["h1"], font=h1, fill=M["mauve"])
    sub = font(cfg.get("sub_font", "iosevka-400-normal.ttf"), cfg.get("sub_size", 28))
    d.text((tx, 262), cfg["sub"], font=sub, fill=M["sub"])
    d.line((tx, 321, tx + 240, 321), fill=M["overlay0"], width=2)
    fb, fr = font("iosevka-700-normal.ttf", 26), font("iosevka-400-normal.ttf", 26)
    y = 356
    for k, v in cfg["facts"]:
        d.text((tx, y), k, font=fb, fill=M["mauve"])
        d.text((tx + 126, y), v, font=fr, fill=M["blue"] if cfg.get("facts_blue", True) and k == cfg["facts"][0][0] else M["text"])
        y += 42
    if cfg.get("swatches", True):
        for i, c in enumerate(["#45475a", "#f38ba8", "#a6e3a1", "#f9e2af", "#89b4fa", "#f5c2e7", "#94e2d5", "#bac2de"]):
            d.rectangle((tx + i * 34, y + 14, tx + i * 34 + 33, y + 34), fill=c)
    ft = font("iosevka-700-normal.ttf", 28)
    d.text((x1 - 34 - d.textlength(cfg["foot"], font=ft), 534), cfg["foot"], font=ft, fill=M["blue"])
    im.save(out, optimize=True)

CFG = dict(bar_l=("kitty", "~"), bar_r="zsh", prompt="fastfetch", h1="localhost@3hz",
           sub="kestrel / 3hz. linux and hpc support tech.",
           facts=[("shipped", "knox launcher · upright alarm"), ("work", "level II support, linux and hpc")], foot="3hz.dev")
AVATAR = "assets/img/avatar-640.webp"

if __name__ == "__main__":
    card(CFG, AVATAR, "assets/img/og.png")
