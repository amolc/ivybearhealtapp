#!/usr/bin/env python3
import os
import re
import subprocess
import sys
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / 'docs' / 'userflow_diagrams.md'
SRC_DIR = ROOT / 'outputs' / 'diagrams' / 'src'
PNG_DIR = ROOT / 'outputs' / 'diagrams' / 'png'

def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '_', text)
    text = re.sub(r'_+', '_', text)
    return text.strip('_')

def parse_mermaid_blocks(md_text: str):
    lines = md_text.splitlines()
    blocks = []
    current_heading = None
    current_number = None
    i = 0
    while i < len(lines):
        line = lines[i]
        # Capture headings of the form "## 1) Title"
        m = re.match(r'^##\s+(\d+)\)\s+(.*)$', line)
        if m:
            current_number = int(m.group(1))
            current_heading = m.group(2).strip()
            i += 1
            continue
        # Start of mermaid code block
        if re.match(r'^```\s*mermaid\s*$', line):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].startswith('```'):
                code_lines.append(lines[i])
                i += 1
            # Skip closing ```
            if i < len(lines) and lines[i].startswith('```'):
                i += 1
            title = current_heading or f'Diagram {len(blocks)+1}'
            number = current_number or (len(blocks)+1)
            code = '\n'.join(code_lines).strip()
            # Compatibility: older Mermaid CLI expects 'graph' instead of 'flowchart'
            if code.startswith('flowchart '):
                code = code.replace('flowchart ', 'graph ', 1)
            # Sanitize labels to avoid parser issues with special characters
            def _sanitize_label(match):
                label = match.group(1)
                label = label.replace('&', 'and').replace('/', '-').replace('(', '').replace(')', '')
                return f"[{label}]"
            code = re.sub(r'\[(.*?)\]', _sanitize_label, code)
            # For sequence diagrams, sanitize message text after ':'
            if code.startswith('sequenceDiagram'):
                sanitized_lines = []
                for ln in code.splitlines():
                    # Normalize arrow syntax
                    ln = ln.replace('-->>', '->>')
                    if ':' in ln:
                        pre, post = ln.split(':', 1)
                        post = post.replace('%', ' percent ').replace('&', ' and ').replace('/', '-')
                        post = post.replace('+', ' plus ').replace(';', ' - ').replace('(', '').replace(')', '')
                        sanitized_lines.append(pre + ':' + post)
                    else:
                        sanitized_lines.append(ln)
                code = '\n'.join(sanitized_lines)
            blocks.append({
                'number': number,
                'title': title,
                'code': code
            })
            continue
        i += 1
    return blocks

def ensure_dirs():
    SRC_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)

def render_blocks(blocks):
    if shutil.which('mmdc') is None:
        print('ERROR: mermaid-cli (mmdc) not found. Install with: npm install -g @mermaid-js/mermaid-cli', file=sys.stderr)
        sys.exit(1)
    outputs = []
    for b in blocks:
        slug = slugify(b['title'])
        num = f"{b['number']:02d}"
        src_path = SRC_DIR / f"{num}_{slug}.mmd"
        png_path = PNG_DIR / f"{num}_{slug}.png"
        src_path.write_text(b['code'])
        # Render PNG
        cmd = ['mmdc', '-i', str(src_path), '-o', str(png_path), '-b', 'transparent']
        subprocess.run(cmd, check=True)
        outputs.append(str(png_path))
    return outputs

def main():
    if not DOC.exists():
        print(f"ERROR: {DOC} not found", file=sys.stderr)
        sys.exit(1)
    md_text = DOC.read_text()
    blocks = parse_mermaid_blocks(md_text)
    if not blocks:
        print('ERROR: No Mermaid blocks found in userflow_diagrams.md', file=sys.stderr)
        sys.exit(1)
    ensure_dirs()
    outputs = render_blocks(blocks)
    print('\n'.join(outputs))

if __name__ == '__main__':
    main()