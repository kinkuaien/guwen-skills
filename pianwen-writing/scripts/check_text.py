#!/usr/bin/env python3
"""Mechanical triage only. Never certifies classical grammar or originality."""
import argparse,json,re
from collections import Counter
from pathlib import Path

def clean(s): return ''.join(re.findall(r'[\u3400-\u9fff]',s))
def inspect(text,source,min_match=6):
    t,s=clean(text),clean(source)
    hits=set()
    for i in range(max(0,len(t)-min_match+1)):
        if t[i:i+min_match] not in s: continue
        j=i+min_match
        while j<len(t) and t[i:j+1] in s: j+=1
        hits.add(t[i:j])
    maximal=sorted([x for x in hits if not any(x!=y and x in y for y in hits)],key=lambda x:(-len(x),x))
    clauses=[clean(x) for x in re.split(r'[，。；！？\n]',text) if clean(x)]
    modern=['人工智能','数字化','互联网','大数据','赋能','平台化','进行优化','通过这种方式','在这个过程中']
    return {'han_characters':len(t),'clause_lengths':[len(x) for x in clauses],
      'source_overlap_candidates':maximal,'repeated_clauses':[x for x,n in Counter(clauses).items() if n>1],
      'modern_expression_candidates':[x for x in modern if x in text],
      'limits':'仅筛查线索；连续片段可能跨标点，须回看原稿。未检测句法模板、意象章法或历史声调；无告警不等于合格。'}

def main():
    a=argparse.ArgumentParser();a.add_argument('draft',type=Path);a.add_argument('--source',type=Path,required=True);a.add_argument('--min-match',type=int,default=6);v=a.parse_args()
    if v.min_match<2:a.error('--min-match must be >= 2')
    print(json.dumps(inspect(v.draft.read_text(encoding='utf-8'),v.source.read_text(encoding='utf-8'),v.min_match),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
