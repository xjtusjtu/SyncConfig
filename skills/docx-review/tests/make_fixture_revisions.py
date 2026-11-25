# -*- coding: utf-8 -*-
"""生成 tests/fixture_revisions.docx：带插入、删除、移动、格式修订与批注的构造样本。

    python tests/make_fixture_revisions.py

样本内容（段落号 1 起）：
    1  无修订的引言
    2  插入 + 删除混排（张老师）：原句「这句话逻辑不通」改为「这句话论证更严密」
    3  移动：moveFrom 移出一句
    4  移动：moveTo 移入同一句（与第 3 段成对）
    5  字符格式修订 + 段落格式修订（李老师）
    6  段落标记被删除（与下一段合并）
    7  被删除段落的正文
    8  含批注的修订段（批注锚点跨在删除文字上）
"""
import os
import zipfile

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
      'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" '
      'xmlns:w16cid="http://schemas.microsoft.com/office/word/2016/wordml/cid"')

D0 = '2026-02-01T09:00:00Z'
D1 = '2026-02-02T10:30:00Z'

BODY = '''<w:body>
<w:p w14:paraId="2A000001"><w:r><w:t>第一段是引言，没有任何修订。</w:t></w:r></w:p>
<w:p w14:paraId="2A000002">
  <w:r><w:t xml:space="preserve">结论：</w:t></w:r>
  <w:del w:id="101" w:author="张老师" w:date="%(d0)s">
    <w:r><w:delText>这句话逻辑不通</w:delText></w:r>
  </w:del>
  <w:ins w:id="102" w:author="张老师" w:date="%(d0)s">
    <w:r><w:t>这句话论证更严密</w:t></w:r>
  </w:ins>
  <w:r><w:t>，因此需要补数据。</w:t></w:r>
</w:p>
<w:p w14:paraId="2A000003">
  <w:r><w:t xml:space="preserve">移动测试：</w:t></w:r>
  <w:moveFrom w:id="103" w:author="李老师" w:date="%(d1)s" w:name="move1">
    <w:r><w:delText>这段应移到后面。</w:delText></w:r>
  </w:moveFrom>
  <w:r><w:t>这里保持不变。</w:t></w:r>
</w:p>
<w:p w14:paraId="2A000004">
  <w:moveTo w:id="104" w:author="李老师" w:date="%(d1)s" w:name="move1">
    <w:r><w:t>这段应移到后面。</w:t></w:r>
  </w:moveTo>
  <w:r><w:t xml:space="preserve">移动到此。</w:t></w:r>
</w:p>
<w:p w14:paraId="2A000005">
  <w:pPr><w:pPrChange w:id="105" w:author="李老师" w:date="%(d1)s"><w:pPr>
    <w:jc w:val="left"/></w:pPr></w:pPrChange></w:pPr>
  <w:r>
    <w:rPr><w:b/><w:rPrChange w:id="106" w:author="李老师" w:date="%(d1)s"><w:rPr>
      <w:b w:val="0"/></w:rPr></w:rPrChange></w:rPr>
    <w:t>这一段被加粗，并改成居中。</w:t>
  </w:r>
</w:p>
<w:p w14:paraId="2A000006">
  <w:pPr><w:rPr><w:del w:id="107" w:author="张老师" w:date="%(d0)s"/></w:rPr></w:pPr>
  <w:r><w:t>这一段的段落标记被删除。</w:t></w:r>
</w:p>
<w:p w14:paraId="2A000007">
  <w:r><w:t>于是与上段合并成同一段。</w:t></w:r>
</w:p>
<w:p w14:paraId="2A000008">
  <w:commentRangeStart w:id="0"/>
  <w:r><w:t xml:space="preserve">批注与修订共存：</w:t></w:r>
  <w:del w:id="108" w:author="王老师" w:date="%(d1)s">
    <w:r><w:delText>旧表述</w:delText></w:r>
  </w:del>
  <w:commentRangeEnd w:id="0"/>
  <w:r><w:commentReference w:id="0"/></w:r>
  <w:ins w:id="109" w:author="王老师" w:date="%(d1)s">
    <w:r><w:t>新表述</w:t></w:r>
  </w:ins>
  <w:r><w:t>。</w:t></w:r>
</w:p>
<w:sectPr/>
</w:body>''' % {'d0': D0, 'd1': D1}

COMMENTS = ('<w:comments ' + NS + '>'
            '<w:comment w:id="0" w:author="王老师" w:initials="WW" w:date="' + D1 + '">'
            '<w:p w14:paraId="3B000001"><w:r><w:t>这里改得对，但要让读者知道旧口径。</w:t></w:r></w:p>'
            '</w:comment></w:comments>')

EXTENDED = ('<w15:commentsEx ' + NS + '>'
            '<w15:commentEx w15:paraId="3B000001" w15:done="0"/>'
            '</w15:commentsEx>')

CONTENT_TYPES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>
<Override PartName="/word/commentsExtended.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.commentsExtended+xml"/>
</Types>'''

RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/commentsExtended" Target="commentsExtended.xml"/>
</Relationships>'''

DOC_RELS = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/commentsExtended" Target="commentsExtended.xml"/>
</Relationships>'''

DOCUMENT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:document %s>%s</w:document>' % (NS, BODY))


def build(path):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CONTENT_TYPES)
        z.writestr('_rels/.rels', RELS)
        z.writestr('word/document.xml', DOCUMENT)
        z.writestr('word/_rels/document.xml.rels', DOC_RELS)
        z.writestr('word/comments.xml', COMMENTS)
        z.writestr('word/commentsExtended.xml', EXTENDED)
    return path


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    out = build(os.path.join(here, 'fixture_revisions.docx'))
    print('wrote %s' % out)
