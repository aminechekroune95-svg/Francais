"""Markdown → HTML minimal pour les fiches (titres, listes, tableaux, citations, gras, italique)."""
import re, html

def inline(s):
    s=html.escape(s)
    s=re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', s)
    s=re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s=re.sub(r'(?<!\*)\*([^*\n]+?)\*(?!\*)', r'<em>\1</em>', s)
    s=re.sub(r'`([^`]+?)`', r'<code>\1</code>', s)
    return s

def md2html(text):
    lines=text.split('\n'); out=[]; i=0
    while i<len(lines):
        l=lines[i]
        if l.strip()=='' : i+=1; continue
        if l.startswith('---') and set(l.strip())=={'-'}:
            out.append('<hr>'); i+=1; continue
        m=re.match(r'^(#{1,4})\s+(.*)$', l)
        if m:
            lvl=len(m.group(1)); out.append(f'<h{lvl+1}>{inline(m.group(2))}</h{lvl+1}>'); i+=1; continue
        if l.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                rows.append(lines[i]); i+=1
            cells=[[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
            body=[r for r in cells if not all(set(c)<=set('-: ') and c for c in r)]
            if not body: continue
            t='<div class="tw"><table><thead><tr>'+''.join(f'<th>{inline(c)}</th>' for c in body[0])+'</tr></thead><tbody>'
            for r in body[1:]:
                t+='<tr>'+''.join(f'<td>{inline(c)}</td>' for c in r)+'</tr>'
            out.append(t+'</tbody></table></div>'); continue
        if l.startswith('> '):
            q=[]
            while i<len(lines) and lines[i].startswith('>'):
                q.append(lines[i].lstrip('>').strip()); i+=1
            paras, cur = [], []
            for x in q + ['']:
                if x: cur.append(x)
                elif cur: paras.append(' '.join(cur)); cur = []
            out.append('<blockquote>' + ''.join('<p>' + inline(x) + '</p>' for x in paras) + '</blockquote>'); continue
        if re.match(r'^[-*]\s+', l):
            items=[]
            while i<len(lines) and re.match(r'^[-*]\s+', lines[i]):
                items.append(re.sub(r'^[-*]\s+','',lines[i])); i+=1
            out.append('<ul>'+''.join(f'<li>{inline(x)}</li>' for x in items)+'</ul>'); continue
        if re.match(r'^\d+\.\s+', l):
            items=[]
            while i<len(lines) and re.match(r'^\d+\.\s+', lines[i]):
                items.append(re.sub(r'^\d+\.\s+','',lines[i])); i+=1
            out.append('<ol>'+''.join(f'<li>{inline(x)}</li>' for x in items)+'</ol>'); continue
        para=[l]; i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||>|[-*]\s|\d+\.\s|---)', lines[i]):
            para.append(lines[i]); i+=1
        out.append('<p>'+inline(' '.join(para))+'</p>')
    return '\n'.join(out)

