# 주제 데이터와 원문 메타정보를 합쳐 단일 HTML 파일을 만드는 빌드 스크립트
import json
import sys
from pathlib import Path
from draw import *
import part1, part2, part3
from extra import EXTRA

HERE = Path(__file__).parent
META = json.loads((HERE / 'meta.json').read_text())
TOPICS = [part1.T1, part1.T2, part1.T3, part1.T4, part1.T5, part2.T6, part2.T7, part2.T8, part2.T9, part2.T10, *part3.TOPICS3]
POST = 'https://x.com/zcswl7961/status/2138397329782714693'


def hero():
    f = Fig('15개 개념의 5개 층', '운영, 연결, 에이전트, 지식, 토대 층에 15개 개념 배치')
    G = [('운영', '믿고 키우기', [7, 14]), ('연결', '밖으로 잇기', [2, 5, 11]), ('에이전트', '스스로 일하기', [10, 12, 13, 4]), ('지식', '근거 채우기', [1, 3, 9]), ('토대', '모델 이해하기', [6, 8, 15])]
    for r, (n, d, ids) in enumerate(G):
        y = r * 82
        f.zone(0, y, W, 72)
        f.text(16, y + 32, n, 't', 'start', 17)
        f.text(16, y + 53, d, 'd', 'start', 13)
        w = (W - 150 - 10 * len(ids)) / len(ids)
        for i, t in enumerate(ids):
            f.box(150 + i * (w + 10), y + 10, w, 52, f'{t}. {SHORT[t]}', '', 'link', ts=15, href=f'#t{t}', pad=6)
    return f.svg(400)


SHORT = {1: 'RAG', 2: 'MCP', 3: '벡터 데이터베이스', 4: '기억과 상태', 5: 'A2A', 6: 'LLM 작동 원리', 7: 'LLM 평가', 8: '파인튜닝', 9: '컨텍스트 엔지니어링',
         10: 'AI 에이전트', 11: '멀티에이전트', 12: '에이전트 설계', 13: '설계 패턴', 14: 'AI 앱 확장', 15: '버티컬 소형 LLM'}


def journey():
    f = Fig('요청 1건이 지나는 15개 개념', '사용자 요청이 입구, 에이전트, 라우터, 모델을 거치며 만나는 개념')
    f.box(280, 0, 180, 62, 'MCP 도구', '2번')
    f.box(500, 0, 200, 62, '다른 에이전트', 'A2A 5번, 구조 11번')
    R = [(0, 120, '사용자', '', 'h'), (164, 172, '입구', '제한·캐시 14번', ''), (380, 220, '에이전트 루프', '원리 10, 설계 12, 패턴 13번', 'f'), (644, 136, '라우터', '14번, 15번', ''), (824, 136, 'LLM', '6번, 8번', 'h')]
    for i, (x, w, n, d, k) in enumerate(R):
        f.box(x, 124, w, 74, n, d, k, pad=6)
        if i:
            f.arrow([(R[i - 1][0] + R[i - 1][1], 161), (x - 2, 161)])
    f.arrow([(450, 124), (450, 94), (370, 94), (370, 64)], both=True)
    f.arrow([(530, 124), (530, 94), (600, 94), (600, 64)], both=True)
    f.box(380, 250, 220, 62, '컨텍스트 조립', '9번', 'f')
    f.arrow([(490, 250), (490, 200)])
    f.box(100, 250, 200, 62, '기억과 상태', '4번')
    f.arrow([(300, 281), (378, 281)])
    f.box(664, 250, 120, 62, 'RAG', '1번')
    f.box(840, 250, 120, 62, '벡터DB', '3번')
    f.arrow([(664, 281), (602, 281)])
    f.arrow([(840, 281), (786, 281)])
    f.box(0, 344, W, 54, '평가 (7번). 배포 전 골든셋 채점과 운영 중 표본 채점으로 모든 단계 측정', '', 'g')
    return figure('요청 1건이 15개 개념을 만나는 자리', f.svg(398), '원문에 없는 정리자의 종합 도식. 번호는 게시글 순서')


def principles():
    return stack('여러 편이 되풀이하는 원칙 6가지', [
        ('가장 단순한 것부터', '프롬프트, API 호출, 단일 에이전트로 시작하고 실제로 실패할 때만 확장 (8, 11, 13, 14번)', 'f'),
        ('사실은 모델 밖에서', '가격, 규정, 재고는 검색과 원천 시스템이 우선 (1, 4, 9, 10번)'),
        ('컨텍스트는 예산', '전부 넣지 말고 지금 결정을 바꿀 정보만 투입 (1, 4, 9, 10번)'),
        ('되돌릴 수 없는 일 앞의 관문', '결제, 삭제, 운영 변경은 코드로 강제한 검증과 사람 승인 뒤 실행 (5, 10, 12번)'),
        ('측정 없이 배포하지 않기', '공개 순위표가 아니라 실사용 데이터로 만든 평가셋이 기준 (7, 8, 14, 15번)'),
        ('모델과 연결부의 분리', '표준 규격을 쓰면 모델을 바꿔도 통합이 남음 (2, 5번)')], '15편을 교차해 읽고 뽑은 정리자의 종합', tw=230)


def order():
    return flow('권장 학습 순서', [
        ('LLM', '6번|용어와 한계'), ('컨텍스트', '9번|무엇을 넣을까'), ('RAG', '1번|근거 공급'), ('벡터DB', '3번|검색 엔진'), ('평가', '7번|측정 습관', 'f'),
        ('에이전트', '10번|실행 루프'), ('MCP', '2번|도구 연결'), ('기억과 상태', '4번|긴 작업'), ('설계 패턴', '13번|통제권 배분'), ('직접 제작', '12번|10단계 실습', 'f'),
        ('멀티에이전트', '11번|분할 판단'), ('A2A', '5번|에이전트 연결'), ('파인튜닝', '8번|행동 학습'), ('소형 LLM', '15번|좁은 과업'), ('앱 확장', '14번|비용과 규모', 'f')], per=5, gap=24,
        note='원문 순서와 다른 정리자의 제안. 앞 주제의 용어를 뒤 주제가 사용하는 관계 기준')


def coverage():
    items = []
    for i, t in enumerate(TOPICS, 1):
        m = META[t['slug']]
        items.append((f'{i}. {SHORT[i]}', m['pct'], '전문 확인' if m['free'] else f'약 {m["pct"]}%', m['free']))
    return bars('이 문서가 읽은 범위', items, '유료 글 10편은 비로그인 공개 구간만 반영. 비율은 공개 본문 단어 수를 원문 표기 단어 수로 나눈 근삿값', lw=230, top=100)


CSS = (HERE / 'page.css').read_text()


def supplement(i):
    if i not in EXTRA:
        return ''
    e = EXTRA[i]
    pts = ''.join(f'<li>{escape(p)}</li>' for p in e['pts'])
    links = ' · '.join(f'<a href="{escape(u)}">{escape(n)}</a>' for n, u in e['src'])
    left = f'<p class="paid"><b>보충하지 못한 내용</b> {escape(e["left"])}</p>' if e['left'] else ''
    return f'''<div class="extra"><h3>원문 외 보충</h3><p class="note">유료 구간의 주제를 공개된 공식 문서와 논문으로 채운 내용. 원문 저자의 설명과 다를 수 있음</p>
{"".join(e["figs"])}{f"<ul>{pts}</ul>" if pts else ""}{left}<p class="src">보충 출처. {links}</p></div>'''


def section(i, t):
    m = META[t['slug']]
    url = f'https://newsletter.systemdesign.one/p/{t["slug"]}'
    scope = '무료 공개 글, 전문 반영' if m['free'] else f'유료 글, 공개 구간(약 {m["pct"]}%)만 반영'
    pts = ''.join(f'<li>{escape(p)}</li>' for p in t['pts'])
    paid = f'<p class="paid"><b>원문의 유료 구간</b> {escape(t["paid"])}</p>' if t['paid'] else ''
    return f'''<section id="t{i}"><header><span class="num">{i}</span><div><h2>{escape(t["ko"])}</h2><p class="lead">{escape(t["lead"])}</p>
<p class="src"><a href="{url}">{escape(m["title"])}</a><br>{escape(m["by"])} · {m["date"]} · {scope}</p></div></header>
{"".join(t["figs"])}<div class="pts"><h3>더 챙길 내용</h3><ul>{pts}</ul>{paid}</div>{supplement(i)}</section>'''


def build():
    nav = ''.join(f'<a href="#t{i}">{i}. {SHORT[i]}</a>' for i in range(1, 16))
    body = ''.join(section(i, t) for i, t in enumerate(TOPICS, 1))
    nfig = sum(len(t['figs']) for t in TOPICS)
    return f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>소프트웨어 엔지니어를 위한 AI 핵심 개념 15가지</title>
<meta name="claude:search" content="소프트웨어 엔지니어용 AI 핵심 개념 15가지를 다이어그램으로 정리한 한국어 학습 페이지. RAG, MCP, 벡터 데이터베이스, 에이전트 기억, A2A, LLM, 평가, 파인튜닝, 컨텍스트 엔지니어링, 멀티에이전트, 설계 패턴, 확장, 소형 LLM을 흐름도와 구조도로 설명. AI 엔지니어링 로드맵, 치트시트.">
<style>{CSS}</style></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="mk" d="M0 0L8 4L0 8z"/></marker>
<marker id="ar-f" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="mk f" d="M0 0L8 4L0 8z"/></marker></defs></svg>
<div class="top"><div class="in"><h1>소프트웨어 엔지니어를 위한 AI 핵심 개념 15가지</h1>
<p>모델을 이해하고, 근거를 채우고, 스스로 일하게 하고, 밖으로 잇고, 믿고 키우는 5개 층. 게시글이 추천한 글 15편을 직접 읽고 다이어그램 중심으로 재구성</p>
<div class="scroll" tabindex="0" role="region" aria-label="15개 개념 지도">{hero()}</div></div></div>
<nav class="scroll" aria-label="주제 바로가기">{nav}</nav>
<main>
<section id="map"><h2>전체 그림</h2>{journey()}{principles()}{order()}</section>
{body}
<section id="source"><h2>출처와 확인 범위</h2>
<ul><li>게시글. <a href="{POST}">老Z(@zcswl7961)의 X 게시글</a>, 2026년 12월 31일 오전 7시 10분(한국 시간). "소프트웨어 엔지니어라면 이 내용을 철저히 익히기를 강력히 권함"이라는 취지의 중국어 글과 링크 15개로 구성</li>
<li>첨부 이미지. "15 AI Concepts for Software Engineers". 이미지에 원작자 Neo Kim과 newsletter.systemdesign.one 표기</li>
<li>수집 시점 반응. 조회 29,050, 좋아요 481, 북마크 602, 리포스트 98, 인용 6, 답글 32</li>
<li>게시글의 마지막 질문. "이 목록에 더 넣어야 할 내용은 무엇인가"</li>
<li>본문 수치와 사례는 각 원문의 주장이며 1차 출처까지 따로 검증하지 않음. 광고와 저자 홍보 문구는 제외</li>
<li>"원문 외 보충"은 유료 본문을 읽은 것이 아니라 같은 주제의 공식 문서와 논문을 정리한 내용. 2026년 12월 31일 확인</li>
<li>원문 안의 불일치 1건. 실패 10%를 반영한 성공 대화당 비용이 본문은 0.071달러, 그림은 0.072달러</li></ul>
{coverage()}</section>
</main></body></html>'''


if __name__ == '__main__':
    out = HERE.parent / 'index.html'
    html = build()
    out.write_text(html)
    print(out, len(html), 'svg', html.count('<svg viewBox'), 'table', html.count('<table'))
