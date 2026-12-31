"""Draw the Glassmorphism profile artwork directly as PNG with Pillow."""
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, ImageOps

WIDTH = 1200
INSET = 24
GAP = 22
COLUMN = (WIDTH - 2 * INSET - GAP) // 2
WHITE = '#F2F7FF'
BLUE = '#ACDEFF'
MUTED = '#B8CFE5'
EDGE = (172, 202, 244, 79)
GLASS = (151, 185, 231, 29)

# Each group supplies its heading, icon, technology labels and optional caption.
CORE = (
    ('Backend', 'server', ('Ruby', 'Ruby on Rails'), 'Web applications · Server-side development'),
    ('Frontend', 'code', ('JavaScript', 'Bootstrap 5', 'CSS', 'SCSS'), ''),
    ('Data & Databases', 'database', ('PostgreSQL', 'MongoDB', 'ClickHouse'), ''),
    ('Build Tooling', 'bolt', ('esbuild',), 'JavaScript bundling · Asset compilation'),
)
ADDITIONAL = (
    ('Frontend', 'code', ('HTML5', 'TypeScript', 'React', 'Redux'), ''),
    ('Backend & Security', 'server', ('Java', 'Spring Boot', 'Spring Security', 'Hibernate', 'JWT'), ''),
    ('Development Tools', 'code', ('Vite', 'npm', 'Yarn', 'Postman'), ''),
    ('Editors & IDEs', 'terminal', ('RubyMine', 'Visual Studio Code', 'IntelliJ IDEA', 'WebStorm'), ''),
    ('Cloud & Deployment', 'cloud', ('Cloudinary', 'Heroku', 'AWS'), ''),
)

# Compact marks keep the technology names readable in the two-column layout.
TECH = {
    'Ruby': ('gem', '#FE6D82'), 'Ruby on Rails': ('rail', '#FC7187'),
    'JavaScript': ('JS', '#F6D64D'), 'Bootstrap 5': ('B', '#B58AF5'),
    'CSS': ('CSS', '#BE8EEB'), 'SCSS': ('S', '#F389BE'),
    'PostgreSQL': ('PG', '#88C3F7'), 'MongoDB': ('leaf', '#43D58C'),
    'ClickHouse': ('bars', '#FBD754'), 'esbuild': ('fast', '#FFCE49'),
    'HTML5': ('5', '#FF8658'), 'TypeScript': ('TS', '#75BDFF'),
    'React': ('atom', '#7FDEFF'), 'Redux': ('RD', '#C5A3FF'),
    'Java': ('cup', '#FFA584'), 'Spring Boot': ('power', '#96D87B'),
    'Spring Security': ('shield', '#A1DB83'), 'Hibernate': ('H', '#EDCF8A'),
    'JWT': ('burst', '#F9A7F2'), 'Vite': ('bolt', '#C4A0FF'),
    'npm': ('npm', '#FF818D'), 'Yarn': ('Y', '#84D7EC'), 'Postman': ('P', '#FBA780'),
    'RubyMine': ('RM', '#FF8EA8'), 'Visual Studio Code': ('ribbon', '#73BCFF'),
    'IntelliJ IDEA': ('IJ', '#C3A6FF'), 'WebStorm': ('WS', '#75D9FF'),
    'Cloudinary': ('cloud', '#83D4FF'), 'Heroku': ('H', '#C3A6FF'),
    'AWS': ('aws', '#FFC16C'),
}
BUTTONS = (
    ('portfolio', 'Portfolio', 'code', '#79D8E9'),
    ('linkedin', 'LinkedIn', 'in', '#9BCBFF'),
    ('email', 'Email', 'mail', '#F3ADC8'),
    ('repositories', 'Repositories', 'repo', '#C7D9F9'),
    ('contributions', 'Contributions', 'calendar', '#A8DDF0'),
)


@lru_cache(maxsize=32)
def font(size):
    return ImageFont.load_default(size=size)


def label(draw, point, value, size, color=WHITE, bold=False, anchor='lt'):
    draw.text(point, value, font=font(size), fill=color, anchor=anchor,
              stroke_width=int(bold and size >= 29), stroke_fill=color)


def glass(draw, box, radius=18):
    draw.rounded_rectangle(box, radius, fill=GLASS, outline=EDGE, width=1)


def backdrop(width, height, hero=False):
    light = Image.linear_gradient('L').resize((width, height))
    image = ImageOps.colorize(light, '#172A49', '#101C31')
    for x, y, radius, color, strength in (
        (.19, .05, .50, '#356DB4', 132),
        (.96, .84, .48, '#1387A2', 123),
        (.66, .05, .34, '#6252AA', 126 if hero else 42),
    ):
        # Fade to zero before the edge of the pasted square.
        glow = Image.radial_gradient('L').point(lambda value: round(max(0, 174 - value) * strength / 174))
        span = int(width * radius * 2)
        glow = glow.resize((span, span))
        image.paste(color, (int(width * x) - span // 2, int(height * y) - span // 2), glow)
    return image


def rounded(image, radius):
    mask = Image.new('L', image.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, image.width - 1, image.height - 1), radius, fill=255)
    image.putalpha(mask)
    return image


def icon(draw, kind, x, y, size, color=BLUE):
    """Draw a pictogram using a 24-point coordinate grid."""
    def point(pair):
        return tuple(round(offset + value * size / 24) for offset, value in zip((x, y), pair))

    def line(*points):
        draw.line([point(pair) for pair in points], fill=color, width=max(1, round(size / 12)), joint='curve')

    def box(a, b, radius=2):
        draw.rounded_rectangle((point(a), point(b)), max(1, round(radius * size / 24)),
                               outline=color, width=max(1, round(size / 12)))

    def ellipse(a, b):
        draw.ellipse((point(a), point(b)), outline=color, width=max(1, round(size / 12)))

    if kind == 'code':
        box((2, 4), (22, 20))
        line((2, 9), (22, 9))
        line((9, 12), (6, 15), (9, 18))
        line((15, 12), (18, 15), (15, 18))
    elif kind == 'terminal':
        box((2, 4), (22, 20))
        line((6, 8), (10, 12), (6, 16))
        line((13, 16), (18, 16))
    elif kind in ('mail', 'calendar', 'repo', 'server'):
        box((3, 4), (21, 20))
        if kind == 'mail':
            line((4, 6), (12, 12), (20, 6))
        elif kind == 'calendar':
            line((4, 10), (20, 10))
            for col in (8, 16):
                line((col, 2), (col, 7))
                line((col, 14), (col + 2, 14))
        else:
            line((4, 12), (20, 12))
            line((7, 8), (12, 8))
            line((7, 16), (12, 16))
    elif kind == 'activity':
        line((3, 3), (3, 21), (22, 21))
        line((6, 16), (11, 10), (15, 13), (21, 6))
    elif kind == 'about':
        ellipse((8, 2), (16, 10))
        line((4, 21), (5, 16), (8, 13), (16, 13), (19, 16), (20, 21), (4, 21))
    elif kind == 'database':
        ellipse((4, 3), (20, 9))
        line((4, 6), (4, 18), (6, 20), (12, 22), (18, 20), (20, 18), (20, 6))
        line((4, 12), (8, 15), (16, 15), (20, 12))
    elif kind == 'layers':
        line((2, 8), (12, 3), (22, 8), (12, 13), (2, 8))
        line((2, 12), (12, 17), (22, 12))
        line((2, 16), (12, 21), (22, 16))
    elif kind == 'star':
        points = [(12 + radius * sin(i * pi / 5), 12 - radius * cos(i * pi / 5))
                  for i, radius in enumerate((10, 4) * 5)]
        line(*points, points[0])
    elif kind == 'cloud':
        line((5, 18), (3, 16), (3, 12), (6, 9), (9, 9), (11, 5), (15, 5),
             (18, 8), (18, 11), (21, 12), (21, 16), (19, 18), (5, 18))
    elif kind == 'bolt':
        line((14, 2), (5, 13), (11, 13), (9, 22), (19, 10), (13, 10), (14, 2))
    elif kind == 'gem':
        draw.polygon([point(p) for p in ((2, 10), (8, 4), (17, 3), (22, 8), (16, 19), (6, 21))], fill=color)
        draw.line((point((6, 20)), point((10, 9)), point((20, 7))), fill='#872D55', width=max(1, size // 12))
    elif kind == 'leaf':
        draw.polygon([point(p) for p in ((12, 2), (18, 10), (18, 16), (12, 21), (6, 16), (6, 10))], fill=color)
        draw.line((point((12, 9)), point((12, 23))), fill='#185D55', width=max(1, size // 12))
    elif kind == 'atom':
        ellipse((3, 8), (21, 16))
        ellipse((8, 3), (16, 21))
        draw.ellipse((point((10, 10)), point((14, 14))), fill=color)
    elif kind == 'bars':
        for col in (4, 9, 14, 19):
            line((col, 4), (col, 20))
    elif kind == 'fast':
        line((3, 5), (10, 12), (3, 19))
        line((13, 5), (20, 12), (13, 19))
    elif kind == 'aws':
        label(draw, point((12, 9)), 'aws', round(size * .49), color, anchor='mm')
        line((3, 17), (8, 20), (14, 20), (20, 17), (17, 16))
    elif kind == 'power':
        ellipse((4, 5), (20, 21))
        line((12, 2), (12, 12))
    elif kind == 'shield':
        line((4, 5), (12, 3), (20, 5), (19, 15), (12, 21), (5, 15), (4, 5))
        line((8, 12), (11, 15), (16, 9))
    elif kind == 'cup':
        line((5, 11), (6, 18), (9, 20), (15, 20), (18, 17), (19, 11), (5, 11))
        line((12, 2), (10, 6), (13, 8))
    elif kind == 'burst':
        for dx, dy in ((0, 9), (9, 0), (6, 6), (6, -6)):
            line((12 - dx, 12 - dy), (12 + dx, 12 + dy))
    elif kind == 'ribbon':
        line((4, 7), (17, 19), (21, 16), (21, 5), (17, 3), (4, 16))
    elif kind == 'rail':
        line((4, 19), (7, 11), (13, 6), (22, 5))
        line((8, 15), (13, 19), (13, 11), (19, 14), (17, 7))
    else:
        size_for_mark = round(size * (.53 if len(kind) > 2 else .69))
        label(draw, point((12, 12)), kind, size_for_mark, color, anchor='mm')


def icon_tile(draw, kind, x, y, size, color=BLUE):
    draw.rounded_rectangle((x, y, x + size, y + size), size // 4, '#243E61')
    padding = round(size * .20)
    icon(draw, kind, x + padding, y + padding, size - 2 * padding, color)


def hero(compact=False):
    width, height = (720, 340) if compact else (WIDTH, 364)
    image = backdrop(width, height, hero=True)
    draw = ImageDraw.Draw(image, 'RGBA')
    for radius in (115, 163, 211, 259):
        x, y = width - 113, height - 90
        draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                     outline=(128, 222, 243, 48), width=1)
    glass(draw, (24, 24, width - 25, height - 25), 25)

    left = 54 if compact else 64
    draw.rounded_rectangle((left, 57, left + 149, 98), 20,
                           fill=(12, 31, 52, 205), outline=(169, 210, 252, 107))
    draw.ellipse((left + 14, 73, left + 23, 82), fill='#7FE1DB')
    label(draw, (left + 34, 78), '@danofra', 20, BLUE, anchor='lm')
    label(draw, (left, 121), 'Liborio Daniele Frasca', 54 if compact else 61, bold=True)
    label(draw, (left + 1, 202), 'Full Stack Developer', 34, BLUE)
    draw.rounded_rectangle((left + 1, 260, left + 33, 263), 2, fill='#7FE1DB')
    label(draw, (left + 1, 281), 'Ruby on Rails  ·  Web Development  ·  Data', 23, MUTED)

    if not compact:
        draw.rounded_rectangle((835, 54, 1131, 309), 21, fill=(9, 22, 38, 199),
                               outline=(152, 209, 250, 116))
        draw.line(((872, 96), (872, 268)), fill=(127, 225, 219, 122), width=2)
        for i, (name, kind, color) in enumerate((
            ('JavaScript', 'code', '#F6D64D'),
            ('Ruby on Rails', 'gem', '#FE8298'),
            ('PostgreSQL', 'database', '#7FE1DB'),
        )):
            y = 73 + i * 75
            draw.rounded_rectangle((890, y, 1112, y + 67), 13, fill=(121, 177, 229, 35),
                                   outline=(167, 213, 250, 72))
            draw.line(((872, y + 33), (890, y + 33)), fill=color, width=2)
            draw.ellipse((868, y + 29, 876, y + 37), fill=color)
            icon_tile(draw, kind, 903, y + 14, 38, color)
            label(draw, (953, y + 34), name, 23, anchor='lm')
    return rounded(image, 30)


def stack_panel(draw, group, x, y, width, height, columns=2):
    title, symbol, technologies, caption = group
    glass(draw, (x, y, x + width, y + height))
    icon_tile(draw, symbol, x + 23, y + 19, 44)
    label(draw, (x + 80, y + 29), title, 23, BLUE, bold=True)
    draw.line(((x + 23, y + 75), (x + width - 23, y + 75)), fill=(136, 176, 225, 43))
    pill_width = (width - 46 - (columns - 1) * 12) // columns
    for i, name in enumerate(technologies):
        left = x + 23 + (i % columns) * (pill_width + 12)
        top = y + 86 + (i // columns) * 58
        mark, color = TECH[name]
        draw.rounded_rectangle((left, top, left + pill_width, top + 50), 11,
                               '#111E33', outline=(147, 176, 224, 96))
        draw.rounded_rectangle((left + 1, top + 12, left + 3, top + 38), 1, fill=color)
        icon_tile(draw, mark, left + 8, top + 6, 38, color)
        label(draw, (left + 55, top + 25), name, 21, anchor='lm')
    if caption:
        label(draw, (x + 23, y + 155), caption, 17, MUTED)


def stack(groups, heights, compact=False):
    width, groups_per_row = (640, 1) if compact else (WIDTH, 2)
    image = backdrop(width, 2 * INSET + sum(heights) + GAP * (len(heights) - 1))
    draw = ImageDraw.Draw(image, 'RGBA')
    y = INSET
    for row, height in enumerate(heights):
        row_groups = groups[row * groups_per_row:(row + 1) * groups_per_row]
        columns = 2 if compact or len(row_groups) == 2 else len(row_groups[0][2])
        panel_width = COLUMN if len(row_groups) == 2 else width - 2 * INSET
        for column, group in enumerate(row_groups):
            stack_panel(draw, group, INSET + column * (panel_width + GAP), y, panel_width, height, columns)
        y += height + GAP
    return rounded(image, 27)


def button(name, symbol, accent):
    image = backdrop(272, 88)
    draw = ImageDraw.Draw(image, 'RGBA')
    glass(draw, (0, 0, 271, 87), 20)
    icon_tile(draw, symbol, 16, 17, 54, accent)
    label(draw, (80, 44), name, 28, anchor='lm')
    return rounded(image, 20)


def heading_icon(symbol):
    image = Image.new('RGBA', (64, 64))
    icon(ImageDraw.Draw(image), symbol, 3, 3, 58, '#61A5DE')
    return image


def activity_card(user, metrics, languages):
    image = backdrop(WIDTH, 338)
    draw = ImageDraw.Draw(image, 'RGBA')
    icon_tile(draw, 'activity', 24, 24, 48)
    label(draw, (88, 27), 'GitHub overview', 25, BLUE, bold=True)
    label(draw, (88, 56), f'@{user} · public profile', 16, MUTED)
    for i, (name, value, symbol) in enumerate(metrics):
        x = 24 + i * 388
        glass(draw, (x, 92, x + 376, 197))
        icon_tile(draw, symbol, x + 15, 109, 43)
        label(draw, (x + 73, 109), f'{value:,}', 34, bold=True)
        label(draw, (x + 73, 153), name, 17, MUTED)
    label(draw, (24, 215), 'Primary languages in own public repositories', 20, BLUE, bold=True)

    palette = ('#79B7FA', '#B49AE9', '#47C9BD', '#E6C46F', '#E2889C', '#8298AD')
    total = sum(count for _, count in languages)
    if not total:
        label(draw, (24, 256), 'No primary language data available.', 17, MUTED)
    seen = 0
    for i, ((language, count), color) in enumerate(zip(languages, palette)):
        left = 24 + round((WIDTH - 48) * seen / total)
        seen += count
        right = 24 + round((WIDTH - 48) * seen / total)
        if right > left:
            draw.rectangle((left, 246, right - 1, 260), fill=color)
        x = 24 + (i % 3) * 388
        y = 282 + (i // 3) * 28
        draw.ellipse((x, y - 5, x + 9, y + 4), fill=color)
        short = language if len(language) <= 24 else f'{language[:21]}…'
        label(draw, (x + 20, y), f'{short} · {count}', 17, anchor='lm')
    return rounded(image, 27)


def save_png(image, path):
    with TemporaryDirectory(dir=path.parent) as directory:
        temporary = Path(directory) / path.name
        image.save(temporary, format='PNG', optimize=True)
        temporary.replace(path)


def generate_static(assets):
    save_png(hero(), assets / 'hero.png')
    save_png(hero(compact=True), assets / 'hero-mobile.png')
    save_png(stack(CORE, (210, 210)), assets / 'profile-core-stack.png')
    save_png(stack(CORE, (195, 210, 210, 195), compact=True), assets / 'profile-core-stack-mobile.png')
    save_png(stack(ADDITIONAL, (270, 210, 150)), assets / 'profile-additional-stack.png')
    save_png(stack(ADDITIONAL, (210, 270, 210, 210, 210), compact=True),
             assets / 'profile-additional-stack-mobile.png')
    for slug, name, symbol, accent in BUTTONS:
        save_png(button(name, symbol, accent), assets / f'profile-{slug}.png')
    for filename, symbol in (('stack-heading', 'layers'), ('activity', 'activity')):
        save_png(heading_icon(symbol), assets / f'{filename}.png')
