"""Finale content for Dec 2: Chrome Hearts Reel, Her Chrome Hearts carousel, Watch post.
Run: python3 marketing/instagram/finale/make_finale.py
"""
import os, sys, subprocess, math, wave, struct, random
import numpy as np
from PIL import Image, ImageDraw, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "daily"))
import render as R  # noqa: E402

IMG = R.IMG
OUT = HERE
CREAM, TAN, MUTED, INK = R.CREAM, R.TAN, R.MUTED, R.INK
PANEL = (243, 240, 234)


def product(slug, w, h, fill=0.86):
    ph = Image.open(f"{IMG}/{slug}.jpg").convert("RGB")
    corner = ph.getpixel((3, 3))
    diff = ImageChops.difference(ph, Image.new("RGB", ph.size, corner)).convert("L").point(lambda v: 255 if v > 28 else 0)
    bb = diff.getbbox()
    if bb:
        m = 10
        ph = ph.crop((max(0, bb[0]-m), max(0, bb[1]-m), min(ph.width, bb[2]+m), min(ph.height, bb[3]+m)))
    base = Image.new("RGB", (w, h), corner)
    r = min(w / ph.width, h / ph.height) * fill
    p = ph.resize((int(ph.width * r), int(ph.height * r)), Image.LANCZOS)
    base.paste(p, ((w - p.width) // 2, (h - p.height) // 2))
    return base


def grain(im, amt=10, seed=None):
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(np.int16)
    n = rng.integers(-amt, amt + 1, size=a.shape[:2], dtype=np.int16)[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- REEL
REEL = [
    ("Horseshoe Hoodie", "chrome-hearts-horseshoe-hoodie", 60, 1400),
    ("Cross Patch Jeans", "chrome-hearts-cross-patch-jeans", 95, 3200),
    ("Paper Chain Necklace", "chrome-hearts-paper-chain-necklace", 80, 2600),
    ("Cemetery Cross Belt", "chrome-hearts-cemetery-cross-belt", 75, 2200),
    ("Spacer Ring Stack", "chrome-hearts-spacer-0", 60, 1500),
    ("Baby Fat Cross Pendant", "chrome-hearts-baby-fat-cross-pendant", 50, 1300),
]
FPS, W, H = 30, 1080, 1920
BEAT = 60 / 100  # 100 bpm


def reel_frames():
    """Yield (frame, flash) for the whole reel minus the end card."""
    # intro 2 beats*2 = 2.4s, each piece 3 beats = 1.8s, outro 4 beats = 2.4s
    intro_n = int(BEAT * 4 * FPS)
    piece_n = int(BEAT * 3 * FPS)
    outro_n = int(BEAT * 5 * FPS)
    cuts = []

    # intro
    base = R.bg(W, H)
    for f in range(intro_n):
        t = f / intro_n
        im = base.copy(); d = ImageDraw.Draw(im)
        R.wordmark(im, W // 2, 300, 1.5, center=True)
        a = min(1, t * 3)
        col = tuple(int(c * a + 20 * (1 - a)) for c in TAN)
        R.tracked(d, (W // 2, 760), "THE CHROME HEARTS EDIT", R.font(R.SANS_M, 30), col, 9, anchor="m")
        if t > 0.25:
            b = min(1, (t - 0.25) * 3)
            cc = tuple(int(c * b + 20 * (1 - b)) for c in CREAM)
            ft = R.font(R.SERIF_I, 112, 400)
            d.text((W // 2, 900), "Sterling silver.", font=ft, fill=cc, anchor="mt")
            if t > 0.5:
                d.text((W // 2, 1040), "Borrowed.", font=ft, fill=cc, anchor="mt")
        if t > 0.7:
            d.text((W // 2, 1260), "6 pieces  ·  $12,200 retail", font=R.font(R.SANS_L, 34), fill=MUTED, anchor="mt")
        yield im, 0

    # pieces
    for i, (name, slug, rent, retail) in enumerate(REEL):
        big = product(slug, 1280, 1400, fill=0.82)
        for f in range(piece_n):
            t = f / piece_n
            im = R.bg(W, H); d = ImageDraw.Draw(im)
            z = 1.0 + 0.10 * t  # slow push-in
            pw, ph = int(1080 * z), int(1180 * z)
            crop = big.resize((int(big.width * z * 0.86), int(big.height * z * 0.86)), Image.BILINEAR)
            cx, cy = crop.width // 2, crop.height // 2
            crop = crop.crop((cx - 540, cy - 590, cx + 540, cy + 590))
            im.paste(crop, (0, 170))
            R.wordmark(im, 64, 64, 0.9)
            R.tracked(d, (1016, 84), f"{i+1:02d} / 06", R.font(R.SANS_M, 24), TAN, 6, anchor="r")
            # text slides up
            k = min(1, t * 4); off = int((1 - k) ** 2 * 60)
            R.fit_label(d, (72, 1405 + off), "CHROME HEARTS", 26, 900)
            d.text((70, 1455 + off), name, font=R.font(R.SERIF_I, 84 if len(name) < 20 else 72, 400), fill=CREAM)
            if t > 0.25:
                R.price_line(d, 72, 1610, rent, retail, 76)
            pct = round(100 - rent / retail * 100)
            if t > 0.4:
                R.tracked(d, (72, 1740), f"{pct}% LESS THAN BUYING", R.font(R.SANS_M, 24), TAN, 6)
            yield im, (1.0 if f == 0 else 0)

    # outro: the math
    tot_r = sum(p[3] for p in REEL); tot_n = sum(p[2] for p in REEL)
    for f in range(outro_n):
        t = f / outro_n
        im = R.bg(W, H); d = ImageDraw.Draw(im)
        R.tracked(d, (W // 2, 420), "THE WHOLE EDIT", R.font(R.SANS_M, 30), TAN, 9, anchor="m")
        fr = R.font(R.SANS_L, 60)
        txt = f"Retail ${tot_r:,}"
        d.text((W // 2, 560), txt, font=fr, fill=MUTED, anchor="mt")
        wtxt = d.textlength(txt, font=fr)
        d.line([(W // 2 - wtxt / 2, 597), (W // 2 + wtxt / 2, 597)], fill=MUTED, width=3)
        # counting number
        k = min(1, t * 2.2); k = 1 - (1 - k) ** 3
        val = int(tot_r - (tot_r - tot_n) * k)
        d.text((W // 2, 700), f"${val:,}", font=R.font(R.SERIF_I, 230, 400), fill=CREAM, anchor="mt")
        if t > 0.45:
            d.text((W // 2, 1000), "to rent all six for 4 days", font=R.font(R.SANS_L, 44), fill=CREAM, anchor="mt")
        if t > 0.6:
            R.button(d, W // 2, 1180, "RESERVE FREE · LINK IN BIO", 28, anchor="m", pad=(40, 28))
            d.text((W // 2, 1330), "Early reservations get 20% off", font=R.font(R.SANS_L, 34), fill=TAN, anchor="mt")
        yield im, (1.0 if f == 0 else 0)


def make_audio(path, seconds):
    sr = 44100; n = int(sr * seconds)
    out = np.zeros(n)
    rng = np.random.default_rng(7)
    beat = BEAT
    tt = np.arange(int(sr * 0.5)) / sr
    kick = np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 7)
    hat_t = np.arange(int(sr * 0.06)) / sr
    hat = rng.standard_normal(len(hat_t)) * np.exp(-hat_t * 70) * 0.18
    snap_t = np.arange(int(sr * 0.18)) / sr
    snap = rng.standard_normal(len(snap_t)) * np.exp(-snap_t * 28) * 0.35
    # low drone pad (minor chord) for mood
    T = np.arange(n) / sr
    pad = sum(np.sin(2 * np.pi * f * T) for f in (55, 65.4, 82.4)) * 0.05
    pad *= np.minimum(1, T / 1.5) * np.minimum(1, (seconds - T) / 1.0)
    out += pad
    b = 0; i = 0
    while b < seconds - 0.3:
        s = int(b * sr)
        if i % 2 == 0:
            e = min(n, s + len(kick)); out[s:e] += kick[:e - s] * 0.8
        else:
            e = min(n, s + len(snap)); out[s:e] += snap[:e - s]
        h = int((b + beat / 2) * sr); e = min(n, h + len(hat)); out[h:e] += hat[:e - h]
        b += beat; i += 1
    out = np.tanh(out * 1.2) * 0.8
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def build_reel():
    body = os.path.join(OUT, "_reel_body.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                          "-crf", "18", "-preset", "medium", body], stdin=subprocess.PIPE)
    flash = 0.0; n = 0
    for im, fl in reel_frames():
        flash = max(fl, flash * 0.55)
        if flash > 0.02:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 252, 246)), flash * 0.9)
        im = grain(im, 7, seed=n)
        p.stdin.write(im.tobytes()); n += 1
    p.stdin.close(); p.wait()
    body_s = n / FPS
    end = os.path.join(HERE, "..", "..", "reel", "borrowed-endcard.mp4")
    total = body_s + 3.5
    wav = os.path.join(OUT, "_beat.wav"); make_audio(wav, total)
    final = os.path.join(OUT, "chrome-hearts-reel.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", body, "-i", end, "-i", wav,
                    "-filter_complex", "[0:v]fps=30,setsar=1[a];[1:v]fps=30,scale=1080:1920,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]",
                    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", final], check=True)
    os.remove(body); os.remove(wav)
    # cover
    frames = list(reel_frames())
    frames[int(BEAT * 4 * FPS) + int(BEAT * 3 * FPS) - 5][0].save(os.path.join(OUT, "chrome-hearts-reel-cover.jpg"), quality=92)
    print("reel", total, "s")


# ---------------------------------------------------------------- CAROUSEL
HER = [
    ("Horseshoe Baby Tee", "chrome-hearts-horseshoe-baby-tee", 35, 650),
    ("Cross Patch Mini Skirt", "chrome-hearts-cross-patch-mini-skirt", 85, 2400),
    ("Baby Fat Cross Pendant", "chrome-hearts-baby-fat-cross-pendant", 50, 1300),
    ("Bubblegum Necklace", "chrome-hearts-bubblegum-necklace", 60, 1600),
    ("Plus Stud Earrings", "chrome-hearts-plus-stud-earrings", 40, 900),
    ("Forever Ring", "chrome-hearts-forever-ring", 35, 650),
]


def carousel():
    CW, CH = 1080, 1350
    tr = sum(p[3] for p in HER); tn = sum(p[2] for p in HER)
    paths = []
    # cover: 2x3 grid
    im = R.bg(CW, CH); d = ImageDraw.Draw(im)
    R.wordmark(im, 70, 62)
    R.tracked(d, (1008, 82), "SWIPE FOR THE FIT", R.font(R.SANS_M, 20), TAN, 6, anchor="r")
    gx, gy, gw, gh, gap = 72, 150, 304, 300, 14
    for i, (_, slug, _, _) in enumerate(HER):
        x = gx + (i % 3) * (gw + gap); y = gy + (i // 3) * (gh + gap)
        im.paste(product(slug, gw, gh, 0.84), (x, y))
    R.fit_label(d, (72, 820), "CHROME HEARTS  ·  THE FULL FIT", 22, 936)
    ft = R.font(R.SERIF_I, 92, 400)
    d.text((70, 872), "Head to toe in", font=ft, fill=CREAM)
    d.text((70, 975), "Chrome Hearts.", font=ft, fill=CREAM)
    R.price_line(d, 72, 1150, tn, tr, 70)
    R.button(d, 1008, 1160, "6 PIECES", 22)
    paths.append(im)
    for i, (name, slug, rent, retail) in enumerate(HER):
        im = R.bg(CW, CH); d = ImageDraw.Draw(im)
        R.wordmark(im, 70, 62)
        R.tracked(d, (1008, 82), f"{i+1:02d} / 06", R.font(R.SANS_M, 20), TAN, 6, anchor="r")
        im.paste(product(slug, 936, 800, 0.84), (72, 150))
        d = ImageDraw.Draw(im)
        R.fit_label(d, (72, 985), "CHROME HEARTS", 21, 936)
        d.text((70, 1030), name, font=R.font(R.SERIF_I, 80, 400), fill=CREAM)
        R.price_line(d, 72, 1185, rent, retail, 62)
        R.tracked(d, (1008, 1212), f"{round(100 - rent/retail*100)}% LESS", R.font(R.SANS_M, 22), TAN, 5, anchor="r")
        paths.append(im)
    # math slide
    im = R.bg(CW, CH); d = ImageDraw.Draw(im)
    R.wordmark(im, 70, 62)
    R.tracked(d, (1008, 82), "THE MATH", R.font(R.SANS_M, 20), TAN, 6, anchor="r")
    y = 210; fl = R.font(R.SANS_L, 34)
    for name, _, rent, retail in HER:
        d.text((72, y), name, font=fl, fill=CREAM)
        d.text((760, y), f"${retail:,}", font=fl, fill=MUTED, anchor="ra")
        d.text((1008, y), f"${rent}", font=fl, fill=CREAM, anchor="ra")
        y += 70
    d.line([(72, y + 10), (1008, y + 10)], fill=(70, 62, 54), width=2)
    d.text((72, y + 40), "Total", font=R.font(R.SANS_M, 36), fill=CREAM)
    d.text((760, y + 40), f"${tr:,}", font=R.font(R.SANS_M, 36), fill=MUTED, anchor="ra")
    d.text((1008, y + 40), f"${tn}", font=R.font(R.SANS_M, 36), fill=CREAM, anchor="ra")
    R.tracked(d, (760, 150), "BUY", R.font(R.SANS_M, 20), TAN, 6, anchor="r")
    R.tracked(d, (1008, 150), "RENT", R.font(R.SANS_M, 20), TAN, 6, anchor="r")
    ft = R.font(R.SERIF_I, 86, 400)
    d.text((70, 900), f"Keep ${tr - tn:,}.", font=ft, fill=CREAM)
    d.text((70, 1000), "Keep the look.", font=ft, fill=CREAM)
    d.text((72, 1150), "Reserve free · 20% off early", font=R.font(R.SANS_L, 34), fill=TAN)
    R.button(d, 1008, 1210, "LINK IN BIO", 22)
    paths.append(im)
    out = []
    for i, im in enumerate(paths):
        p = os.path.join(OUT, f"carousel-{i+1:02d}.jpg"); grain(im, 4, i).save(p, quality=92); out.append(p)
    print("carousel", len(out), tr, tn)


# ---------------------------------------------------------------- WATCH POST
def watch_post():
    im = R.bg(1080, 1350); d = ImageDraw.Draw(im)
    R.wordmark(im, 70, 62)
    R.tracked(d, (1008, 82), "MOST RESERVED THIS WEEK", R.font(R.SANS_M, 19), TAN, 6, anchor="r")
    im.paste(product("rolex-gmt-master-ii-pepsi", 860, 720, 0.86), (110, 150))
    d = ImageDraw.Draw(im)
    d.line([(72, 905), (1008, 905)], fill=(58, 52, 45), width=2)
    R.fit_label(d, (72, 930), "ROLEX  ·  GMT-MASTER II “PEPSI”", 21, 936)
    ft = R.font(R.SERIF_I, 78, 400)
    d.text((70, 985), "Two time zones.", font=ft, fill=CREAM)
    d.text((70, 1072), "One weekend.", font=ft, fill=CREAM)
    R.price_line(d, 72, 1205, 225, 22000, 62)
    R.button(d, 1008, 1210, "LINK IN BIO", 22)
    grain(im, 4, 99).save(os.path.join(OUT, "watch-gmt-post.jpg"), quality=92)
    # matching story
    st = R.bg(1080, 1920); d = ImageDraw.Draw(st)
    R.wordmark(st, 540, 150, 1.35, center=True)
    R.tracked(d, (540, 300), "MOST RESERVED THIS WEEK", R.font(R.SANS_M, 26), TAN, 8, anchor="m")
    st.paste(product("rolex-gmt-master-ii-pepsi", 940, 900, 0.86), (70, 380))
    d = ImageDraw.Draw(st)
    ft = R.font(R.SERIF_I, 100, 400)
    d.text((540, 1340), "Two time zones.", font=ft, fill=CREAM, anchor="mt")
    d.text((540, 1455), "One weekend.", font=ft, fill=CREAM, anchor="mt")
    R.price_line(d, 540, 1600, 225, 22000, 70, anchor="m")
    R.button(d, 540, 1730, "RESERVE FREE · LINK IN BIO", 26, anchor="m", pad=(36, 26))
    grain(st, 4, 98).save(os.path.join(OUT, "watch-gmt-story.jpg"), quality=92)


if __name__ == "__main__":
    what = sys.argv[1:] or ["carousel", "watch", "reel"]
    if "carousel" in what: carousel()
    if "watch" in what: watch_post()
    if "reel" in what: build_reel()
