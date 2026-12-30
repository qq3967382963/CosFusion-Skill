# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare straight RGBA cutouts in pixel coordinates. Optional inspection sheet."""
import argparse
import json
from pathlib import Path
import sys
import warnings

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


def load(path, mode):
    with path.open('rb') as stream:
        header = stream.read(26)
    channel_type = 6 if mode == 'RGBA' else 0
    if (len(header) != 26 or header[:8] != b'\x89PNG\r\n\x1a\n' or
            header[24] != 8 or header[25] != channel_type):
        raise ValueError(f'请输入 8 位 {mode} PNG，索引色和 16 位图请另存小样')
    with Image.open(path) as img:
        if img.mode != mode or getattr(img, 'n_frames', 1) != 1 or 'transparency' in img.info:
            raise ValueError('需要单帧且通道明确的 PNG')
        if img.getexif().get(274, 1) != 1:
            raise ValueError('请先统一像素方向')
        return img.copy(), img.info.get('icc_profile')


def positive(channel, threshold=0):
    return channel.point([255 if v > threshold else 0 for v in range(256)])


def largest_rgb_delta(a, b):
    red, green, blue = ImageChops.difference(a.convert('RGB'), b.convert('RGB')).split()
    return ImageChops.lighter(ImageChops.lighter(red, green), blue)


def summary(mask, ox, oy, guard):
    bbox = mask.getbbox()
    if bbox:
        x1, y1, x2, y2 = bbox
        bbox = [x1 + ox, y1 + oy, x2 + ox, y2 + oy]
    stats = {'pixels': mask.histogram()[255], 'bounds': bbox}
    if guard is not None:
        stats['protected_pixels'] = ImageChops.darker(mask, guard).histogram()[255]
    return stats


def composite(image, color):
    surface = Image.new('RGB', image.size, color)
    surface.paste(image, (0, 0), image.getchannel('A'))
    return surface


def inspect(a, b, guard, zone, tolerance, show):
    top_left = zone[:2]
    aa, ab = a.getchannel('A'), b.getchannel('A')
    overlap = positive(ImageChops.darker(aa, ab))
    rgb = positive(largest_rgb_delta(a, b), tolerance)
    coverage = positive(ImageChops.difference(aa, ab), tolerance)
    shared_rgb = ImageChops.darker(rgb, overlap)
    both_hidden = ImageOps.invert(positive(ImageChops.lighter(aa, ab)))
    results = {'sample': zone, 'tolerance': tolerance,
               'protected_area': guard.histogram()[255] if guard is not None else None}
    for name, mask in [('alpha', coverage),
                       ('alpha_decreased', positive(ImageChops.subtract(aa, ab), tolerance)),
                       ('alpha_increased', positive(ImageChops.subtract(ab, aa), tolerance)),
                       ('rgb_all', rgb), ('rgb_where_both_visible', shared_rgb),
                       ('rgb_where_both_hidden', ImageChops.darker(rgb, both_hidden)),
                       ('appeared', ImageChops.darker(positive(ab), ImageOps.invert(positive(aa)))),
                       ('vanished', ImageChops.darker(positive(aa), ImageOps.invert(positive(ab))))]:
        results[name] = summary(mask, *top_left, guard)
    rows = []
    for title, bg in [('dark', (21, 28, 44)), ('light', (245, 241, 230))]:
        left = composite(a, bg)
        right = composite(b, bg)
        delta = positive(largest_rgb_delta(left, right), tolerance)
        results[title] = summary(delta, *top_left, guard)
        if show:
            rows.append([left, right, ImageOps.colorize(delta, '#1a2738', '#ffb74b')])
    if show:
        diagram = Image.new('RGB', a.size, '#1a2738')
        diagram.paste('#30ccc3', mask=shared_rgb)
        diagram.paste('#ff7387', mask=coverage)
        diagram.paste('#c9a4ff', mask=ImageChops.darker(shared_rgb, coverage))
        rows.append([aa.convert('RGB'), ab.convert('RGB'), diagram])
    return results, rows


def sheet(rows, dest):
    if dest.suffix.lower() != '.png':
        raise ValueError('检查图文件名必须以 .png 结尾')
    w, h = rows[0][0].size
    scale = min(640 / w, 430 / h, 5)
    sw, sh = max(1, round(w * scale)), max(1, round(h * scale))
    cw = max(255, sw)
    rh = sh + 44
    canvas = Image.new('RGB', (3 * cw + 80, 3 * rh + 104), '#0e1625')
    draw = ImageDraw.Draw(canvas)
    try:
        large, small = ImageFont.truetype('msyh.ttc', 19), ImageFont.truetype('msyh.ttc', 15)
        cn = True
    except (OSError, TypeError):
        large = small = ImageFont.load_default()
        cn = False
    draw.text((20, 15), 'COSFUSION   /   透明边缘对照' if cn else 'COSFUSION   /   EDGE CHECK', font=large, fill='#edf4fa')
    titles = ['深色底', '浅色底', '透明度'] if cn else ['DARK', 'LIGHT', 'ALPHA']
    for j, title in enumerate(titles):
        for i, panel in enumerate(rows[j]):
            x, y = 20 + (cw + 20) * i, 52 + rh * j
            name = ('A   /   ' + title, 'B   /   ' + title, 'CHANGED' if j < 2 else 'CHANNELS')[i]
            if cn:
                name = ('原版   /   ' + title, '对比版   /   ' + title, '叠底后发生变化' if j < 2 else '通道变化')[i]
            draw.text((x,y), name, font=small, fill='#a2b6cf')
            method = Image.Resampling.NEAREST if scale >= 1 or i == 2 else Image.Resampling.LANCZOS
            canvas.paste(panel.resize((sw, sh), method), (x + (cw-sw)//2, y+26))
    x = 20
    for word, color, advance in [('VISIBLE CHANGE','#ffb74b',192), ('RGB','#30ccc3',98), ('ALPHA','#ff7387',117), ('BOTH','#c9a4ff',112)]:
        if cn:
            word = {'VISIBLE CHANGE':'叠底后有变化', 'RGB':'颜色', 'ALPHA':'透明度', 'BOTH':'二者均变'}[word]
        draw.rectangle((x,canvas.height-35,x+12,canvas.height-23),fill=color)
        draw.text((x+21,canvas.height-37),word,font=small,fill='#e3eafa')
        x += advance
    with dest.open('xb') as output:
        canvas.save(output, format='PNG')


def main():
    parser = argparse.ArgumentParser(prog='compare_cutouts.py', description='核对透明 PNG 的颜色与覆盖范围')
    parser.add_argument('a', type=Path)
    parser.add_argument('b', type=Path)
    parser.add_argument('--box', type=int, nargs=4, metavar=('X','Y','W','H'), help='裁出同一小块检查')
    parser.add_argument('--protect', type=Path, help='同画布 8 位灰度 PNG，非零位置计入保护区')
    parser.add_argument('--tolerance', type=int, default=0, help='允许的通道差值，默认 0')
    parser.add_argument('--sheet', type=Path, help='可选，新建检查图，不覆盖现有文件')
    args = parser.parse_args()
    if not 0 <= args.tolerance <= 255:
        parser.error('容差范围为 0 到 255')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            a, profile = load(args.a, 'RGBA')
            b, profile2 = load(args.b, 'RGBA')
            protection = load(args.protect, 'L')[0] if args.protect else None
        if a.size != b.size or (protection is not None and protection.size != a.size):
            raise ValueError('输入和保护区必须同尺寸、同位置')
        if profile != profile2:
            raise ValueError('ICC 不一致，请另存同配置的小样')
        width, height = a.size
        x,y,w,h = args.box or (0,0,width,height)
        if min(x,y) < 0 or min(w,h) < 1 or x+w > width or y+h > height:
            raise ValueError('采样框为空或在画布之外')
        region = (x,y,x+w,y+h)
        guard = positive(protection.crop(region)) if protection is not None else None
        result, rows = inspect(a.crop(region), b.crop(region), guard, region, args.tolerance, bool(args.sheet))
        result['canvas'] = [width,height]
        if args.sheet:
            sheet(rows,args.sheet)
        print(json.dumps(result,indent=2))
    except FileExistsError:
        print('已有同名检查图，请换一个新文件名', file=sys.stderr)
        return 1
    except (ValueError,OSError,SyntaxError,Image.DecompressionBombWarning,Image.DecompressionBombError) as exc:
        print(str(exc) if isinstance(exc,ValueError) else '检查 PNG、文件大小和读写位置', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
