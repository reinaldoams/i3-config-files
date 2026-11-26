"""Apply a small optical baseline correction to text, preserving icon glyphs."""
import html
import re

PARTS = re.compile(r'(<[^>]+>)')
TEXT = re.compile(r'[\w\s.,:%/()\[\]—–+!?&;=\-]+', re.UNICODE)


def align_blocks(blocks):
    for block in blocks:
        for field in ('full_text', 'short_text'):
            value = block.get(field)
            if not value or 'rise=' in value:
                continue
            if block.get('markup') != 'pango':
                value = html.escape(value)
            parts = PARTS.split(value)
            for i in range(0, len(parts), 2):
                parts[i] = TEXT.sub(
                    lambda m: '<span rise="2048">' + m[0] + '</span>'
                    if any(c.isalnum() or c in '[]' for c in m[0]) else m[0], parts[i])
            value = ''.join(parts)
            block[field] = value
        block['markup'] = 'pango'
    return blocks
