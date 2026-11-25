# -*- coding: utf-8 -*-
"""docx-review skill 回归测试：python tests/test_docx_review.py"""

import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

import docx_review as dr  # noqa: E402

FIXTURE = os.path.join(HERE, 'fixture.docx')               # 纯批注
FIXTURE_REV = os.path.join(HERE, 'fixture_revisions.docx')  # 批注 + 修订


def test_comments():
    data = dr.extract(FIXTURE)
    threads = data['comments']

    assert len(threads) == 3, '顶层批注应为 3 条，实际 %d' % len(threads)

    flat = list(dr._numbered(threads))
    assert len(flat) == 4, '含回复应为 4 条，实际 %d' % len(flat)
    assert sum(1 for _, n in flat if n['resolved']) == 1, '应有 1 条已解决'

    first = threads[0]
    assert first['author'] == '张三'
    assert first['anchor'] == '这句话需要修改，因为逻辑不通。'
    assert '后续文字继续' in first['context']
    assert first['paragraph'] == 2
    assert len(first['replies']) == 1
    assert first['replies'][0]['author'] == '王五'

    second = threads[1]
    assert second['resolved'] is True
    assert second['anchor'] == '短句'

    third = threads[2]
    assert third['anchor'] == '', '无 range 的批注锚点应为空'
    assert third['context'] == '第三段，批注贴在整段上。'

    assert data['revisions'] == [], '纯批注文档不应有修订'

    md = dr.to_markdown(data)
    assert '共 3 条批注线程（含回复 1 条）' in md
    assert '### 1.1 · 王五' in md

    text = dr.to_text(data)
    assert '[批注1｜张三：这里论证跳跃' in text

    # 只看批注 / 只看修订
    assert '没有修订痕迹' in dr.to_markdown(data, mode='revisions')


def test_revisions():
    data = dr.extract(FIXTURE_REV)
    revs = data['revisions']
    ops = dr._flat_ops(data)

    assert len(ops) == 9, '应有 9 处修订，实际 %d' % len(ops)
    kinds = [op['kind'] for op in ops]
    for kind in ('ins', 'del', 'moveFrom', 'moveTo', 'format', 'paragraphMark'):
        assert kind in kinds, '缺少 %s 修订' % kind

    para2 = [r for r in revs if r['paragraph'] == 2][0]
    assert para2['before'] == '结论：这句话逻辑不通，因此需要补数据。'
    assert para2['after'] == '结论：这句话论证更严密，因此需要补数据。'
    assert '[-这句话逻辑不通-]' in para2['inline']
    assert '{+这句话论证更严密+}' in para2['inline']

    dels = [op for op in ops if op['kind'] == 'del']
    assert all(op['author'] == '张老师' or op['author'] == '王老师' for op in dels)
    assert all(op['date'].startswith('2026-02-0') for op in dels)

    # 移动配对
    pairs = dr._move_pairs(ops)
    assert pairs == [{'name': 'move1', 'from': [3], 'to': [4]}], pairs

    # 格式修订带前后值
    fmt = [op for op in ops if op['kind'] == 'format']
    assert len(fmt) == 2
    assert any('jc(val=left)' in op['what'] for op in fmt), '段落格式应给出旧设置'
    assert any('b(val=0)' in op['what'] for op in fmt), '字符格式应给出旧设置'

    # 批注仍可解析，且锚点包含被删文字（Word 行为）
    assert len(data['comments']) == 1
    c = data['comments'][0]
    assert c['author'] == '王老师'
    assert c['anchor'] == '批注与修订共存：旧表述'
    assert c['context'] == '批注与修订共存：新表述。', 'context 应是接受修订后的正文'
    assert c['paragraph'] == 8

    # paragraphs = 接受修订后；paragraphs_original = 拒绝修订后
    assert data['paragraphs'][1][1] == '结论：这句话论证更严密，因此需要补数据。'
    assert data['paragraphs_original'][1][1] == '结论：这句话逻辑不通，因此需要补数据。'

    md = dr.to_markdown(data)
    assert '共 9 处修订' in md
    assert '## 移动配对' in md
    assert '段落标记被删除' in md
    assert '### 第 8 段（王老师）' in md

    # 按作者过滤
    zhang = dr.to_markdown(data, mode='revisions', only_author='张老师')
    assert '张老师' in zhang and '李老师' not in zhang
    assert '共 3 处修订' in zhang

    text = dr.to_text(data)
    assert '{+这句话论证更严密+}' in text, 'inline 模式下修订标记应出现在正文'
    assert '[批注1｜王老师' in text


def test_empty():
    empty = os.path.join(HERE, '_empty.docx')
    with zipfile.ZipFile(empty, 'w') as z:
        z.writestr('word/document.xml',
                   '<w:document xmlns:w="http://schemas.openxmlformats.org/'
                   'wordprocessingml/2006/main"><w:body><w:p><w:r>'
                   '<w:t>只有一个段落。</w:t></w:r></w:p></w:body></w:document>')
    try:
        data = dr.extract(empty)
        assert data['comments'] == []
        assert data['revisions'] == []
        assert '没有批注' in dr.to_markdown(data)
        assert '没有修订痕迹' in dr.to_markdown(data, mode='revisions')
    finally:
        os.remove(empty)


def test_new_views():
    data = dr.extract(FIXTURE_REV)

    md = dr.by_paragraph_markdown(data)
    assert '第 2 段' in md
    assert '修改前：结论：这句话逻辑不通' in md
    assert '修改后：结论：这句话论证更严密' in md

    # 段落 6 是段落标记被删 → 与下段合并
    para6 = [r for r in data['revisions'] if r['paragraph'] == 6][0]
    assert para6['status'] == '改写+并入下段', para6['status']

    out = dr.outline_markdown(data)
    assert '结构' in out
    assert '不代表未改动处已被认可' in out, 'outline 必须声明「未改 ≠ 认可」'

    cross = dr.cross_markdown(data)
    assert '批注 1' in cross
    assert '同处改动' in cross

    found = dr.find_term(data, '旧表述')
    assert '第 8 段' in found
    assert '修改前' in found, '被删文字只应在修改前命中'
    found2 = dr.find_term(data, '新表述')
    assert '修改后' in found2, '新增文字只应在修改后命中'


def test_outline_with_headings():
    path = os.path.join(HERE, '_outline.docx')
    doc = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           '<w:body>'
           '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>1 Intro</w:t></w:r></w:p>'
           '<w:p><w:r><w:t>Body paragraph.</w:t></w:r></w:p>'
           '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>2 Method</w:t></w:r></w:p>'
           '<w:p><w:r><w:t>Old text.</w:t></w:r>'
           '<w:del w:id="1" w:author="A" w:date="2026-01-01T00:00:00Z">'
           '<w:r><w:delText>Old</w:delText></w:r></w:del></w:p>'
           '</w:body></w:document>')
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('word/document.xml', doc)
    try:
        data = dr.extract(path)
        out = dr.outline_markdown(data)
        assert '1 Intro' in out and '2 Method' in out
        assert '本轮改动 1 段' in out, out
    finally:
        os.remove(path)


def main():
    test_comments()
    test_revisions()
    test_empty()
    test_new_views()
    test_outline_with_headings()
    print('ok')


if __name__ == '__main__':
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding='utf-8')
        except Exception:
            pass
    main()