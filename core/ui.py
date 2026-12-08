from __future__ import annotations

import streamlit as st

INK = "#16213E"
COBALT = "#2340A8"
BALL = "#F2D64B"

EMOTIONS = {
    "angry": {
        "id": "marah", "color": "#D2402F",
        "tanda": {"Telinga": "ditarik ke belakang atau menegang", "Mata": "tatapan intens",
                  "Mulut": "terbuka, gigi terlihat", "Postur": "tegang"},
        "saran": "Beri dia ruang. Hindari menatap langsung dan gerakan mendadak, lalu jauhkan dari pemicunya.",
    },
    "happy": {
        "id": "senang", "color": "#E0A100",
        "tanda": {"Telinga": "rileks atau aktif", "Mata": "wajah terbuka",
                  "Mulut": "terbuka seperti tersenyum", "Postur": "aktif"},
        "saran": "Saat yang pas untuk bermain, berlatih, atau memberi pujian.",
    },
    "relaxed": {
        "id": "santai", "color": "#2F8F83",
        "tanda": {"Telinga": "tidak tegang", "Mata": "rileks",
                  "Mulut": "tertutup atau santai", "Postur": "santai"},
        "saran": "Biarkan dia beristirahat dan jaga suasana tetap tenang.",
    },
    "sad": {
        "id": "sedih", "color": "#5A6FB8",
        "tanda": {"Telinga": "cenderung turun", "Mata": "tatapan menurun",
                  "Mulut": "ekspresi kurang aktif", "Postur": "pasif"},
        "saran": "Perhatikan nafsu makan dan aktivitasnya. Kalau berlangsung berhari-hari, periksakan ke dokter hewan.",
    },
}

_EARS = {
    "happy": ("M31 46 L27 10 L53 34 Z", "M89 46 L93 10 L67 34 Z"),
    "relaxed": ("M32 42 Q10 30 16 62 Q26 54 36 52 Z", "M88 42 Q110 30 104 62 Q94 54 84 52 Z"),
    "sad": ("M31 42 Q10 50 17 90 Q30 78 35 56 Z", "M89 42 Q110 50 103 90 Q90 78 85 56 Z"),
    "angry": ("M31 44 L6 40 L33 56 Z", "M89 44 L114 40 L87 56 Z"),
}
_EYES = {
    "happy": '<path d="M41 61 Q47 54 53 61"/><path d="M67 61 Q73 54 79 61"/>',
    "relaxed": '<path d="M41 61 Q47 65 53 61"/><path d="M67 61 Q73 65 79 61"/>',
    "sad": '<circle cx="47" cy="63" r="3.6" fill="{ink}" stroke="none"/><circle cx="73" cy="63" r="3.6" '
           'fill="{ink}" stroke="none"/><path d="M40 55 L53 50"/><path d="M80 55 L67 50"/>',
    "angry": '<circle cx="47" cy="63" r="3.6" fill="{ink}" stroke="none"/><circle cx="73" cy="63" r="3.6" '
             'fill="{ink}" stroke="none"/><path d="M40 51 L54 57"/><path d="M80 51 L66 57"/>',
}
_MOUTH = {
    "happy": '<path d="M47 86 Q60 104 73 86 Z" fill="{ink}"/><ellipse cx="60" cy="96" rx="5" ry="4" '
             'fill="#E9858F" stroke="none"/>',
    "relaxed": '<path d="M49 89 Q54.5 94 60 89 Q65.5 94 71 89"/>',
    "sad": '<path d="M50 95 Q60 87 70 95"/>',
    "angry": '<path d="M45 86 L75 86 L70 99 L50 99 Z" fill="{ink}"/><path d="M47 86 L50.5 91 L54 86 '
             'L57 91 L60 86 L63 91 L66 86 L69.5 91 L73 86 Z" fill="#fff" stroke="none"/>',
}


def face_svg(emotion: str, size: int = 96, tint: bool = True) -> str:
    color = EMOTIONS.get(emotion, {}).get("color", COBALT) if tint else INK
    ear_l, ear_r = _EARS.get(emotion, _EARS["relaxed"])
    eyes = _EYES.get(emotion, _EYES["relaxed"]).format(ink=INK)
    mouth = _MOUTH.get(emotion, _MOUTH["relaxed"]).format(ink=INK)
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" stroke="{INK}" '
        f'stroke-width="3" stroke-linecap="round" stroke-linejoin="round" role="img" '
        f'aria-label="Wajah anjing {EMOTIONS.get(emotion, {}).get("id", emotion)}">'
        f'<path d="{ear_l}" fill="{color}"/><path d="{ear_r}" fill="{color}"/>'
        f'<ellipse cx="60" cy="66" rx="36" ry="35" fill="#fff"/>'
        f'{eyes}<ellipse cx="60" cy="75" rx="6.5" ry="4.5" fill="{INK}" stroke="none"/>'
        f'<path d="M60 79 L60 86"/>{mouth}</svg>'
    )


# ------------------------------------------------------------------ CSS
_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800&display=swap');

:root {{ --ink:{INK}; --cobalt:{COBALT}; --ball:{BALL}; --paper:#F7F8FB; --muted:#5B6478; --line:#D6DBE7; }}
html, body, .stApp, .stMarkdown, p, li, label, input, button, textarea, td, th {{
  font-family: 'Atkinson Hyperlegible', system-ui, sans-serif !important;
}}
h1, h2, h3, .display {{
  font-family: 'Bricolage Grotesque', system-ui, sans-serif !important; color: var(--ink);
}}
.block-container {{ max-width: 1080px; padding-top: 4.5rem; padding-bottom: 4rem; }}
[data-testid="stHeader"] {{ background: var(--paper); border-bottom: 2px solid var(--ink); }}

/* ---------- pembuka ---------- */
.intro {{ display: grid; grid-template-columns: 1.35fr 1fr; gap: 40px; align-items: end;
          padding: 8px 0 30px; border-bottom: 2px solid var(--ink); margin-bottom: 34px; }}
.intro h1 {{ font-size: clamp(2.4rem, 5.6vw, 4.1rem); font-weight: 800; font-stretch: 82%;
             line-height: .98; letter-spacing: -.02em; margin: 0 0 16px; padding: 0; }}
.intro p {{ font-size: 1.08rem; line-height: 1.6; color: var(--muted); max-width: 34em; margin: 0; }}
.legend {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; }}
.legend figure {{ margin: 0; text-align: center; }}
.legend figcaption {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; font-size: .95rem;
                      color: var(--ink); margin-top: 2px; }}
.legend svg {{ width: 100%; height: auto; max-width: 92px; }}

/* ---------- area kerja ---------- */
.stMarkdown h3.col-head {{ font-size: 1.35rem; font-weight: 700; margin: 0 0 4px; padding: 0; }}
.stMarkdown p.col-sub {{ color: var(--muted); margin: 0 0 14px; font-size: .98rem; line-height: 1.5; }}

[data-testid="stFileUploaderDropzone"] {{
  background: #fff; border: 2px dashed var(--cobalt); border-radius: 4px; padding: 26px 18px;
}}
[data-testid="stFileUploaderDropzone"]:hover {{ background: #EEF1FB; }}
[data-testid="stImage"] img {{ border: 3px solid var(--ink); border-radius: 4px; }}

.stButton button, .stDownloadButton button {{
  border-radius: 999px; font-weight: 700; padding: .62rem 1.3rem; border: 2px solid var(--ink);
  background: #fff; color: var(--ink);
}}
.stButton button[kind="primary"] {{ background: var(--cobalt); border-color: var(--cobalt); color: #fff; }}
.stButton button[kind="primary"]:hover {{ background: #1A3290; border-color: #1A3290; color: #fff; }}
.stButton button[kind="primary"]:disabled {{ background: #C9D0E4; border-color: #C9D0E4; color: #fff; }}
.stButton button:focus-visible, .stDownloadButton button:focus-visible {{
  outline: 3px solid var(--ball); outline-offset: 2px; box-shadow: none;
}}

/* ---------- belum ada hasil ---------- */
.waiting {{ display: flex; gap: 18px; align-items: center; padding: 26px 0; color: var(--muted); }}
.waiting svg {{ flex: none; opacity: .55; }}
.waiting b {{ display: block; color: var(--ink); font-size: 1.1rem; margin-bottom: 4px;
             font-family: 'Bricolage Grotesque', sans-serif; }}

/* ---------- hasil ---------- */
.verdict {{ display: grid; grid-template-columns: 132px 1fr; gap: 22px; align-items: center;
            padding-bottom: 20px; border-bottom: 2px solid var(--ink); }}
.verdict .face {{ background: var(--ball); border-radius: 50%; width: 132px; height: 132px;
                  display: grid; place-items: center; }}
.verdict .face.unsure {{ background: #ECEFF7; }}
.verdict h2 {{ font-size: clamp(1.7rem, 3.4vw, 2.3rem); font-weight: 800; font-stretch: 85%;
               line-height: 1.05; margin: 0 0 6px; padding: 0; }}
.verdict p {{ margin: 0; color: var(--muted); font-size: 1rem; }}
.verdict .pct {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; color: var(--ink); }}

.hint {{ margin: 16px 0 0; padding: 12px 14px; border-left: 4px solid var(--ball); background: #FFFBE5;
         color: #5B4A00; font-size: .96rem; line-height: 1.5; }}

.signs {{ margin: 20px 0 0; }}
.signs h4, .spread h4 {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 1.05rem; font-weight: 700;
                         color: var(--ink); margin: 0 0 8px; padding: 0; }}
.signs p.note {{ margin: 0 0 8px; font-size: .9rem; color: var(--muted); line-height: 1.45; }}
.signs dl {{ display: grid; grid-template-columns: 84px 1fr; margin: 0; }}
.signs dt, .signs dd {{ padding: 8px 0; border-top: 1px solid var(--line); margin: 0; font-size: .98rem; }}
.signs dt {{ font-weight: 700; color: var(--ink); }}
.signs dd {{ color: #36405A; }}
.signs .tip {{ margin: 14px 0 0; font-size: .98rem; line-height: 1.55; color: #36405A; }}

.spread {{ margin-top: 24px; }}
.track {{ display: flex; height: 18px; border: 2px solid var(--ink); border-radius: 999px; overflow: hidden; }}
.track span {{ display: block; height: 100%; }}
.track span + span {{ border-left: 2px solid #fff; }}
.keys {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }}
.keys div {{ font-size: .92rem; color: var(--muted); }}
.keys b {{ display: block; font-family: 'Bricolage Grotesque', sans-serif; font-size: 1.15rem; color: var(--ink); }}
.keys i {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }}

@media (max-width: 760px) {{
  .block-container {{ padding-top: 3.5rem; }}
  .intro {{ grid-template-columns: 1fr; gap: 22px; }}
  .verdict {{ grid-template-columns: 92px 1fr; gap: 16px; }}
  .verdict .face {{ width: 92px; height: 92px; }}
  .verdict .face svg {{ width: 72px; height: 72px; }}
  .keys {{ grid-template-columns: 1fr 1fr; }}
}}
@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; animation: none !important; }} }}
</style>
"""


def setup(page_title: str) -> None:
    st.set_page_config(page_title=page_title, layout="wide", initial_sidebar_state="collapsed")
    st.markdown(_CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner="Memuat model ResNet-50...")
def get_classifier():
    from core.inference import Classifier, load_config

    return Classifier(load_config())


def md(s: str) -> None:
    st.markdown(s, unsafe_allow_html=True)


def name(cls: str) -> str:
    return EMOTIONS.get(cls, {}).get("id", cls)


# ------------------------------------------------------------------ blok halaman
def intro(title: str, text: str, legend: bool = True) -> None:
    faces = ""
    if legend:
        faces = '<div class="legend">' + "".join(
            f'<figure>{face_svg(c, 92)}<figcaption>{e["id"].capitalize()}</figcaption></figure>'
            for c, e in EMOTIONS.items()
        ) + "</div>"
    md(f'<section class="intro"><div><h1>{title}</h1><p>{text}</p></div>{faces}</section>')


def col_head(title: str, sub: str = "") -> None:
    md(f'<h3 class="col-head">{title}</h3>' + (f'<p class="col-sub">{sub}</p>' if sub else ""))


def waiting(title: str, text: str) -> None:
    md(f'<div class="waiting">{face_svg("relaxed", 72, tint=False)}<div><b>{title}</b>{text}</div></div>')


def result(probs: dict[str, float]) -> None:
    ranked = list(probs.items())
    label, conf = ranked[0]
    e = EMOTIONS.get(label, EMOTIONS["relaxed"])
    unsure = conf < 0.5

    if unsure:
        second = ranked[1][0]
        heading = f"Antara {name(label)} dan {name(second)}"
        sub = f'Model hanya <span class="pct">{conf * 100:.0f}%</span> yakin pada pilihan teratasnya.'
    else:
        heading = f"Anjing ini tampak {name(label)}"
        sub = f'Model <span class="pct">{conf * 100:.0f}%</span> yakin.'

    md(
        f'<div class="verdict"><div class="face{" unsure" if unsure else ""}">{face_svg(label, 108)}</div>'
        f'<div><h2>{heading}</h2><p>{sub}</p></div></div>'
    )
    if unsure:
        md('<p class="hint">Ekspresinya kurang jelas bagi model. Coba foto lain: satu anjing, menghadap kamera, '
           'wajah tidak tertutup, dan cahaya cukup.</p>')

    rows = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in e["tanda"].items())
    md(f'<div class="signs"><h4>Ciri umum anjing yang {name(label)}</h4>'
       f'<p class="note">Acuan dari indikator pelabelan, untuk membantu mencocokkan dengan foto. '
       f'Model tidak memeriksa tiap bagian wajah secara terpisah.</p><dl>{rows}</dl>'
       f'<p class="tip">{e["saran"]}</p></div>')

    seg = "".join(
        f'<span style="width:{p * 100:.2f}%;background:{EMOTIONS.get(c, {}).get("color", "#999")}" '
        f'title="{name(c)} {p * 100:.1f}%"></span>' for c, p in ranked if p > 0.001
    )
    keys = "".join(
        f'<div><b>{p * 100:.1f}%</b><i style="background:{EMOTIONS.get(c, {}).get("color", "#999")}"></i>'
        f'{name(c).capitalize()}</div>' for c, p in ranked
    )
    md(f'<div class="spread"><h4>Seluruh kemungkinan</h4><div class="track">{seg}</div>'
       f'<div class="keys">{keys}</div></div>')
