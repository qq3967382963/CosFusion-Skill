# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only, region-by-region comparison of two registered display previews."""
import argparse
import io
import json
import math
import subprocess
import sys
import warnings
from pathlib import Path

from PIL import Image, ImageChops, ImageOps


def preview(filename, seconds):
    if not filename.is_file():
        raise ValueError('找不到输入文件')
    if seconds is not None:
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError('取帧秒数应为非负有限值')
        if filename.suffix.lower() not in {'.mp4', '.mov', '.mkv', '.webm'}:
            raise ValueError('只可从本地 MP4、MOV、MKV、WebM 取帧')
        cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error',
               '-protocol_whitelist', 'file', '-ss', f'{seconds:.6f}', '-i', str(filename.resolve()),
               '-an', '-sn', '-dn', '-frames:v', '1', '-pix_fmt', 'rgb24', '-c:v', 'png',
               '-f', 'image2pipe', '-']
        try:
            frame = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                   timeout=90, check=True).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError('取帧失败，请检查 FFmpeg、视频格式与时间位置') from exc
        if not frame:
            raise ValueError('指定位置没有画面')
        with Image.open(io.BytesIO(frame)) as still:
            return still.convert('RGB'), None
    with Image.open(filename) as src:
        if (src.format not in {'PNG', 'JPEG'} or src.mode not in {'RGB', 'L'} or
                'transparency' in src.info or getattr(src, 'n_frames', 1) != 1):
            raise ValueError('仅接受不透明的单帧 RGB 或灰度 PNG、JPEG 预览')
        if src.format == 'PNG':
            with filename.open('rb') as stream:
                if stream.read(25)[24:25] != b'\x08':
                    raise ValueError('请先另存 8 位 PNG 预览')
        profile = src.info.get('icc_profile')
        return ImageOps.exif_transpose(src).convert('RGB'), profile


def bounds(spec, size, relative):
    x, y, width, height = spec
    if not all(map(math.isfinite, spec)) or min(x, y) < 0 or min(width, height) <= 0:
        raise ValueError('采样框位置或大小无效')
    if not relative and any(not a.is_integer() for a in spec):
        raise ValueError('像素坐标须为整数，比例坐标请加 --relative')
    sx, sy = size if relative else (1, 1)
    if (x + width) > size[0] / sx + 1e-12 or (y + height) > size[1] / sy + 1e-12:
        raise ValueError('采样框不能越出图像')
    left, top = round(x * sx), round(y * sy)
    right, bottom = round((x + width) * sx), round((y + height) * sy)
    if left >= right or top >= bottom:
        raise ValueError('取整后的采样框没有像素')
    return left, top, right, bottom


def select_canvas(img, crop):
    if crop is None:
        return img
    return img.crop(bounds(crop, img.size, False))


def quantile(hist, percentage):
    goal = (sum(hist) * percentage + 99) // 100
    for value, count in enumerate(hist):
        goal -= count
        if goal <= 0:
            return value
    raise ValueError('没有可供统计的样本')


def describe(tile, level):
    # Display-referred proxy only. No linear-light or profile conversion.
    gray = tile.convert('L', (0.2126, 0.7152, 0.0722, 0))
    distribution = gray.histogram()
    count = tile.width * tile.height
    return {
        'rgb50': [quantile(channel.histogram(), 50) for channel in tile.split()],
        'y10': quantile(distribution, 10), 'y50': quantile(distribution, 50),
        'y90': quantile(distribution, 90),
        'bright_pct': round(100 * sum(distribution[level:]) / count, 3),
        'dark_pct': round(100 * sum(distribution[:11]) / count, 3),
    }


def comparison(a, b, rect, level, tolerance):
    first, second = a.crop(rect), b.crop(rect)
    dr, dg, db = ImageChops.difference(first, second).split()
    histogram = ImageChops.lighter(dr, ImageChops.lighter(dg, db)).histogram()
    count = sum(histogram)
    return {'bounds': rect, 'pixels': count, 'a': describe(first, level),
            'b': describe(second, level), 'peak_channel_delta': max(v for v,n in enumerate(histogram) if n),
            'changed_pixels': sum(histogram[tolerance + 1:]),
            'changed_pct': round(100 * sum(histogram[tolerance + 1:]) / count, 3)}


def main():
    cli = argparse.ArgumentParser(description='统计已对齐的小样或视频帧中发生变化的像素，输出 JSON。')
    cli.add_argument('before', type=Path)
    cli.add_argument('after', type=Path)
    cli.add_argument('--seconds', type=float, nargs=2, metavar=('A', 'B'),
                     help='比较两个本地 SDR 视频的指定秒数，需 FFmpeg。可重复传入同一视频')
    cli.add_argument('--crop-a', nargs=4, type=float, metavar=('X','Y','W','H'), help='取 A 的画布像素范围')
    cli.add_argument('--crop-b', nargs=4, type=float, metavar=('X','Y','W','H'), help='取 B 的画布像素范围')
    cli.add_argument('--box', nargs=4, action='append', type=float, metavar=('X','Y','W','H'),
                     help='左上角与宽高，可重复。默认全图')
    cli.add_argument('--relative', action='store_true', help='按整幅宽高的比例输入所有采样框')
    cli.add_argument('--bright', type=int, default=245, help='计入亮像素的灰度下限，默认 245')
    cli.add_argument('--tolerance', type=int, default=0, help='容许的最大单通道差值，默认 0')
    options = cli.parse_args()
    if not (0 <= options.bright <= 255 and 0 <= options.tolerance <= 255):
        cli.error('阈值应为 0 至 255 的整数')
    try:
        ta, tb = options.seconds or (None, None)
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            a, pa = preview(options.before, ta)
            b, pb = preview(options.after, tb)
            a = select_canvas(a, options.crop_a)
            b = select_canvas(b, options.crop_b)
        if a.size != b.size:
            raise ValueError('按照片方向校正后的尺寸不同，请先对位')
        if pa != pb:
            raise ValueError('两份预览的颜色配置不同，请先统一导出')
        boxes = ([bounds(spec, a.size, options.relative) for spec in options.box]
                 if options.box else [(0, 0, a.width, a.height)])
        result = [comparison(a, b, region, options.bright, options.tolerance) for region in boxes]
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as error:
        reason = str(error) if isinstance(error, ValueError) else '读取失败，检查格式、图像大小与本地权限'
        print(f'无法比较，{reason}', file=sys.stderr)
        return 1
    print(json.dumps({'size': a.size, 'bright_min': options.bright, 'tolerance': options.tolerance,
                      'regions': result}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
