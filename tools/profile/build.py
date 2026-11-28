"""Build the πAI Lab organization profile (profile/README.md and profile/assets/).

All wording lives in this file, so the README text and the typographic plates never drift apart.
After changing any text:

  python3 -I tools/profile/build.py plates    write plates.json (the text of every plate)
  tools/profile/render.sh                     render the plates with Inter Display on the lab render server
  python3 -I tools/profile/build.py figures   only when a figure in figures/ changes
  python3 -I tools/profile/build.py readme    convert the plates to WebP and write profile/README.md

Plates come in four variants (desktop or phone, light or dark); the README picks one with <picture> media queries.
"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent / "profile"
ASSETS = ROOT / "assets"
SRC_FIGS = HERE / "figures"

MISSION = ("To build a system in which scientific discovery iterates autonomously and advances by leaps, "
           "and to make major original discoveries at the frontier of science, especially in biomedicine.")
QUOTE = ("When scientific discovery has a growth law of its own, "
         "major original discoveries can be expected to emerge in an unbroken stream.")

# (id, number, title, subhead, figure source, figure alt, body markdown)
SECTIONS = [
    ("s01", "01", "Three Layers", "Infrastructure, models and research agents, connected as one research system.",
     "02-three-layers.webp",
     "Three stacked layers: infrastructure (knowledge, data, tools, environments), the biomedical world model, and research agents.",
     "πAI Lab builds a research system of three connected layers: infrastructure, models and research agents. "
     "Infrastructure makes scientific resources usable, trustworthy and cumulative for agents. "
     "Models, built on it, learn how natural and living systems operate. "
     "Research agents, relying on both, carry out research independently."),
    ("s02", "02", "Infrastructure", "Open to agents of every kind, and attached to none of them.",
     "03-infrastructure.webp",
     "Four parts of the infrastructure: knowledge traced to evidence, data organised as scientific objects, tools with their conditions of use, and environments for evaluating and training agents.",
     "Infrastructure is the foundation of scientific intelligence.\n\n"
     "- **Knowledge.** The scientific understanding held in the world's papers and patents, organised to be searched, traced and reasoned over, so that every conclusion leads back to its original evidence.\n"
     "- **Data.** Scattered omics, drug and clinical data, organised as scientific objects that agents can discover and call, with provenance, versions and semantics preserved.\n"
     "- **Tools.** Analytical methods and software, organised together with their conditions of use, so that agents can run them, know when they apply and read their results.\n"
     "- **Environments.** Frontier research adapted into reproducible, scorable tasks for evaluating and training agents, so that every gain in capability is grounded in evidence."),
    ("s03", "03", "The Biomedical World Model", "Learning how living systems change under intervention, from molecules to individuals.",
     "04-world-model.webp",
     "A biomedical world model spanning molecules, cells, tissues and individuals, simulating how living systems change under interventions.",
     "On top of the infrastructure, πAI Lab first develops biomedical world models. Spanning molecules, cells, tissues and individuals, "
     "they learn how living systems change state under genetic, pharmacological and cell-therapy interventions. "
     "The virtual cell is a representative example.\n\n"
     "World models give agents the capacity to simulate: many hypotheses are simulated and screened in the model, "
     "and only the most promising few go on to experiment."),
    ("s04", "04", "Research Agents", "Planning research independently, and evolving with every study.",
     "05-research-agents.webp",
     "A research agent drawing on knowledge, data, tools and models over a long-horizon study, and analogical reasoning carrying a structure from another field into the current problem.",
     "With infrastructure and models in place, research agents can truly carry out research. "
     "The agents πAI Lab develops plan research independently, call on knowledge, data, tools and models, "
     "conduct long-horizon analysis and keep evolving with every study.\n\n"
     "**Analogical reasoning.** Proposing an original hypothesis is often the most critical step in scientific discovery. "
     "πAI Lab studies analogical reasoning, so that when research reaches an impasse, an agent can draw on structurally identical ideas "
     "from other fields, restate the scientific question and propose an original hypothesis."),
    ("s05", "05", "Starting Direction", "The tumour microenvironment and cell therapy.",
     "06-starting-direction.webp",
     "The tumour microenvironment, with an engineered immune cell representing cell therapy.",
     "Research begins with the tumour microenvironment and cell therapy. Clinical need is major, data is growing fast "
     "and interventions can be measured, which makes the field an ideal place to put the three-layer system to a real test."),
    ("s06", "06", "Scaling Discovery", "A closed loop in which every study raises the starting point of the next.",
     "07-scaling-discovery.webp",
     "The closed loop: predictions registered before experiments, carried out by laboratories, with results flowing back to enrich knowledge and data, calibrate models and train agents.",
     "Connected, the three layers form a closed loop that keeps evolving. Predictions made by research agents are registered "
     "before experiments begin and carried out by collaborating laboratories, with experimental results as the final criterion. "
     "The results flow back to enrich knowledge and data, calibrate models and train agents.\n\n"
     "The more is invested, the deeper the infrastructure, the more accurate the models and the more capable the agents, "
     "and the breadth and depth of discovery expand accordingly. Models and agents will keep being replaced. "
     "What the system accumulates endures."),
]
ABOUT = ("s07", "07", "About πAI Lab", "",
         "Founded in September 2026, πAI Lab is part of the International Academy of Phronesis Medicine (Guangdong). "
         "It is led by Fuchu He, Academician of the Chinese Academy of Sciences, and takes π-HuB as its academic foundation.\n\n"
         "Its founder, Zaoqu Liu, is a Biomedical Multimodal Large Model Scientist at the Academy.")
CONTACT = ("s08", "08", "Collaboration and Contact", "",
           "πAI Lab looks forward to working with colleagues across AI for Science to drive a leap in the scale of scientific discovery.\n\n"
           "**Website**&ensp;[piailab.cn](https://piailab.cn)&emsp;&emsp;**Email**&ensp;[liuzaoqu@163.com](mailto:liuzaoqu@163.com)")
CONTEXT = [
    "AI for Science, the use of artificial intelligence to drive scientific research, has become a frontier of world science and technology "
    "that nations compete to lead. The 2024 Nobel Prize in Chemistry recognised computational protein design and protein structure prediction, "
    "and in 2023 China launched a national initiative on AI-driven scientific research.",
    "AI has found its growth law: as data, compute and models continue to be invested, capability keeps leaping forward. "
    "Scientific discovery has yet to find one. Data is scattered across databases, tools and methods lie in papers and experience, "
    "and knowledge can rarely be traced to its original evidence. Agents keep being replaced, while the foundation of research never accumulates.",
    "πAI Lab's mission shares its lineage with π-HuB, the Proteomic Navigator of the Human Body. π-HuB was initiated by Fuchu He, "
    "Academician of the Chinese Academy of Sciences, who serves as its chief scientist. Its white paper, co-signed by scientists from 18 countries, "
    "was published in Nature in 2024, and in 2026 it received national approval as China's first international big-science programme in biomedicine. "
    "The International Academy of Phronesis Medicine (Guangdong) is its implementing institution.",
    "π-HuB characterises the states of health and disease in the human body through the proteome, and uses AI to simulate how those states evolve "
    "and to plan the path from disease back to health. Its goals meet those of πAI Lab's research system: the standardised, large-scale human proteome data "
    "that π-HuB produces gives the biomedical world model and research agents their foundation, and the infrastructure, models and agents that πAI Lab builds "
    "bring scientific intelligence to π-HuB's navigation.",
]

# Figures: equal visual area, consistent card padding, rendered at 2x the display width.
FIG_AREA = 660 * 440          # target displayed area in CSS px^2
FIG_MAX_W = 740
FIG_PAD = 22                  # displayed padding inside the card, CSS px
FIG_RADIUS = 14


def plates():
    ps = [{"id": "mission", "kind": "mission", "text": MISSION}, {"id": "quote", "kind": "quote", "text": QUOTE}]
    for sid, num, title, sub, *_ in SECTIONS + [ABOUT, CONTACT]:
        ps.append({"id": sid, "kind": "section", "num": num, "title": title, "sub": sub})
    (HERE / "plates.json").write_text(json.dumps(ps, ensure_ascii=False, indent=1))
    print("plates.json:", len(ps), "plates")


def figure_width(src):
    im = Image.open(SRC_FIGS / src).convert("RGBA")
    flat = Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im).convert("RGB")
    mask = ImageChops.difference(flat, Image.new("RGB", im.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 14 else 0)
    box = mask.getbbox()
    content = flat.crop(box)
    cw, ch = content.size
    aspect = (cw + 2 * FIG_PAD * cw / 600) / (ch + 2 * FIG_PAD * cw / 600)
    w = min(FIG_MAX_W, round(math.sqrt(FIG_AREA * aspect) / 2) * 2)
    return content, w


def figures():
    for sid, num, title, sub, src, alt, body in SECTIONS:
        content, w = figure_width(src)
        inner = (w - 2 * FIG_PAD) * 2
        scale = inner / content.width
        cimg = content.resize((inner, round(content.height * scale)), Image.LANCZOS)
        W, H = w * 2, cimg.height + FIG_PAD * 4
        card = Image.new("RGB", (W, H), (255, 255, 255))
        card.paste(cimg, (FIG_PAD * 2, FIG_PAD * 2))
        m = Image.new("L", (W * 4, H * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, W * 4 - 1, H * 4 - 1), radius=FIG_RADIUS * 8, fill=255)
        out = card.convert("RGBA"); out.putalpha(m.resize((W, H), Image.LANCZOS))
        dst = ASSETS / f"fig-{sid}.webp"
        out.save(dst, quality=90, method=6)
        print(f"fig-{sid}.webp  display {w}x{H // 2}  {dst.stat().st_size // 1024} KB")


def picture(pid, alt):
    a = f"./assets/{pid}"
    return (f'<picture>\n'
            f'  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{a}-m-dark.webp">\n'
            f'  <source media="(max-width: 600px)" srcset="{a}-m-light.webp">\n'
            f'  <source media="(prefers-color-scheme: dark)" srcset="{a}-d-dark.webp">\n'
            f'  <img src="{a}-d-light.webp" width="100%" alt="{alt}">\n'
            f'</picture>')


def readme():
    for png in sorted((HERE / "plates").glob("*.png")):
        Image.open(png).save(ASSETS / (png.stem + ".webp"), lossless=True, method=6)
    widths = {sid: figure_width(src)[1] for sid, _, _, _, src, *_ in SECTIONS}
    L = ['<p align="center">\n  <img src="./assets/hero.webp" width="100%" alt="πAI Lab · Scaling Discovery: infrastructure, '
         'a biomedical world model and research agents as three connected layers, with laboratory results flowing back into the system.">\n</p>',
         picture("mission", "Mission: " + MISSION + " Infrastructure, models and agents."),
         "<br>"]
    L += CONTEXT
    for sid, num, title, sub, src, alt, body in SECTIONS:
        L.append(picture(sid, f"{num} {title}. {sub}"))
        L.append(f'<p align="center">\n  <img src="./assets/fig-{sid}.webp" width="{widths[sid]}" alt="{alt}">\n</p>')
        L.append(body)
    L.append(picture("quote", QUOTE))
    for sid, num, title, sub, body in (ABOUT, CONTACT):
        L.append(picture(sid, f"{num} {title}"))
        L.append(body)
    L += ["<br>", '<p align="center">\n  <a href="https://piailab.cn"><img src="./assets/signature.webp" width="84" alt="πAI Lab"></a>\n</p>']
    (ROOT / "README.md").write_text("\n\n".join(L) + "\n")
    print("README.md written,", len(list(ASSETS.glob('*.webp'))), "assets")


if __name__ == "__main__":
    {"plates": plates, "figures": figures, "readme": readme}[sys.argv[1]]()
