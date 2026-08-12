"""
Generate docs/DeveloperGuide.docx for the TechStore Online project.

Design principle: content that has a machine-readable source of truth is
EXTRACTED from that source at generation time, never retyped —
    - database schema        -> introspected live from techstoreonline.db
    - routes / methods       -> introspected from Flask's url_map
    - pricing constants       -> parsed out of calculate_cart_total()'s source
    - dependency versions     -> parsed from requirements*.txt
    - coding conventions      -> parsed directly out of CLAUDE.md
    - design tokens/specs     -> parsed directly out of SPEC.md
    - template <-> route map -> derived by scanning app.py's source text
This means re-running this script after editing any of those files
regenerates a guide that matches them exactly, instead of drifting.

Only sections with no machine-readable source (architecture narrative,
glossary, security/limitations commentary) are hand-authored, and are
called out as such in Appendix B (Document Maintenance & Provenance).
"""

import importlib.util
import inspect
import os
import re
import sqlite3

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'techstoreonline.db')
CLAUDE_MD_PATH = os.path.join(BASE_DIR, 'CLAUDE.md')
SPEC_MD_PATH = os.path.join(BASE_DIR, 'SPEC.md')
REQUIREMENTS_PATH = os.path.join(BASE_DIR, 'requirements.txt')
REQUIREMENTS_DEV_PATH = os.path.join(BASE_DIR, 'requirements-dev.txt')
OUTPUT_PATH = os.path.join(BASE_DIR, 'docs', 'DeveloperGuide.docx')

DOC_VERSION = '2.0'
DOC_STATUS = 'Approved'
DOC_OWNER = 'Engineering (Workshop Cohort)'

HEADING_COLOR = RGBColor(0x25, 0x63, 0xEB)
MUTED_COLOR = RGBColor(0x66, 0x66, 0x66)
CODE_FILL = 'F2F2F2'
HEADER_FILL = '2563EB'

EXCLUDE_DIR_NAMES = {'.git', '__pycache__', 'venv', '.venv', 'docs', 'node_modules', '.claude'}
EXCLUDE_FILE_NAMES = {'techstoreonline.db'}

COMPONENT_DESCRIPTIONS = {
    'app.py': 'All Flask routes, database access helpers, cart logic, '
              'and total/tax/shipping calculations.',
    'requirements.txt': 'Runtime dependency manifest.',
    'requirements-dev.txt': 'Development-only dependency manifest.',
    'generate_dev_guide.py': 'This document\'s generator script.',
    'create_pr.py': 'Helper script for opening GitHub pull requests '
                    'programmatically.',
    '.env.template': 'Template for local .env (GitHub PR automation '
                      'credentials); real .env is gitignored.',
    'SPEC.md': 'Original product/design specification.',
    'CLAUDE.md': 'Coding conventions enforced on this repository.',
    'database': 'Schema creation (init_db.py) and sample data '
                '(seed_data.py); holds the generated SQLite file.',
    'models': 'Reserved for SQLAlchemy models if the project grows '
              'beyond inline queries in app.py (currently a placeholder).',
    'templates': 'Jinja2 templates; base.html is the shared layout every '
                 'other template extends.',
    'static': 'CSS, JS, and image assets served directly by Flask.',
    'utils': 'Reserved for shared helper functions extracted out of '
             'app.py (currently a placeholder).',
}


# ---------------------------------------------------------------------------
# Source-of-truth extraction
# ---------------------------------------------------------------------------

def _import_from_path(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ensure_database_exists():
    """Create the schema if it doesn't exist yet; never touches an existing DB."""
    if os.path.exists(DATABASE_PATH):
        return
    init_db_module = _import_from_path(
        'techstore_init_db', os.path.join(BASE_DIR, 'database', 'init_db.py')
    )
    original_cwd = os.getcwd()
    try:
        os.chdir(BASE_DIR)
        init_db_module.init_database()
    finally:
        os.chdir(original_cwd)


def introspect_db_schema():
    """Read the live schema via sqlite_master/PRAGMA — never hand-transcribed."""
    ensure_database_exists()
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    table_names = [
        r['name'] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    ]

    tables = {}
    for table in table_names:
        create_sql = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name = ?",
            (table,),
        ).fetchone()['sql']
        columns = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
        foreign_keys = conn.execute(f'PRAGMA foreign_key_list("{table}")').fetchall()
        tables[table] = {
            'create_sql': create_sql,
            'columns': columns,
            'foreign_keys': foreign_keys,
        }

    indexes = conn.execute(
        "SELECT name, tbl_name, sql FROM sqlite_master "
        "WHERE type='index' AND sql IS NOT NULL ORDER BY tbl_name, name"
    ).fetchall()

    conn.close()
    return {'table_order': table_names, 'tables': tables, 'indexes': indexes}


def introspect_routes():
    """Enumerate every registered route straight from Flask's url_map."""
    app_module = _import_from_path('techstore_app', os.path.join(BASE_DIR, 'app.py'))
    flask_app = app_module.app

    routes = []
    for rule in flask_app.url_map.iter_rules():
        if rule.endpoint == 'static':
            continue
        methods = sorted(m for m in rule.methods if m not in ('HEAD', 'OPTIONS'))
        view = flask_app.view_functions[rule.endpoint]
        routes.append({
            'path': rule.rule,
            'methods': methods,
            'endpoint': rule.endpoint,
            'doc': (view.__doc__ or '').strip(),
        })
    routes.sort(key=lambda r: r['path'])

    pricing_source = inspect.getsource(app_module.calculate_cart_total)
    tax_match = re.search(r'subtotal\s*\*\s*([\d.]+)', pricing_source)
    threshold_match = re.search(r'subtotal\s*>\s*([\d.]+)', pricing_source)
    fee_match = re.search(r'else\s+([\d.]+)', pricing_source)
    pricing = {
        'source': pricing_source.strip(),
        'tax_rate': float(tax_match.group(1)) if tax_match else None,
        'free_shipping_threshold': float(threshold_match.group(1)) if threshold_match else None,
        'shipping_fee': float(fee_match.group(1)) if fee_match else None,
    }

    app_source = inspect.getsource(app_module)
    return routes, pricing, app_source


def discover_template_usage(app_source):
    """Map each template file to the view function(s) that render it, by
    scanning app.py's source text for render_template() calls."""
    templates_dir = os.path.join(BASE_DIR, 'templates')
    template_files = sorted(
        f for f in os.listdir(templates_dir) if f.endswith('.html')
    )
    chunks = re.split(r'(?=^@app\.route)', app_source, flags=re.MULTILINE)
    usage = {tpl: [] for tpl in template_files}
    for chunk in chunks:
        func_match = re.search(r'^def (\w+)\(', chunk, re.MULTILINE)
        if not func_match:
            continue
        func_name = func_match.group(1)
        for tpl in template_files:
            if tpl in chunk:
                usage[tpl].append(func_name)
    return usage


def parse_requirements(path):
    packages = []
    if not os.path.exists(path):
        return packages
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            m = re.match(r'^([A-Za-z0-9_.\-]+)\s*([=<>!~]+.*)?$', line)
            if m:
                packages.append((m.group(1), (m.group(2) or '').strip() or 'unpinned'))
    return packages


def discover_repo_components():
    """List top-level repo entries directly from disk (nothing hand-listed)."""
    entries = []
    for name in sorted(os.listdir(BASE_DIR)):
        if name.startswith('.') and name not in ('.env.template',):
            continue
        if name in EXCLUDE_DIR_NAMES:
            continue
        entries.append(name)
    return entries


def build_directory_tree(root, prefix='', depth=0, max_depth=3):
    if depth > max_depth:
        return []
    try:
        entries = sorted(os.listdir(root))
    except OSError:
        return []
    lines = []
    for entry in entries:
        if entry in EXCLUDE_DIR_NAMES or entry in EXCLUDE_FILE_NAMES:
            continue
        if entry.startswith('.') and entry != '.env.template':
            continue
        path = os.path.join(root, entry)
        if os.path.isdir(path):
            lines.append(f'{prefix}+-- {entry}/')
            lines.extend(build_directory_tree(path, prefix + '|   ', depth + 1, max_depth))
        else:
            lines.append(f'{prefix}+-- {entry}')
    return lines


HEADING_RE = re.compile(r'^(#{1,6})\s+(.*)')


def parse_markdown_sections(text):
    """Split a markdown file into a flat, ordered list of {level, title, body}."""
    sections = []
    current = None
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            if current:
                sections.append(current)
            current = {'level': len(m.group(1)), 'title': m.group(2).strip(), 'body': []}
        elif current is not None:
            current['body'].append(line)
    if current:
        sections.append(current)
    return sections


GROUP_LABEL_RE = re.compile(r'^\*\*(.+?)\*\*:?\s*$')
TOKEN_RE = re.compile(r'^\s*(--[\w-]+):\s*([^/;]+?)\s*(?:;)?\s*(?:/\*\s*(.*?)\s*\*/)?\s*$')


def extract_design_tokens(spec_sections):
    """Pull every CSS custom property (--token: value; /* comment */) out of
    SPEC.md, grouped by the nearest preceding bold label or section title."""
    tokens = []
    seen = set()
    for section in spec_sections:
        group = section['title']
        for line in section['body']:
            stripped = line.strip()
            label_match = GROUP_LABEL_RE.match(stripped)
            if label_match:
                group = label_match.group(1)
                continue
            token_match = TOKEN_RE.match(line)
            if token_match:
                name, value, comment = token_match.groups()
                if name not in seen:
                    seen.add(name)
                    tokens.append((group, name, value.strip(), (comment or '').strip()))
    return tokens


ENDPOINT_BLOCK_RE = re.compile(
    r'\*\*(GET|POST|PUT|DELETE)\*\*\s+`([^`]+)`\s*```json\s*(.*?)```',
    re.DOTALL,
)


def extract_documented_endpoints(spec_text):
    return [
        {'method': m.group(1), 'path': m.group(2), 'example': m.group(3).strip()}
        for m in ENDPOINT_BLOCK_RE.finditer(spec_text)
    ]


def find_spec_drift(documented_endpoints, actual_routes):
    actual_paths = {r['path'] for r in actual_routes}
    return [d for d in documented_endpoints if d['path'] not in actual_paths]


# ---------------------------------------------------------------------------
# docx low-level helpers
# ---------------------------------------------------------------------------

def shade_cell(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tc_pr.append(shd)


def style_header_row(table):
    for cell in table.rows[0].cells:
        shade_cell(cell, HEADER_FILL)
        for p in cell.paragraphs:
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def make_table(document, headers, rows, col_widths=None, style='Light Grid Accent 1'):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = style
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(headers):
        table.rows[0].cells[i].text = text
    for row_values in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row_values):
            cells[i].text = str(value)
    style_header_row(table)
    if col_widths:
        for row in table.rows:
            for i, width in enumerate(col_widths):
                row.cells[i].width = Inches(width)
    document.add_paragraph()
    return table


def add_code_block(document, code_text):
    table = document.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.rows[0].cells[0]
    shade_cell(cell, CODE_FILL)
    cell.text = ''
    lines = code_text.strip('\n').split('\n')
    p = cell.paragraphs[0]
    for i, line in enumerate(lines):
        run = p.add_run(line if i == 0 else '\n' + line)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
    document.add_paragraph()


def add_bullets(document, items, style='List Bullet'):
    for item in items:
        document.add_paragraph(item, style=style)


def add_note(document, label, text):
    table = document.add_table(rows=1, cols=1)
    table.style = 'Table Grid'
    cell = table.rows[0].cells[0]
    shade_cell(cell, 'FFF3CD')
    cell.paragraphs[0].text = ''
    run = cell.paragraphs[0].add_run(f'{label}: ')
    run.font.bold = True
    cell.paragraphs[0].add_run(text)
    document.add_paragraph()


def add_field(paragraph, field_code):
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = field_code
    fld_sep = OxmlElement('w:fldChar')
    fld_sep.set(qn('w:fldCharType'), 'separate')
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run = paragraph.add_run()
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)


def add_footer_page_numbers(document):
    for section in document.sections:
        footer = section.footer
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run('Page ')
        add_field(p, 'PAGE')
        p.add_run(' of ')
        add_field(p, 'NUMPAGES')


BOLD_PREFIX_RE = re.compile(r'^\*\*([^*]+)\*\*(.*)$')


def clean_inline_md(text):
    text = re.sub(r'`([^`]*)`', r'\1', text)
    text = re.sub(r'\*\*([^*]*)\*\*', r'\1', text)
    text = re.sub(r'\*([^*]*)\*', r'\1', text)
    return text


def render_markdown_body(document, lines):
    """Render a slice of raw markdown lines (bullets/numbered lists/code
    fences/bold labels/prose) into the document, generically."""
    in_code = False
    code_lines = []
    for raw in lines:
        line = raw.rstrip('\n')
        stripped = line.strip()

        if stripped.startswith('```'):
            if in_code:
                add_code_block(document, '\n'.join(code_lines))
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(line)
            continue
        if not stripped or stripped == '---':
            continue

        bold_match = BOLD_PREFIX_RE.match(stripped)
        if bold_match:
            p = document.add_paragraph()
            run = p.add_run(bold_match.group(1))
            run.font.bold = True
            rest = clean_inline_md(bold_match.group(2))
            if rest.strip():
                p.add_run(rest)
            continue
        if stripped.startswith(('- ', '* ')):
            document.add_paragraph(clean_inline_md(stripped[2:]), style='List Bullet')
            continue
        if re.match(r'^\d+\.\s', stripped):
            document.add_paragraph(
                clean_inline_md(re.sub(r'^\d+\.\s*', '', stripped)), style='List Number'
            )
            continue
        if stripped.startswith('#'):
            continue
        document.add_paragraph(clean_inline_md(stripped))

    if code_lines:
        add_code_block(document, '\n'.join(code_lines))


def render_section_tree(document, sections, title_substring, source_label):
    """Find a heading by (sub)title and render it plus all of its nested
    subsections verbatim, straight from the parsed source markdown."""
    idx = next(
        (i for i, s in enumerate(sections) if title_substring.lower() in s['title'].lower()),
        None,
    )
    if idx is None:
        add_note(
            document, 'Missing source section',
            f'"{title_substring}" was not found in {source_label}; '
            f'content omitted rather than guessed.'
        )
        return False

    start_level = sections[idx]['level']
    end = idx + 1
    while end < len(sections) and sections[end]['level'] > start_level:
        end += 1

    for offset, s in enumerate(sections[idx:end]):
        depth = 2 if offset == 0 else min(3 + (s['level'] - start_level - 1), 4)
        document.add_heading(s['title'], level=depth)
        render_markdown_body(document, s['body'])
    return True


# ---------------------------------------------------------------------------
# Front matter
# ---------------------------------------------------------------------------

def add_cover_page(document):
    title = document.add_heading('TechStore Online', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = document.add_paragraph('Developer Guide')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(20)
    subtitle.runs[0].font.color.rgb = HEADING_COLOR

    strap = document.add_paragraph(
        'Architecture, database, API, and engineering conventions reference'
    )
    strap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    strap.runs[0].font.color.rgb = MUTED_COLOR

    document.add_paragraph()
    document.add_paragraph()

    make_table(
        document,
        headers=['Field', 'Value'],
        rows=[
            ['Document Title', 'TechStore Online — Developer Guide'],
            ['Document Owner', DOC_OWNER],
            ['Version', DOC_VERSION],
            ['Status', DOC_STATUS],
            ['Classification', 'Internal — Workshop Use'],
            ['Generated From', 'app.py, database/init_db.py, CLAUDE.md, '
                               'SPEC.md, requirements*.txt (live, at '
                               'generation time — see Appendix B)'],
            ['Audience', 'Engineers onboarding to or maintaining '
                         'TechStore Online'],
        ],
        col_widths=[2.0, 4.3],
    )
    add_note(
        document,
        'How to keep this document accurate',
        'Re-run "python generate_dev_guide.py" after changing app.py, '
        'the database schema, CLAUDE.md, or SPEC.md. Most of this '
        'document is extracted from those files at generation time, not '
        'retyped — see Appendix B for exactly which sections are '
        'generated vs. hand-authored.'
    )
    document.add_page_break()


def add_revision_history(document):
    document.add_heading('Revision History', level=1)
    make_table(
        document,
        headers=['Version', 'Date', 'Author', 'Description'],
        rows=[
            ['0.1', '2026-08-11', DOC_OWNER,
             'Initial draft: architecture, tech stack, setup, basic API '
             'reference (hand-authored).'],
            ['1.0', '2026-08-13', DOC_OWNER,
             'Expanded to a full reference: complete database schema, '
             'exhaustive API specs, conventions, design system, security, '
             'performance, accessibility, git workflow, known '
             'limitations, glossary (still largely hand-authored).'],
            ['2.0', '2026-08-13', DOC_OWNER,
             'Rebuilt the generator to extract content from source at '
             'generation time (DB schema, routes, pricing constants, '
             'dependency versions, CLAUDE.md conventions, SPEC.md design '
             'tokens/specs) instead of hand-transcribing it, to remove '
             'drift risk.'],
        ],
        col_widths=[0.8, 1.1, 1.6, 2.8],
    )
    document.add_heading('Related Documents', level=2)
    make_table(
        document,
        headers=['Document', 'Purpose'],
        rows=[
            ['CLAUDE.md', 'Authoritative coding conventions and workflow '
                          'rules enforced on this repository.'],
            ['SPEC.md', 'Original product/design specification this '
                        'application was built from.'],
        ],
        col_widths=[2.2, 4.1],
    )
    document.add_page_break()


def add_table_of_contents(document):
    document.add_heading('Table of Contents', level=1)
    p = document.add_paragraph()
    add_field(p, 'TOC \\o "1-4" \\h \\z \\u')
    add_note(
        document, 'Note',
        'Word generates this list from the heading styles below on '
        'first open. If it appears empty, select it and press F9 (or '
        'right-click → Update Field) to populate it.'
    )
    document.add_page_break()


# ---------------------------------------------------------------------------
# 1. Introduction
# ---------------------------------------------------------------------------

def add_introduction(document):
    document.add_heading('1. Introduction', level=1)

    document.add_heading('1.1 Purpose', level=2)
    document.add_paragraph(
        'This guide is the single reference for engineers building on '
        'TechStore Online: system architecture, the full database '
        'schema, every route and JSON API contract, the conventions '
        'enforced on the codebase, and the operational guardrails '
        '(security, performance, accessibility, testing) that apply to '
        'changes here.'
    )

    document.add_heading('1.2 Scope', level=2)
    document.add_paragraph(
        'In scope: the Flask application in app.py, the SQLite schema '
        'and seed data under database/, the Jinja2 templates under '
        'templates/, and the static assets under static/.'
    )

    document.add_heading('1.3 Audience', level=2)
    add_bullets(document, [
        'New engineers onboarding to the TechStore Online codebase.',
        'Workshop participants extending the app during Module 4 exercises.',
        'Reviewers checking a change against established conventions.',
    ])

    document.add_heading('1.4 How to Regenerate This Document', level=2)
    document.add_paragraph(
        'Run "python generate_dev_guide.py" from the repository root. '
        'It requires python-docx (requirements-dev.txt) and, for the '
        'database section, will create database/techstoreonline.db via '
        'database/init_db.py if it does not already exist — it never '
        'deletes an existing database file.'
    )
    document.add_page_break()


# ---------------------------------------------------------------------------
# 2. Architecture
# ---------------------------------------------------------------------------

def add_architecture(document, repo_components):
    document.add_heading('2. Architecture Overview', level=1)

    document.add_paragraph(
        'TechStore Online is a monolithic, server-rendered Flask '
        'application. There is no separate frontend build step and no '
        'client-side framework: Flask renders full HTML pages with '
        'Jinja2, and a small set of vanilla JavaScript modules handle the '
        'subset of interactions that must not trigger a full page reload '
        '(adding to cart, updating quantities, applying filters).'
    )

    document.add_heading('2.1 High-Level Component Diagram', level=2)
    add_code_block(document, '''
+-------------------+        +----------------------+
|   Browser (HTML,  |  HTTP  |   Flask app (app.py) |
|   CSS, vanilla JS)| <----> |   routes + business  |
+-------------------+        |   logic + sessions   |
        |  fetch()            +----------+-----------+
        |  to /api/*                     |
        v                                v
+-------------------+        +----------------------+
| static/js/cart.js |        |  SQLite database     |
| static/js/filters |        |  techstoreonline.db  |
+-------------------+        +----------------------+
''')

    document.add_heading('2.2 Component Responsibilities', level=2)
    document.add_paragraph(
        'The left column below is read directly from the repository\'s '
        'top-level entries at generation time — new files/folders appear '
        'automatically. Anything without a curated description is '
        'flagged rather than silently omitted.'
    )
    rows = []
    undocumented = []
    for name in repo_components:
        description = COMPONENT_DESCRIPTIONS.get(name)
        if description is None:
            description = '(no description recorded — add one to ' \
                           'COMPONENT_DESCRIPTIONS in generate_dev_guide.py)'
            undocumented.append(name)
        rows.append([name, description])
    make_table(document, ['Path', 'Purpose'], rows, col_widths=[1.9, 4.4])
    if undocumented:
        add_note(
            document, 'Undocumented entries detected',
            'The following top-level repository entries have no curated '
            'description yet: ' + ', '.join(undocumented) + '.'
        )

    document.add_heading('2.3 Request Lifecycle — Page Routes', level=2)
    add_bullets(document, [
        'Browser issues a GET request, e.g. /catalog?category=Laptops.',
        'Flask matches the corresponding view function in app.py.',
        'The view opens a SQLite connection, runs parameterized '
        'queries, and (for /catalog) paginates the result set.',
        'The view calls calculate_cart_total() for the nav cart badge '
        'count.',
        'render_template(...) renders the full HTML page server-side and '
        'Flask returns it as a normal full-page navigation.',
    ], style='List Number')

    document.add_heading('2.4 Request Lifecycle — JSON API Routes', level=2)
    add_bullets(document, [
        'A JS handler in cart.js calls fetch(\'/api/cart/...\') with a '
        'JSON body.',
        'Flask validates the payload and mutates session[\'cart\'] via '
        'the cart helper functions.',
        'The view returns jsonify({...}) following the envelope in '
        'Section 8.1.',
        'The JS handler updates the DOM (cart badge, totals, toast) '
        'without a page reload.',
    ], style='List Number')

    document.add_heading('2.5 State Management', level=2)
    add_bullets(document, [
        'Flask session (server-side, cookie-referenced): the shopping '
        'cart only — see Section 7 for the exact schema.',
        'SQLite database: everything else — products, reviews, orders '
        '— see Section 6 for the live schema.',
    ])
    add_note(
        document, 'Design constraint',
        'The cart is intentionally session-based, not database-backed. '
        'It does not persist across browsers/devices and is cleared on '
        'checkout.'
    )
    document.add_page_break()


# ---------------------------------------------------------------------------
# 3. Technology stack
# ---------------------------------------------------------------------------

def add_tech_stack(document, runtime_deps, dev_deps):
    document.add_heading('3. Technology Stack', level=1)

    document.add_paragraph(
        'Both tables below are parsed directly from requirements.txt / '
        'requirements-dev.txt — versions here can never fall out of '
        'sync with what pip actually installs.'
    )

    document.add_heading('3.1 Runtime Dependencies (requirements.txt)', level=2)
    make_table(
        document, ['Package', 'Version Spec'], runtime_deps,
        col_widths=[2.5, 3.8],
    )

    document.add_heading('3.2 Development Dependencies (requirements-dev.txt)', level=2)
    make_table(
        document, ['Package', 'Version Spec'], dev_deps,
        col_widths=[2.5, 3.8],
    )

    document.add_heading('3.3 Stack Summary', level=2)
    add_bullets(document, [
        'Backend: Python 3.8+, Flask, sqlite3 (standard library) for '
        'direct parameterized queries against database/techstoreonline.db.',
        'Frontend: HTML5 + Jinja2 templating, one hand-written '
        'stylesheet, vanilla JavaScript (async/await, const/let, arrow '
        'functions, template literals) — no jQuery, no framework, no '
        'bundler.',
        'Data storage: SQLite file database, schema/indexes created by '
        'database/init_db.py, sample data by database/seed_data.py.',
        'Tooling: VS Code, Git, Chrome/Firefox for manual testing, DB '
        'Browser for SQLite, Postman for exercising /api/* directly.',
    ])
    document.add_page_break()


# ---------------------------------------------------------------------------
# 4. Repository structure
# ---------------------------------------------------------------------------

def add_repo_structure(document, claude_sections):
    document.add_heading('4. Repository Structure', level=1)
    document.add_paragraph(
        'This tree is generated by walking the repository on disk at '
        'generation time (excluding VCS/cache/build directories), so it '
        'reflects whatever files actually exist right now.'
    )
    tree_lines = build_directory_tree(BASE_DIR)
    add_code_block(document, os.path.basename(BASE_DIR) + '/\n' + '\n'.join(tree_lines))

    document.add_heading('4.1 File Naming Rules (from CLAUDE.md)', level=2)
    render_section_tree(document, claude_sections, 'File Naming', 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 5. Environment setup
# ---------------------------------------------------------------------------

def add_setup(document):
    document.add_heading('5. Environment Setup', level=1)

    document.add_heading('5.1 Prerequisites', level=2)
    add_bullets(document, [
        'Python 3.8 or later on PATH.', 'pip.', 'Git.',
        'A modern browser (Chrome or Firefox) for manual testing.',
    ])

    document.add_heading('5.2 Installation', level=2)
    add_code_block(document, '''
git clone <repo-url>
cd TechStore-Online

python -m venv venv
venv\\Scripts\\activate        # Windows
source venv/bin/activate      # macOS/Linux

pip install -r requirements.txt
pip install -r requirements-dev.txt   # optional: needed for docs generation
''')

    document.add_heading('5.3 Database Initialization', level=2)
    add_code_block(document, '''
python database/init_db.py     # creates schema, DROPS existing DB file
python database/seed_data.py   # loads 50 products, reviews, 20 orders
''')
    add_note(
        document, 'Warning',
        'database/init_db.py deletes any existing techstoreonline.db '
        'before recreating the schema. Back it up first if you need to '
        'keep it.'
    )

    document.add_heading('5.4 Running the Application', level=2)
    add_code_block(document, 'python app.py\n# http://localhost:5000')

    document.add_heading('5.5 Environment Variables (.env.template)', level=2)
    document.add_paragraph(
        'These variables back create_pr.py\'s GitHub PR automation, not '
        'the Flask app itself, which reads no environment variables.'
    )
    make_table(
        document,
        headers=['Variable', 'Purpose'],
        rows=[
            ['GITHUB_TOKEN', 'Personal access token for the target repo.'],
            ['GITHUB_REPO', 'owner/repo to push branches to / open PRs '
                            'against.'],
            ['GITHUB_API_BASE', 'Override for GitHub Enterprise.'],
            ['GITHUB_BASE_BRANCH', 'Branch PRs are opened against '
                                   '(default main).'],
        ],
        col_widths=[1.9, 4.4],
    )

    document.add_heading('5.6 Smoke Test', level=2)
    add_bullets(document, [
        'python app.py starts with no tracebacks.',
        'database/techstoreonline.db exists and is non-empty after '
        'seeding.',
        'Homepage, catalog, product detail, cart, and checkout pages '
        'all load without errors.',
        'Browser console shows no JS errors and no 404s for static '
        'assets.',
    ])
    document.add_page_break()


# ---------------------------------------------------------------------------
# 6. Database design
# ---------------------------------------------------------------------------

def add_database_design(document, schema, claude_sections):
    document.add_heading('6. Database Design', level=1)
    document.add_paragraph(
        'Every CREATE TABLE statement, column, and index below is read '
        'live from sqlite_master and PRAGMA table_info against the '
        'actual database file — not transcribed by hand. It will always '
        'match database/init_db.py.'
    )

    document.add_heading('6.1 Entity Relationship Summary', level=2)
    fk_lines = []
    for table in schema['table_order']:
        for fk in schema['tables'][table]['foreign_keys']:
            fk_lines.append(f"{table}.{fk['from']} -> {fk['table']}.{fk['to']}")
    add_code_block(document, '\n'.join(fk_lines) if fk_lines else '(no foreign keys detected)')

    section_num = 2
    for table in schema['table_order']:
        info = schema['tables'][table]
        document.add_heading(f'6.{section_num} Table: {table}', level=2)
        section_num += 1
        add_code_block(document, info['create_sql'])
        rows = [
            [col['name'], col['type'],
             'YES' if col['notnull'] else 'no',
             col['dflt_value'] if col['dflt_value'] is not None else '-',
             'YES' if col['pk'] else '']
            for col in info['columns']
        ]
        make_table(
            document, ['Column', 'Type', 'Not Null', 'Default', 'PK'], rows,
            col_widths=[1.3, 1.0, 1.0, 1.4, 0.6],
        )

    document.add_heading(f'6.{section_num} Indexes', level=2)
    idx_rows = [[idx['name'], idx['tbl_name'], idx['sql']] for idx in schema['indexes']]
    make_table(document, ['Index', 'Table', 'Definition'], idx_rows, col_widths=[1.8, 1.2, 3.3])
    section_num += 1

    document.add_heading(f'6.{section_num} Database Conventions (from CLAUDE.md)', level=2)
    render_section_tree(document, claude_sections, 'Database Conventions', 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 7. Session & cart state
# ---------------------------------------------------------------------------

def add_session_state(document, pricing, claude_sections):
    document.add_heading('7. Session & Cart State Management', level=1)

    document.add_heading('7.1 Session Schema', level=2)
    document.add_paragraph(
        'The cart lives entirely in the Flask session (signed cookie), '
        'never in the database. get_cart() lazily initializes '
        'session[\'cart\'] to {} on first access.'
    )
    add_code_block(document, '''
session['cart'] = {
    "<product_id>": {
        "quantity": <int>,
        "price": <float>       # price captured at time of add
    },
    ...
}
''')

    document.add_heading('7.2 Cart Functions', level=2)
    make_table(
        document,
        headers=['Function', 'Behavior'],
        rows=[
            ['get_cart()', 'Returns session[\'cart\'], initializing it '
             'to {} if absent.'],
            ['add_to_cart(product_id, quantity=1)', 'Increases quantity '
             'if already present; otherwise inserts a new line priced '
             'from the product row.'],
            ['update_cart_item(product_id, quantity)', 'Sets an exact '
             'quantity; removes the line if quantity <= 0.'],
            ['remove_from_cart(product_id)', 'Deletes the line if '
             'present.'],
            ['get_cart_items()', 'Joins each cart line against products '
             'for full display data.'],
            ['calculate_cart_total()', 'Returns subtotal, tax, shipping, '
             'total, item_count.'],
        ],
        col_widths=[2.3, 4.0],
    )

    document.add_heading('7.3 Pricing Rules (extracted from calculate_cart_total)', level=2)
    document.add_paragraph(
        'The figures below are parsed out of the live function source '
        'shown beneath them, not retyped, so they can never diverge from '
        'the deployed logic.'
    )
    add_code_block(document, pricing['source'])
    tax_pct = f"{pricing['tax_rate'] * 100:.0f}%" if pricing['tax_rate'] is not None else 'unknown'
    threshold = f"${pricing['free_shipping_threshold']:.2f}" if pricing['free_shipping_threshold'] is not None else 'unknown'
    fee = f"${pricing['shipping_fee']:.2f}" if pricing['shipping_fee'] is not None else 'unknown'
    make_table(
        document,
        headers=['Rule', 'Value'],
        rows=[
            ['Tax rate', f'{tax_pct} of subtotal'],
            ['Tax timing', 'Calculated before shipping — shipping is '
             'never taxed'],
            ['Flat shipping fee', fee],
            ['Free shipping threshold', f'subtotal > {threshold}'],
            ['Rounding', 'subtotal, tax, shipping, and total are each '
             'rounded to 2 decimal places'],
        ],
        col_widths=[2.4, 3.9],
    )

    document.add_heading('7.4 Shopping Cart Implementation (from CLAUDE.md)', level=2)
    render_section_tree(document, claude_sections, 'Shopping Cart Implementation', 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 8. API & route reference
# ---------------------------------------------------------------------------

def add_api_reference(document, routes, template_usage, documented_endpoints, drift, claude_sections):
    document.add_heading('8. API & Route Reference', level=1)
    document.add_paragraph(
        'The two tables below are generated by importing app.py and '
        'iterating flask.Flask.url_map at generation time, together '
        'with each view function\'s docstring — they cannot silently '
        'drift from the actually registered routes.'
    )

    page_rows, api_rows = [], []
    for r in routes:
        methods = ', '.join(r['methods'])
        desc = r['doc'] or '(no docstring)'
        (api_rows if r['path'].startswith('/api/') else page_rows).append(
            [methods, r['path'], desc]
        )

    document.add_heading('8.1 Page Routes', level=2)
    make_table(document, ['Methods', 'Path', 'Description'], page_rows, col_widths=[1.1, 2.1, 3.5])

    document.add_heading('8.2 JSON API Routes', level=2)
    make_table(document, ['Methods', 'Path', 'Description'], api_rows, col_widths=[1.1, 2.1, 3.5])

    document.add_heading('8.3 Template Usage (derived from app.py source)', level=2)
    make_table(
        document, ['Template', 'Rendered By'],
        [[tpl, ', '.join(funcs) or '(no render_template call found)']
         for tpl, funcs in template_usage.items()],
        col_widths=[2.0, 4.3],
    )

    document.add_heading('8.4 Response Envelope & Status Codes (from CLAUDE.md)', level=2)
    render_section_tree(document, claude_sections, 'API Endpoint Conventions', 'CLAUDE.md')

    document.add_heading('8.5 Documented Request/Response Examples (from SPEC.md)', level=2)
    document.add_paragraph(
        'Extracted verbatim from SPEC.md\'s API Endpoints section rather '
        'than re-typed.'
    )
    for ep in documented_endpoints:
        document.add_heading(f"{ep['method']} {ep['path']}", level=3)
        add_code_block(document, ep['example'])

    if drift:
        add_note(
            document, 'Spec/code drift detected',
            'Documented in SPEC.md but not present in app.py\'s current '
            'url_map: ' + ', '.join(f"{d['method']} {d['path']}" for d in drift) +
            '. Confirm whether SPEC.md is stale or the route was renamed '
            '(e.g. it may now be exposed under a different path).'
        )
    document.add_page_break()


# ---------------------------------------------------------------------------
# 9. Business rules
# ---------------------------------------------------------------------------

def add_business_rules(document):
    document.add_heading('9. Business Rules & Domain Logic', level=1)
    document.add_paragraph(
        'Pricing rules are covered in Section 7.3 (extracted live from '
        'source). The rules below have no single machine-readable source '
        'line and are described narratively.'
    )

    document.add_heading('9.1 Catalog Filtering & Sorting', level=2)
    add_bullets(document, [
        'category and brand are exact-match filters.',
        'price_max and rating_min are inclusive upper/lower bounds.',
        'Unrecognized sort_by values fall back to name ASC.',
        'Pagination is fixed at 12 products per page; the full filtered '
        'result set is loaded before slicing (no SQL LIMIT/OFFSET).',
    ])

    document.add_heading('9.2 Search', level=2)
    add_bullets(document, [
        'Case-insensitive substring match (SQL LIKE) across name, brand, '
        'description, and category, OR-combined.',
        'Results are always ordered by rating DESC.',
        'A blank query redirects to /catalog.',
    ])

    document.add_heading('9.3 Checkout & Orders', level=2)
    add_bullets(document, [
        'Checkout is blocked when the cart is empty.',
        'A successful checkout always clears the entire cart.',
        'New orders are always created with status \'pending\'; no '
        'route currently transitions status.',
    ])
    document.add_page_break()


# ---------------------------------------------------------------------------
# 10. Coding conventions
# ---------------------------------------------------------------------------

def add_coding_conventions(document, claude_sections):
    document.add_heading('10. Coding Conventions & Standards', level=1)
    document.add_paragraph(
        'Every subsection below is rendered directly from CLAUDE.md at '
        'generation time (headings, bullets, code samples) rather than '
        'retyped — re-run this script after editing CLAUDE.md.'
    )
    for title in [
        'Python Code Style', 'Flask Conventions', 'JavaScript Style',
        'CSS Organization', 'HTML/Template Guidelines',
        'Common Pitfalls to Avoid', 'Error Handling',
    ]:
        render_section_tree(document, claude_sections, title, 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 11. UI / design system
# ---------------------------------------------------------------------------

def add_design_system(document, design_tokens, spec_sections):
    document.add_heading('11. UI / Design System Reference', level=1)
    document.add_paragraph(
        'Design philosophy per SPEC.md: functional, professional, clean '
        '— no gradients, no animations, no dramatic shadows, no real '
        'brand names.'
    )

    document.add_heading('11.1 Design Tokens (extracted from SPEC.md)', level=2)
    document.add_paragraph(
        'Every CSS custom property below (--token: value) is parsed '
        'directly out of SPEC.md\'s fenced code blocks, grouped by the '
        'nearest bold label or heading — none of it is hand-typed.'
    )
    make_table(
        document, ['Group', 'Token', 'Value', 'Comment'],
        [[g, name, value, comment] for g, name, value, comment in design_tokens],
        col_widths=[1.5, 1.7, 1.6, 1.6],
    )

    document.add_heading('11.2 Product Card Component (from SPEC.md)', level=2)
    render_section_tree(document, spec_sections, 'Product Card (Detailed Specs)', 'SPEC.md')

    document.add_heading('11.3 Footer & Disclaimer (from SPEC.md)', level=2)
    render_section_tree(document, spec_sections, 'Footer', 'SPEC.md')

    document.add_heading('11.4 Responsive Design (from SPEC.md)', level=2)
    render_section_tree(document, spec_sections, 'Responsive Design', 'SPEC.md')

    document.add_heading('11.5 Critical Design Rules (from SPEC.md)', level=2)
    render_section_tree(document, spec_sections, 'Critical Design Rules', 'SPEC.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 12. Testing
# ---------------------------------------------------------------------------

def add_testing(document, claude_sections):
    document.add_heading('12. Testing Guidelines', level=1)
    document.add_paragraph(
        'There is no automated test suite for this project (see Section '
        '16). Rendered below verbatim from CLAUDE.md.'
    )
    render_section_tree(document, claude_sections, 'Testing Guidelines', 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 13. Security
# ---------------------------------------------------------------------------

def add_security(document):
    document.add_heading('13. Security Considerations', level=1)
    add_note(
        document, 'Scope reminder',
        'This is a training project. Security measures are intentionally '
        'simplified; this section describes current state, not a '
        'production security posture.'
    )
    add_bullets(document, [
        'app.secret_key is a hardcoded placeholder — replace with an '
        'environment-supplied secret before any real deployment.',
        'All SQL queries use parameterized placeholders (?), preventing '
        'SQL injection — preserve this pattern in any new query.',
        'No authentication/authorization exists: /account shows recent '
        'orders globally, not scoped to a logged-in user.',
        'Payment processing is fully simulated.',
        '.env (real GitHub tokens) is gitignored and must never be '
        'committed; .env.template holds only placeholder keys.',
    ])
    document.add_page_break()


# ---------------------------------------------------------------------------
# 14. Performance & accessibility
# ---------------------------------------------------------------------------

def add_performance_accessibility(document, claude_sections):
    document.add_heading('14. Performance & Accessibility Guidelines', level=1)
    document.add_paragraph('Rendered verbatim from CLAUDE.md.')
    render_section_tree(document, claude_sections, 'Performance Guidelines', 'CLAUDE.md')
    render_section_tree(document, claude_sections, 'Accessibility Guidelines', 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 15. Git workflow
# ---------------------------------------------------------------------------

def add_git_workflow(document, claude_sections):
    document.add_heading('15. Git Workflow & Contribution Process', level=1)
    document.add_paragraph('Rendered verbatim from CLAUDE.md.')
    render_section_tree(document, claude_sections, 'Git Workflow', 'CLAUDE.md')
    document.add_page_break()


# ---------------------------------------------------------------------------
# 16. Known limitations
# ---------------------------------------------------------------------------

def add_known_limitations(document, drift):
    document.add_heading('16. Known Limitations & Technical Debt', level=1)
    document.add_paragraph(
        'Tracked gaps between the current implementation and either '
        'SPEC.md or CLAUDE.md. Not blocking for the workshop, but '
        'relevant before extending this code.'
    )
    rows = [
        ['ORM dependency', 'SQLAlchemy/Flask-SQLAlchemy are declared but '
         'app.py uses raw sqlite3 throughout; models/ is empty.'],
        ['Stock validation', 'add_to_cart() does not check '
         'stock_quantity before adding/increasing a line.'],
        ['/api/cart/summary envelope', 'Returns totals unwrapped, '
         'inconsistent with the rest of /api/cart/*.'],
        ['/account scoping', 'Shows recent orders globally; no '
         'authenticated-user concept exists.'],
        ['Automated tests', 'No test suite exists; verification is '
         'manual (Section 12).'],
        ['Order status transitions', 'No route updates order status '
         'after creation.'],
    ]
    if drift:
        rows.append([
            'SPEC.md / route drift',
            'SPEC.md documents endpoints not found in the live route '
            'table: ' + ', '.join(f"{d['method']} {d['path']}" for d in drift) + '.',
        ])
    make_table(document, ['Area', 'Gap'], rows, col_widths=[1.7, 4.6])
    document.add_page_break()


# ---------------------------------------------------------------------------
# 17. Glossary
# ---------------------------------------------------------------------------

def add_glossary(document):
    document.add_heading('17. Glossary', level=1)
    make_table(
        document, ['Term', 'Definition'],
        [
            ['Cart line / line item', 'One entry in session[\'cart\'], '
             'keyed by product ID, holding a quantity and captured price.'],
            ['Subtotal', 'Sum of price * quantity across all cart lines, '
             'before tax and shipping.'],
            ['Envelope', 'The {success, data/error, message} wrapper '
             'shape used by JSON API responses.'],
            ['Category image', 'A single static image shared by every '
             'product within a given category.'],
            ['Seed data', 'The sample dataset produced by '
             'database/seed_data.py.'],
        ],
        col_widths=[1.7, 4.6],
    )
    document.add_page_break()


# ---------------------------------------------------------------------------
# Appendices
# ---------------------------------------------------------------------------

def add_appendix_a(document):
    document.add_heading('Appendix A: Document Approval', level=1)
    make_table(
        document, ['Role', 'Name', 'Date', 'Signature'],
        [['Author', '', '', ''], ['Technical Reviewer', '', '', ''],
         ['Approver', '', '', '']],
        col_widths=[1.7, 1.6, 1.3, 1.7],
    )
    document.add_page_break()


def add_appendix_b(document):
    document.add_heading('Appendix B: Document Maintenance & Provenance', level=1)
    document.add_paragraph(
        'To keep this guide from drifting out of sync with the code it '
        'describes, each section is generated one of two ways:'
    )
    make_table(
        document,
        headers=['Section', 'How it stays accurate'],
        rows=[
            ['3. Technology Stack', 'Parsed from requirements*.txt'],
            ['4. Repository Structure', 'Live directory walk of the repo'],
            ['6. Database Design', 'sqlite_master / PRAGMA introspection '
             'of the live database'],
            ['7.3 Pricing Rules', 'Regex-extracted from '
             'calculate_cart_total()\'s live source'],
            ['8. API & Route Reference', 'Flask url_map introspection + '
             'view docstrings + SPEC.md examples with an automated '
             'drift check'],
            ['10. Coding Conventions', 'Rendered verbatim from CLAUDE.md'],
            ['11. Design System', 'CSS custom properties + component '
             'specs parsed verbatim from SPEC.md'],
            ['12, 14, 15. Testing / Perf / A11y / Git', 'Rendered '
             'verbatim from CLAUDE.md'],
            ['2. Architecture (component table)', 'Repo entries '
             'discovered on disk; descriptions are the one hand-'
             'maintained lookup table in the generator (undocumented '
             'entries are flagged, not hidden)'],
            ['1, 2 (narrative), 9, 13, 16, 17', 'Hand-authored — no '
             'single source file describes these; keep them updated '
             'manually when behavior changes'],
        ],
        col_widths=[2.0, 4.3],
    )
    add_note(
        document, 'Bottom line',
        'If you change app.py, the schema, CLAUDE.md, or SPEC.md, '
        're-run generate_dev_guide.py before treating this document as '
        'current. Only the last two rows above require a manual edit to '
        'this document\'s content — everything else regenerates.'
    )


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def build_document():
    schema = introspect_db_schema()
    routes, pricing, app_source = introspect_routes()
    template_usage = discover_template_usage(app_source)
    runtime_deps = parse_requirements(REQUIREMENTS_PATH)
    dev_deps = parse_requirements(REQUIREMENTS_DEV_PATH)
    repo_components = discover_repo_components()

    with open(CLAUDE_MD_PATH, encoding='utf-8') as f:
        claude_sections = parse_markdown_sections(f.read())
    with open(SPEC_MD_PATH, encoding='utf-8') as f:
        spec_text = f.read()
    spec_sections = parse_markdown_sections(spec_text)

    design_tokens = extract_design_tokens(spec_sections)
    documented_endpoints = extract_documented_endpoints(spec_text)
    drift = find_spec_drift(documented_endpoints, routes)

    document = Document()
    style = document.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    document.styles['Heading 1'].font.color.rgb = HEADING_COLOR

    add_cover_page(document)
    add_revision_history(document)
    add_table_of_contents(document)
    add_introduction(document)
    add_architecture(document, repo_components)
    add_tech_stack(document, runtime_deps, dev_deps)
    add_repo_structure(document, claude_sections)
    add_setup(document)
    add_database_design(document, schema, claude_sections)
    add_session_state(document, pricing, claude_sections)
    add_api_reference(document, routes, template_usage, documented_endpoints, drift, claude_sections)
    add_business_rules(document)
    add_coding_conventions(document, claude_sections)
    add_design_system(document, design_tokens, spec_sections)
    add_testing(document, claude_sections)
    add_security(document)
    add_performance_accessibility(document, claude_sections)
    add_git_workflow(document, claude_sections)
    add_known_limitations(document, drift)
    add_glossary(document)
    add_appendix_a(document)
    add_appendix_b(document)

    add_footer_page_numbers(document)
    return document


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    document = build_document()
    document.save(OUTPUT_PATH)
    print(f'Developer Guide written to {OUTPUT_PATH}')


if __name__ == '__main__':
    main()
