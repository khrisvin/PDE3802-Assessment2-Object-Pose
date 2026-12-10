"""Non-destructive image audit for PDE3802 Group 09."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageOps

TARGETS = {'prince_box': 100, 'casio_box': 100, 'stapler': 100,
           'mixed': 60, 'background': 20}
EXTENSIONS = {'.jpg', '.jpeg', '.png'}


def contact_sheet(rows, output):
    # Multiple manageable pages rather than one enormous contact sheet.
    for start in range(0, len(rows), 40):
        batch = rows[start:start+40]
        canvas = Image.new('RGB', (1000, 8*160), 'white')
        draw = ImageDraw.Draw(canvas)
        for i, row in enumerate(batch):
            x, y = (i % 5)*200, (i // 5)*160
            try:
                with Image.open(row['path']) as im:
                    thumb = ImageOps.contain(im.convert('RGB'), (190, 126))
                    canvas.paste(thumb, (x+(200-thumb.width)//2, y))
            except Exception:
                draw.text((x+5, y+30), 'UNREADABLE', fill='red')
            draw.text((x+5, y+127), f"{start+i+1:03d} {row['folder']} S={row['sharpness']}", fill='black')
            draw.text((x+5, y+141), row['flags'][:29] or 'OK (automatic)', fill='red' if row['flags'] else 'black')
        canvas.crop((0, 0, 1000, ((len(batch)+4)//5)*160)).save(output/f'contact_{start//40+1:02d}.jpg', quality=90)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', type=Path, default=Path.home()/'PDE3802_Roboflow')
    parser.add_argument('--output', type=Path, default=Path.home()/'PDE3802_Quality_Report')
    parser.add_argument('--sharp-min', type=float, default=60)
    args = parser.parse_args()
    root, output = args.dataset.resolve(), args.output.resolve()
    if not root.is_dir():
        parser.error(f'Dataset not found: {root}')
    if output == root or root in output.parents:
        parser.error('Keep the report outside the image dataset.')
    output.mkdir(parents=True, exist_ok=True)
    rows, seen, counts, flags_count = [], {}, Counter(), Counter()
    for folder, target in TARGETS.items():
        files = sorted(p for p in (root/folder).rglob('*') if p.is_file() and p.suffix.lower() in EXTENSIONS)
        counts[folder] = len(files)
        for p in files:
            flags = []
            row = dict(folder=folder, file=str(p.relative_to(root)), path=str(p), width='', height='', sharpness='', brightness='', duplicate_of='', flags='')
            try:
                data = p.read_bytes()
                image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
                if image is None:
                    raise ValueError('Cannot decode image')
                h, w = image.shape[:2]
                row.update(width=w, height=h)
                if (w,h) != (640,480): flags.append('wrong_resolution')
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                sharp = float(cv2.Laplacian(gray, cv2.CV_64F).var())
                bright = float(gray.mean())
                row.update(sharpness=round(sharp,2), brightness=round(bright,2))
                if sharp < args.sharp_min: flags.append('low_sharpness')
                if bright < 35: flags.append('dark')
                if bright > 225: flags.append('bright')
                # Hash decoded pixels for exact image duplicates, even if metadata differs.
                digest = hashlib.sha256(str(image.shape).encode()+image.tobytes()).hexdigest()
                if digest in seen:
                    flags.append('exact_pixel_duplicate')
                    row['duplicate_of'] = seen[digest]
                else:
                    seen[digest] = row['file']
            except Exception:
                flags.append('unreadable')
            row['flags'] = ';'.join(flags)
            flags_count.update(flags)
            rows.append(row)
    fields = ['folder','file','width','height','sharpness','brightness','duplicate_of','flags']
    with (output/'image_audit.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    flagged = sum(bool(r['flags']) for r in rows)
    lines = ['PDE3802 dataset quality audit', '', 'Folder counts:']
    lines += [f'{n}: {counts[n]}/{t}' for n,t in TARGETS.items()]
    lines += [f'TOTAL: {len(rows)}/380', '', f'Flagged images: {flagged}', f'No automatic flags: {len(rows)-flagged}']
    lines += [f'{f}: {flags_count[f]}' for f in ('unreadable','wrong_resolution','exact_pixel_duplicate','low_sharpness','dark','bright')]
    lines += ['', f'Sharpness threshold: {args.sharp_min}', 'Brightness flags: grayscale mean below 35 or above 225.', 'Flags are review candidates, not automatic rejection criteria.', 'Visual review still required: object focus, near duplicates, keypoint visibility, diversity, background contents and leakage across dataset splits.', 'No input images modified or deleted.']
    (output/'summary.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    contact_sheet(rows, output)
    print('\n'.join(lines))
    print(f'\nReports: {output}')


if __name__ == '__main__':
    main()
