#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取 .docx 中的批注（comments）与修订（tracked changes）。

用法:
    python docx_review.py 稿件.docx              # 批注 + 修订
    python docx_review.py 稿件.docx --comments   # 只看批注
    python docx_review.py 稿件.docx --revisions  # 只看修订（改动清单 + 逐段对照）
    python docx_review.py 稿件.docx --by-paragraph   # 按段落聚合的前/后对照（分析「为什么改」）
    python docx_review.py 稿件.docx --outline        # 章节结构 + 每节改动密度 + 首段
    python docx_review.py 稿件.docx --cross          # 批注 × 同处修订
    python docx_review.py 稿件.docx --find "adjusted association"   # 全文检索词条
    python docx_review.py 稿件.docx --json       # JSON（含段落前/后）
    python docx_review.py 稿件.docx --text       # 批注与修订标记内联进正文
    python docx_review.py 稿件.docx --only-author 张三
    python docx_review.py a.docx b.docx          # 可传多个文件

仅用标准库，Python 3.7+。
"""
import json
import os
import sys
import zipfile
import xml.etree.ElementTree as ET


# ------------------------------------------------------------------ 基础工具

def _local(elem):
    return elem.tag.rsplit('}', 1)[-1] if isinstance(elem.tag, str) else ''


def a(elem, local_name):
    """按 local name 取属性，规避 w14 / w15 / w16cid 命名空间版本差异。"""
    for key, val in elem.attrib.items():
        if key.rsplit('}', 1)[-1] == local_name:
            return val
    return None


def _text_of(elem, keep_deleted=True):
    """把一个 w:p / w:comment 内的文字按顺序拼出来。"""
    out = []
    for node in elem.iter():
        name = _local(node)
        if name == 't' or (keep_deleted and name == 'delText'):
            out.append(node.text or '')
        elif name == 'tab':
            out.append('\t')
        elif name in ('br', 'cr'):
            out.append('\n')
    return ''.join(out)


def _story_parts(z):
    """正文 + 页眉页脚 + 脚注尾注：批注可锚定、修订可出现于其中任何一处。"""
    names = set(z.namelist())
    extra = sorted(n for n in names
                   if n.startswith('word/')
                   and (n.split('/')[-1].startswith(('header', 'footer'))
                        or n.split('/')[-1] in ('footnotes.xml', 'endnotes.xml'))
                   and n.endswith('.xml'))
    return [n for n in ['word/document.xml'] + extra if n in names]


# ------------------------------------------------------------------ 修订词汇

REV_KINDS = ('ins', 'del', 'moveFrom', 'moveTo')
MARKERS = {
    'ins': ('{+', '+}'),
    'del': ('[-', '-]'),
    'moveFrom': ('{>', '>}'),
    'moveTo': ('{<', '<}'),
}
KIND_LABEL = {
    'ins': '插入',
    'del': '删除',
    'moveFrom': '移动（原处移出）',
    'moveTo': '移动（新处移入）',
    'format': '格式',
    'paragraphMark': '段落标记',
    'row': '整行',
    'cell': '单元格',
}

FMT_KEYS = ('b', 'i', 'u', 'strike', 'dstrike', 'caps', 'smallCaps', 'vanish',
            'color', 'highlight', 'sz', 'szCs', 'rFonts', 'vertAlign', 'em')
PPR_KEYS = ('pStyle', 'jc', 'ind', 'spacing', 'numPr', 'outlineLvl', 'keepNext',
            'keepLines', 'pageBreakBefore', 'shd', 'tabs')


def _has_run(node):
    """结构型修订（整行/段落标记）不含 w:r；文字型修订一定含。"""
    for sub in node.iter():
        if _local(sub) == 'r':
            return True
    return False


def _para_style(p):
    """段落样式名（Heading1 / BodyText / Title ...），用于还原章节结构。"""
    for child in p:
        if _local(child) != 'pPr':
            continue
        for sub in child:
            if _local(sub) == 'pStyle':
                return a(sub, 'val') or ''
    return ''


def _fmt_summary(props, keys, skip=None):
    if props is None:
        return '无'
    bits = []
    for child in props:
        name = _local(child)
        if name not in keys or name == skip:
            continue
        vals = {}
        for k, v in child.attrib.items():
            vals[k.rsplit('}', 1)[-1]] = v
        if vals:
            bits.append('%s(%s)' % (name, ' '.join(
                '%s=%s' % (k, vals[k]) for k in sorted(vals))))
        else:
            bits.append(name)
    return ' '.join(bits) if bits else '无'


def _para_status(before, after, ops):
    """段落级结构信号：整段插入 / 整段删除 / 与下段合并 / 改写。"""
    kinds = set(op['kind'] for op in ops)
    has_text_op = bool(kinds & {'ins', 'del', 'moveFrom', 'moveTo'})
    merged = any('被删除' in (op.get('what') or '') or '被移出' in (op.get('what') or '')
                 for op in ops)
    if before and not after and (has_text_op or merged):
        return '整段删除'
    if after and not before and has_text_op:
        return '整段插入'
    if merged:
        return '改写+并入下段'
    if has_text_op or kinds & {'format', 'row', 'cell'}:
        return '改写'
    return '格式/结构标记'


# ------------------------------------------------------------------ 逐段扫描

def _scan_story(xml_bytes, start=0):
    """返回 (anchors, paragraphs, originals, revisions, next_no, styles)。

    anchors:    {comment_id: {'anchor': 被批注文字, 'para': 段落序号}}
    paragraphs: [(序号, 段落文字)], 按文档顺序跨部件累加；**接受修订后**的正文
    originals:  同上结构，但为**拒绝修订后**的正文（＝修改前）
    revisions:  [{'paragraph', 'ops', 'before', 'after', 'inline', 'status'}, ...]
    next_no:    本部件结束后的段落序号，供下一个部件续号
    styles:     {段落序号: 样式名}
    """
    root = ET.fromstring(xml_bytes)
    anchors, paragraphs, originals, revisions = {}, [], [], []
    open_ids, buffers = [], []
    styles = {}
    state = {'n': start, 'cur': None, 'move_stack': []}

    def add_text(txt):
        if state['cur'] is not None:
            state['cur']['segs'].append((txt, state['rev'], 'plain'))
        for b in buffers:
            b.append(txt)

    def close_anchor(cid):
        if cid is None or cid not in open_ids:
            return
        pos = open_ids.index(cid)
        text = ''.join(buffers.pop(pos)).strip()
        del open_ids[pos]
        para = state['cur']['number'] if state['cur'] else None
        if cid not in anchors or (text and not anchors[cid]['anchor']):
            anchors[cid] = {'anchor': text, 'para': para}

    def finish_paragraph(para):
        if para.get('style'):
            styles[para['number']] = para['style']
        paragraphs.append((para['number'], ''.join(
            s[0] for s in para['segs']
            if s[1] is None or s[1]['kind'] in ('ins', 'moveTo')).strip()))
        originals.append((para['number'], ''.join(
            s[0] for s in para['segs']
            if s[1] is None or s[1]['kind'] in ('del', 'moveFrom')).strip()))
        ops = _collect_ops(para)
        if ops:
            before = ''.join(s[0] for s in para['segs']
                             if s[1] is None
                             or s[1]['kind'] in ('del', 'moveFrom')
                             or s[2] == 'structural').strip()
            after = ''.join(s[0] for s in para['segs']
                            if s[1] is None
                            or s[1]['kind'] in ('ins', 'moveTo')).strip()
            revisions.append({
                'paragraph': para['number'],
                'ops': ops,
                'before': before,
                'after': after,
                'inline': _inline(para),
                'status': _para_status(before, after, ops),
                'style': para.get('style', ''),
            })

    def walk(node, ancestors, parent):
        name = _local(node)

        if name == 'commentRangeStart':
            open_ids.append(a(node, 'id'))
            buffers.append([])
        elif name == 'commentRangeEnd':
            close_anchor(a(node, 'id'))
        elif name == 'commentReference':
            cid = a(node, 'id')
            if cid and state['cur'] is not None:
                anchors.setdefault(cid, {'anchor': '', 'para': state['cur']['number']})
        elif name == 'p':
            state['n'] += 1
            para = {'number': state['n'], 'segs': [], 'marks': [], 'fmt': [],
                    'style': _para_style(node)}
            state['cur'] = para
            for child in node:
                walk(child, ancestors + ('p',), node)
            finish_paragraph(para)
            state['cur'] = None
            return
        elif name in REV_KINDS:
            if not _has_run(node):
                _mark_structural(node, name, ancestors)
                return
            prev = state['rev']
            move_name = a(node, 'name') or ''
            if not move_name and name in ('moveFrom', 'moveTo'):
                for kind, mname in reversed(state['move_stack']):
                    if kind == name:
                        move_name = mname
                        break
            state['rev'] = {
                'kind': name,
                'author': a(node, 'author') or '',
                'date': a(node, 'date') or '',
                'rev_id': a(node, 'id') or '',
                'move_name': move_name,
            }
            for child in node:
                walk(child, ancestors + (name,), node)
            state['rev'] = prev
            return
        elif name in ('moveFromRangeStart', 'moveToRangeStart'):
            kind = 'moveFrom' if name.startswith('moveFrom') else 'moveTo'
            state['move_stack'].append((kind, a(node, 'name') or ''))
            return
        elif name in ('moveFromRangeEnd', 'moveToRangeEnd'):
            if state['move_stack']:
                state['move_stack'].pop()
            return
        elif name in ('rPrChange', 'pPrChange', 'tblPrChange', 'trPrChange',
                      'tcPrChange', 'sectPrChange'):
            _note_format_change(node, name, parent)
            return
        elif name in ('t', 'delText'):
            add_text(node.text or '')
        elif name == 'tab':
            add_text('\t')
        elif name in ('br', 'cr'):
            add_text('\n')

        for child in node:
            walk(child, ancestors + (name,), node)

    def _mark_structural(node, kind, ancestors):
        if state['cur'] is None:
            return
        if 'trPr' in ancestors:
            label, where = 'row', '整行'
        elif 'tcPr' in ancestors:
            label, where = 'cell', '单元格'
        else:
            label, where = 'paragraphMark', '段落标记'
        verb = {'ins': '被插入', 'del': '被删除',
                'moveFrom': '被移出', 'moveTo': '被移入'}.get(kind, '被修改')
        state['cur']['marks'].append({
            'kind': label,
            'author': a(node, 'author') or '',
            'date': a(node, 'date') or '',
            'text': '',
            'what': '%s%s' % (where, verb),
        })

    def _note_format_change(node, name, parent):
        if state['cur'] is None:
            return
        old_name = name[:-6]                     # rPrChange → rPr, pPrChange → pPr
        old = None
        for child in node:
            if _local(child) == old_name:
                old = child
        keys = FMT_KEYS if old_name == 'rPr' else PPR_KEYS
        scope = '字符' if old_name == 'rPr' else ('段落' if old_name == 'pPr' else old_name)
        state['cur']['fmt'].append({
            'kind': 'format',
            'author': a(node, 'author') or '',
            'date': a(node, 'date') or '',
            'text': '',
            'what': '%s格式：%s → %s' % (scope,
                                       _fmt_summary(old, keys),
                                       _fmt_summary(parent, keys, skip=name)),
            'move_name': '',
        })

    state['rev'] = None
    walk(root, (), None)
    return anchors, paragraphs, originals, revisions, state['n'], styles


def _collect_ops(para):
    """把段落内的修订片段合并成一条条修订操作。

    Word 常把一段连续改动切成许多个 run（每个 run 一个 w:id），若不合并，
    清单会被几十条「插入一个字」淹没。合并规则：同类型、同作者、同日期、
    且中间没有未改动的文字，才算同一处改动。
    """
    ops = []
    pending = None

    def close():
        nonlocal pending
        if pending is not None:
            ops.append(pending)
            pending = None

    for text, rev, tag in para['segs']:
        if rev is None or not text:
            if rev is None and text:
                close()          # 隔了一段未改文字，后面的算另一处
            continue
        same = (pending is not None
                and pending['kind'] == rev['kind']
                and pending['author'] == rev['author']
                and pending['date'] == rev['date'])
        if same:
            pending['text'] += text
            pending['rev_ids'].append(rev['rev_id'])
        else:
            close()
            pending = {
                'kind': rev['kind'],
                'author': rev['author'],
                'date': rev['date'],
                'rev_id': rev['rev_id'],
                'rev_ids': [rev['rev_id']],
                'move_name': rev['move_name'],
                'text': text,
                'paragraph': para['number'],
            }
    close()

    for item in para['fmt'] + para['marks']:
        ops.append({
            'kind': item['kind'],
            'author': item['author'],
            'date': item['date'],
            'rev_id': '',
            'rev_ids': [],
            'move_name': item.get('move_name', ''),
            'text': item.get('text', ''),
            'what': item.get('what', ''),
            'paragraph': para['number'],
        })
    for op in ops:
        op['label'] = KIND_LABEL.get(op['kind'], op['kind'])
    return ops


def _inline(para):
    out = []
    for text, rev, tag in para['segs']:
        if rev is None:
            out.append(text)
        else:
            left, right = MARKERS.get(rev['kind'], ('{?', '?}'))
            out.append(left + text + right)
    for mark in para['marks']:
        out.append('{%s}' % mark['what'])
    for item in para['fmt']:
        out.append('{%s}' % item['what'])
    return ''.join(out).strip()


# ------------------------------------------------------------------ 批注主体

def _para_ids(comment):
    ids = []
    for p in comment.iter():
        if _local(p) == 'p':
            pid = a(p, 'paraId')
            if pid:
                ids.append(pid)
    return ids


def _read_opt(z, name):
    return ET.fromstring(z.read(name)) if name in z.namelist() else None


def _read_sidecars(z):
    """commentsExtended（已解决 / 回复关系）与 commentsIds（durableId）。"""
    done, parent_of, durable = {}, {}, {}

    ext = _read_opt(z, 'word/commentsExtended.xml')
    if ext is not None:
        for ex in ext.iter():
            if _local(ex) != 'commentEx':
                continue
            pid = a(ex, 'paraId')
            if not pid:
                continue
            done[pid] = (a(ex, 'done') or '').lower() in ('1', 'true', 'on')
            parent = a(ex, 'paraIdParent')
            if parent:
                parent_of[pid] = parent

    ids_root = _read_opt(z, 'word/commentsIds.xml')
    if ids_root is not None:
        for ci in ids_root.iter():
            if _local(ci) != 'commentId':
                continue
            pid, did = a(ci, 'paraId'), a(ci, 'durableId')
            if pid and did:
                durable[pid] = did

    return done, parent_of, durable


def extract(path):
    """返回 {'file', 'comments', 'paragraphs', 'paragraphs_original',
    'revisions', 'styles'}"""
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        anchors, paragraphs, originals, revisions = {}, [], [], []
        styles = {}
        para_no = 0
        for part in _story_parts(z):
            got, paras, origs, revs, para_no, sty = _scan_story(z.read(part), para_no)
            for cid, info in got.items():
                if info['anchor'] or cid not in anchors:
                    anchors[cid] = info
            paragraphs.extend(paras)
            originals.extend(origs)
            revisions.extend(revs)
            styles.update(sty)

        result = {
            'file': path,
            'comments': [],
            'paragraphs': paragraphs,
            'paragraphs_original': originals,
            'revisions': revisions,
            'styles': styles,
        }
        if 'word/comments.xml' not in names:
            return result

        done, parent_of, durable = _read_sidecars(z)
        context = dict(paragraphs)

        body = ET.fromstring(z.read('word/comments.xml'))
        raw = []
        for c in body.iter():
            if _local(c) != 'comment':
                continue
            cid = a(c, 'id')
            pids = _para_ids(c)
            last = pids[-1] if pids else None
            info = anchors.get(cid, {})
            number = info.get('para')
            raw.append({
                'id': cid,
                'author': a(c, 'author') or '',
                'initials': a(c, 'initials') or '',
                'date': a(c, 'date') or '',
                'anchor': info.get('anchor', ''),
                'context': context.get(number, ''),
                'paragraph': number,
                'text': _text_of(c).strip(),
                'resolved': done.get(last, False) if last else False,
                'durableId': durable.get(last, '') if last else '',
                '_paraId': last,
                '_parent': parent_of.get(last) if last else None,
                'replies': [],
            })

        by_para = {}
        for r in raw:
            if r['_paraId']:
                by_para[r['_paraId']] = r

        top = []
        for r in raw:
            parent = by_para.get(r['_parent']) if r['_parent'] else None
            if parent is not None and parent is not r:
                parent['replies'].append(r)
            else:
                top.append(r)
        for r in raw:
            r.pop('_paraId', None)
            r.pop('_parent', None)

        result['comments'] = top
        return result


def _numbered(nodes, prefix=''):
    """按 1 / 1.1 / 1.1.1 的顺序给整棵树编号，返回 (label, node)。"""
    for i, node in enumerate(nodes, 1):
        label = '%s.%d' % (prefix, i) if prefix else str(i)
        yield label, node
        for item in _numbered(node.get('replies') or [], label):
            yield item


# ------------------------------------------------------------------ 输出

def _flat_ops(data, only_author=None):
    out = []
    for rev in data.get('revisions') or []:
        for op in rev['ops']:
            if only_author and op['author'] != only_author:
                continue
            out.append(op)
    return out


def _move_pairs(ops):
    """按 w:name 配对移出/移入；同一 w:name 可能跨多个段落。"""
    frm, to = {}, {}
    for op in ops:
        if not op.get('move_name'):
            continue
        if op['kind'] == 'moveFrom':
            frm.setdefault(op['move_name'], set()).add(op['paragraph'])
        elif op['kind'] == 'moveTo':
            to.setdefault(op['move_name'], set()).add(op['paragraph'])
    out = []
    for name in sorted(set(frm) & set(to)):
        out.append({'name': name,
                    'from': sorted(frm[name]),
                    'to': sorted(to[name])})
    return out


def _cell(text):
    if not text:
        return ''
    text = text.replace('\n', ' ').replace('|', '\\|')
    return text if len(text) <= 60 else text[:59] + '…'


def revisions_markdown(data, only_author=None):
    revs = [r for r in (data.get('revisions') or [])
            if any(not only_author or op['author'] == only_author for op in r['ops'])]
    ops = _flat_ops(data, only_author)
    name = os.path.basename(data['file'])
    if not ops:
        return '# 修订：%s\n\n（该文档没有修订痕迹）\n' % name

    counts = {}
    for op in ops:
        counts[op['kind']] = counts.get(op['kind'], 0) + 1
    authors = sorted({op['author'] for op in ops if op['author']})
    summary = '、'.join('%s %d' % (KIND_LABEL.get(k, k), v)
                        for k, v in sorted(counts.items()))
    lines = [
        '# 修订：%s' % name,
        '',
        '共 %d 处修订（%s），涉及 %d 个段落、%d 位作者：%s。'
        % (len(ops), summary, len(revs), len(authors), '、'.join(authors) or '未知'),
        '',
        '## 改动清单',
        '',
        '| # | 段落 | 类型 | 作者 | 日期 | 修改前 | 修改后 |',
        '|---|---|---|---|---|---|---|',
    ]
    for i, op in enumerate(ops, 1):
        if op['kind'] in ('del', 'moveFrom'):
            before, after = op['text'], ''
        elif op['kind'] in ('ins', 'moveTo'):
            before, after = '', op['text']
        else:
            before, after = '', op.get('what', '')
        lines.append('| %d | %s | %s | %s | %s | %s | %s |' % (
            i, op['paragraph'], op['label'], op['author'] or '未知',
            (op['date'] or '')[:10], _cell(before), _cell(after)))

    lines += ['', '## 逐段对照', '']
    for rev in revs:
        who = sorted({op['author'] for op in rev['ops']
                      if not only_author or op['author'] == only_author})
        lines.append('### 第 %s 段（%s）' % (rev['paragraph'], '、'.join(who) or '未知'))
        lines.append('')
        if not rev['before'] and not rev['after']:
            lines.append('- 修改前：（本段无可见文字，可能只有格式或段落标记被改）')
            lines.append('- 修改后：（同上）')
        else:
            lines.append('- 修改前：%s' % (rev['before'] or '（本段原本为空）'))
            lines.append('- 修改后：%s' % (rev['after'] or '（本段被整体删除或清空）'))
        lines.append('- 标记：%s' % (rev['inline'] or '（无可见文字）'))
        for op in rev['ops']:
            if only_author and op['author'] != only_author:
                continue
            if op['kind'] in ('ins', 'del', 'moveFrom', 'moveTo'):
                lines.append('- %s · %s：「%s」' % (
                    op['label'], op['author'] or '未知', op['text']))
            else:
                lines.append('- %s · %s：%s' % (
                    op['label'], op['author'] or '未知', op.get('what', '')))
        lines.append('')

    pairs = _move_pairs(ops)
    if pairs:
        lines += ['## 移动配对', '']
        for pair in pairs:
            lines.append('- `%s`：第 %s 段移出 → 第 %s 段移入' % (
                pair['name'],
                '、'.join(str(x) for x in pair['from']),
                '、'.join(str(x) for x in pair['to'])))
        lines.append('')

    return '\n'.join(lines).rstrip() + '\n'


def to_markdown(data, mode='all', only_author=None):
    items = data['comments'] if mode != 'revisions' else []
    name = os.path.basename(data['file'])
    if mode == 'revisions':
        return revisions_markdown(data, only_author)

    if not items:
        head = '# 批注：%s\n\n（该文档没有批注）\n' % name
    else:
        flat = list(_numbered(items))
        resolved = sum(1 for _, n in flat if n['resolved'])
        replies = len(flat) - len(items)
        if replies:
            head_line = ('共 %d 条批注线程（含回复 %d 条），其中 %d 条已标记为已解决。'
                         % (len(items), replies, resolved))
        else:
            head_line = '共 %d 条批注线程，其中 %d 条已标记为已解决。' % (len(items), resolved)
        lines = [
            '# 批注：%s' % name,
            '',
            head_line,
            '',
        ]

        for label, node in flat:
            if only_author and node['author'] != only_author:
                continue
            depth = label.count('.')
            head_txt = '#' * min(2 + depth, 6)
            bits = [label, node['author'] or '未知作者', (node['date'] or '')[:10]]
            if node['resolved']:
                bits.append('已解决')
            lines.append('%s %s' % (head_txt, ' · '.join(b for b in bits if b)))
            lines.append('')
            if depth == 0:
                if node['anchor']:
                    lines.append('- 原文（第 %s 段）：%s' % (node['paragraph'], node['anchor']))
                else:
                    lines.append('- 原文：（无文本锚点，可能贴在图片、表格或已删内容上）')
                if node['context'] and node['context'] != node['anchor']:
                    lines.append('- 所在段落：%s' % node['context'])
            lines.append('- 批注：%s' % node['text'].replace('\n', ' '))
            lines.append('')
        head = '\n'.join(lines).rstrip() + '\n'

    if mode == 'comments':
        return head
    rev_head = revisions_markdown(data, only_author)
    return head + '\n' + rev_head


def to_text(data, only_author=None):
    """把批注与修订标记内联到正文对应段落，便于通读上下文。"""
    marks = {}
    for label, node in _numbered(data['comments']):
        if only_author and node['author'] != only_author:
            continue
        if node.get('paragraph'):
            marks.setdefault(node['paragraph'], []).append(
                '[批注%s｜%s：%s]' % (label, node['author'] or '?',
                                   node['text'].replace('\n', ' ')))
    inline = {}
    for rev in data.get('revisions') or []:
        if any(not only_author or op['author'] == only_author for op in rev['ops']):
            inline.setdefault(rev['paragraph'], []).append(rev['inline'])

    out = []
    for number, text in data['paragraphs']:
        body = inline[number][0] if number in inline else text
        tag = ''.join(marks.get(number, []))
        out.append(body + ('  %s' % tag if tag else ''))
    return '\n\n'.join(out) + '\n'


# ------------------------------------------------------------------ 结构视图

def _heading_level(style):
    s = (style or '').replace(' ', '').lower()
    if s == 'title':
        return 0
    if s.startswith('heading'):
        tail = s[len('heading'):]
        return int(tail) if tail.isdigit() else 1
    return None


def outline_markdown(data):
    """章节结构 + 每节的改动密度 + 每节首段（主题句候选）。

    注意：改动密度只反映**本轮审阅落在哪里**，不反映写作质量。
    未被改动的章节 ≠ 被认可，可能只是本轮没有审到。
    """
    name = os.path.basename(data['file'])
    styles = data.get('styles') or {}
    paras = dict(data.get('paragraphs') or [])
    by_para = {r['paragraph']: r for r in (data.get('revisions') or [])}

    heads = []
    for number in sorted(styles):
        level = _heading_level(styles[number])
        if level is None:
            continue
        heads.append((number, level, paras.get(number, '').strip()))

    lines = ['# 结构：%s' % name, '',
              '括号内是**本轮改动的段落数**——只说明审阅落在哪里，'
              '不代表未改动处已被认可。', '']
    if not heads:
        lines += ['（未发现标题样式段落）', '']
        return '\n'.join(lines)

    lines += ['共 %d 个标题段落。' % len(heads), '']
    for i, (number, level, text) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else (max(paras) + 1 if paras else number + 1)
        changed = [p for p in range(number, end) if p in by_para]
        ops = sum(len(by_para[p]['ops']) for p in changed)
        tag = '（本轮改动 %d 段 / %d 处）' % (len(changed), ops) if changed else '（本轮未改）'
        indent = '  ' * max(level - 1, 0)
        lines.append('%s%s `%s` %s' % (indent, '#' * max(level, 1), number, text))
        lines.append('%s- %s' % (indent, tag))
        first = paras.get(number, '').strip()
        if first:
            lines.append('%s- 首段：%s' % (indent, first[:160]))
    lines.append('')
    return '\n'.join(lines)


def by_paragraph_markdown(data, only_author=None):
    """按段落聚合的修改前/修改后对照——分析「为什么改」的主视图。"""
    name = os.path.basename(data['file'])
    revs = [r for r in (data.get('revisions') or [])
            if any(not only_author or op['author'] == only_author for op in r['ops'])]
    if not revs:
        return '# 段落对照：%s\n\n（没有修订）\n' % name

    lines = ['# 段落对照：%s' % name, '',
             '共 %d 个段落被改。每段给出：结构信号 / 修改前 / 修改后 / 逐条改动。' % len(revs), '']
    for rev in revs:
        ops = [op for op in rev['ops']
               if not only_author or op['author'] == only_author]
        who = sorted({op['author'] for op in ops})
        lines.append('## 第 %s 段 · %s' % (rev['paragraph'], rev.get('status', '改写')))
        lines.append('')
        lines.append('- 作者：%s' % ('、'.join(who) or '未知'))
        lines.append('- 修改前：%s' % (rev['before'] or '（空）'))
        lines.append('- 修改后：%s' % (rev['after'] or '（空）'))
        for op in ops:
            if op['kind'] in ('ins', 'del', 'moveFrom', 'moveTo'):
                lines.append('- %s · %s：「%s」' % (op['label'], op['author'] or '未知', op['text']))
            else:
                lines.append('- %s · %s：%s' % (op['label'], op['author'] or '未知', op.get('what', '')))
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def cross_markdown(data):
    """批注 × 修订：每条批注所在段落及其邻近段落发生了什么改动。"""
    name = os.path.basename(data['file'])
    by_para = {r['paragraph']: r for r in (data.get('revisions') or [])}
    lines = ['# 批注 × 修订：%s' % name, '']
    rows = 0
    for label, node in _numbered(data['comments']):
        number = node.get('paragraph')
        near = [p for p in (number - 1, number, number + 1) if p in by_para] if number else []
        lines.append('## 批注 %s · %s' % (label, node['author'] or '未知'))
        lines.append('')
        lines.append('- 批注：%s' % node['text'].replace('\n', ' '))
        lines.append('- 位置：第 %s 段' % number)
        if near:
            for p in near:
                rev = by_para[p]
                ops = ', '.join(
                    '%s「%s」' % (op['label'], (op['text'] or op.get('what', ''))[:60])
                    for op in rev['ops'][:6])
                lines.append('- 同处改动（第 %s 段，%s）：%s' % (p, rev.get('status', '改写'), ops))
            rows += 1
        else:
            lines.append('- 同处改动：（该段附近没有修订痕迹）')
        lines.append('')
    if not rows:
        lines.append('（没有任何批注落在有修订的段落上）')
        lines.append('')
    return '\n'.join(lines)


def find_term(data, term, only_author=None):
    """全文检索词条在修改前/后的位置——支撑「check throughout the paper」类批注。"""
    name = os.path.basename(data['file'])
    paras = dict(data.get('paragraphs') or [])
    origs = dict(data.get('paragraphs_original') or [])
    needle = term.lower()
    hits = []
    for number in sorted(set(list(paras) + list(origs))):
        for tag, table in (('修改后', paras), ('修改前', origs)):
            text = table.get(number, '')
            low = text.lower()
            start = 0
            while True:
                idx = low.find(needle, start)
                if idx < 0:
                    break
                lo = max(0, idx - 60)
                frag = text[lo:idx + len(term) + 60].replace('\n', ' ')
                hits.append((number, tag, frag))
                start = idx + len(needle)
    lines = ['# 检索「%s」：%s' % (term, name), '',
             '共 %d 处命中。修改后仍命中 = 审稿人自己也留下了该词。' % len(hits), '']
    for number, tag, frag in hits:
        lines.append('- 第 %s 段（%s）：…%s…' % (number, tag, frag))
    if not hits:
        lines.append('（未找到）')
    lines.append('')
    return '\n'.join(lines)


def main(argv):
    files = [x for x in argv if not x.startswith('-')]
    only_author = None
    term = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == '--only-author' and i + 1 < len(argv):
            only_author = argv[i + 1]
            files = [f for f in files if f != only_author]
            i += 2
            continue
        if arg in ('--find', '--term') and i + 1 < len(argv):
            term = argv[i + 1]
            files = [f for f in files if f != term]
            i += 2
            continue
        i += 1
    if not files:
        sys.stderr.write(__doc__)
        return 2
    if '--json' in argv:
        mode = 'json'
    elif '--text' in argv:
        mode = 'text'
    elif '--outline' in argv:
        mode = 'outline'
    elif '--by-paragraph' in argv:
        mode = 'by-paragraph'
    elif '--cross' in argv:
        mode = 'cross'
    elif '--revisions' in argv:
        mode = 'revisions'
    elif '--comments' in argv:
        mode = 'comments'
    else:
        mode = 'all'
    rc = 0
    for f in files:
        if not os.path.exists(f):
            sys.stderr.write('文件不存在：%s\n' % f)
            rc = 1
            continue
        if os.path.getsize(f) == 0:
            sys.stderr.write('%s 是空文件，无法解析\n' % f)
            rc = 1
            continue
        try:
            data = extract(f)
        except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
            sys.stderr.write('无法解析 %s：%s（.doc 需先另存为 .docx）\n' % (f, e))
            rc = 1
            continue
        if mode == 'json':
            sys.stdout.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
        elif mode == 'text':
            sys.stdout.write(to_text(data, only_author))
        elif mode == 'outline':
            sys.stdout.write(outline_markdown(data))
        elif mode == 'by-paragraph':
            sys.stdout.write(by_paragraph_markdown(data, only_author))
        elif mode == 'cross':
            sys.stdout.write(cross_markdown(data))
        elif term:
            sys.stdout.write(find_term(data, term, only_author))
        else:
            sys.stdout.write(to_markdown(data, mode, only_author))
    return rc


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except Exception:
            pass
    try:
        sys.exit(main(sys.argv[1:]))
    except BrokenPipeError:      # 输出被 head / less 提前关闭
        try:
            sys.stdout.close()
        except Exception:
            pass
        os._exit(0)