"""
F.A.R.M. Step 4 — HTML 대시보드 생성

FARM_result.json을 읽어 자체 완결형 HTML 파일을 생성합니다.
생성된 HTML은 브라우저에서 바로 열 수 있으며 인터넷 연결 불필요.
"""

import argparse
import json
import sys
from pathlib import Path


MONTHS_KR = ["1월", "2월", "3월", "4월", "5월", "6월",
              "7월", "8월", "9월", "10월", "11월", "12월"]


def build_html(result: dict) -> str:
    target_year = result["meta"]["target_year"]
    analyzed_at = result["meta"]["analyzed_at"]
    recurring = result.get("recurring", [])
    suggestions = result.get("new_suggestions", [])
    data_json = json.dumps(result, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>F.A.R.M. {target_year}년 업무 캘린더</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: 'Malgun Gothic', '맑은 고딕', sans-serif;
    background: #f0f4f8;
    color: #2d3748;
    min-height: 100vh;
  }}

  /* ── Header ── */
  header {{
    background: linear-gradient(135deg, #1a3a5c 0%, #2d6a9f 100%);
    color: white;
    padding: 32px 24px 24px;
    text-align: center;
  }}
  header h1 {{
    font-size: 28px;
    letter-spacing: 2px;
    margin-bottom: 6px;
  }}
  header .subtitle {{
    font-size: 16px;
    opacity: 0.85;
    margin-bottom: 4px;
  }}
  header .meta {{
    font-size: 12px;
    opacity: 0.6;
  }}

  /* ── Legend ── */
  .legend {{
    display: flex;
    gap: 20px;
    justify-content: center;
    flex-wrap: wrap;
    padding: 16px 24px;
    background: white;
    border-bottom: 1px solid #e2e8f0;
  }}
  .legend-item {{
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: #4a5568;
  }}
  .legend-dot {{
    width: 14px;
    height: 14px;
    border-radius: 3px;
    flex-shrink: 0;
  }}
  .dot-high     {{ background: #22c55e; }}
  .dot-medium   {{ background: #f59e0b; }}
  .dot-new      {{ background: #3b82f6; }}

  /* ── Stats ── */
  .stats {{
    display: flex;
    gap: 16px;
    justify-content: center;
    flex-wrap: wrap;
    padding: 20px 24px;
  }}
  .stat-card {{
    background: white;
    border-radius: 10px;
    padding: 14px 24px;
    text-align: center;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    min-width: 120px;
  }}
  .stat-number {{ font-size: 28px; font-weight: 700; color: #1a3a5c; }}
  .stat-label  {{ font-size: 12px; color: #718096; margin-top: 2px; }}

  /* ── Calendar ── */
  .calendar {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    padding: 0 24px 32px;
    max-width: 1200px;
    margin: 0 auto;
  }}

  @media (max-width: 900px) {{
    .calendar {{ grid-template-columns: repeat(3, 1fr); }}
  }}
  @media (max-width: 640px) {{
    .calendar {{ grid-template-columns: repeat(2, 1fr); }}
  }}

  /* ── Month Card ── */
  .month-card {{
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    transition: box-shadow 0.2s;
  }}
  .month-card:hover {{ box-shadow: 0 4px 16px rgba(0,0,0,0.13); }}

  .month-header {{
    padding: 10px 14px;
    background: #1a3a5c;
    color: white;
    font-size: 15px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .month-header .count-badge {{
    font-size: 11px;
    background: rgba(255,255,255,0.2);
    border-radius: 10px;
    padding: 2px 8px;
  }}

  .month-body {{
    padding: 10px;
    min-height: 80px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}
  .month-empty {{
    color: #cbd5e0;
    font-size: 12px;
    text-align: center;
    padding: 16px 0;
  }}

  /* ── Event Item ── */
  .event-item {{
    border-radius: 7px;
    padding: 8px 10px;
    font-size: 12px;
    line-height: 1.4;
  }}

  .event-high {{
    background: #f0fdf4;
    border-left: 4px solid #22c55e;
  }}
  .event-medium {{
    background: #fffbeb;
    border-left: 4px solid #f59e0b;
  }}
  .event-new {{
    background: #eff6ff;
    border-left: 4px solid #3b82f6;
  }}

  .event-name {{
    font-weight: 700;
    color: #1a202c;
    margin-bottom: 3px;
  }}
  .event-meta {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }}
  .badge {{
    font-size: 10px;
    border-radius: 4px;
    padding: 1px 6px;
    font-weight: 600;
  }}
  .badge-high   {{ background: #dcfce7; color: #166534; }}
  .badge-medium {{ background: #fef3c7; color: #92400e; }}
  .badge-new    {{ background: #dbeafe; color: #1e40af; }}
  .event-desc   {{ font-size: 11px; color: #718096; margin-top: 3px; }}

  /* ── Footer ── */
  footer {{
    text-align: center;
    padding: 20px;
    font-size: 12px;
    color: #a0aec0;
  }}
</style>
</head>
<body>

<header>
  <h1>🌾 F.A.R.M.</h1>
  <div class="subtitle">{target_year}년도 인사팀 업무 캘린더</div>
  <div class="meta">분석일시: {analyzed_at}</div>
</header>

<div class="legend">
  <div class="legend-item">
    <div class="legend-dot dot-high"></div>
    반복 업무 (3년 이상 · 고신뢰)
  </div>
  <div class="legend-item">
    <div class="legend-dot dot-medium"></div>
    반복 업무 (2년 · 보통신뢰)
  </div>
  <div class="legend-item">
    <div class="legend-dot dot-new"></div>
    AI 신규 제안
  </div>
</div>

<div class="stats">
  <div class="stat-card">
    <div class="stat-number" id="stat-recurring">-</div>
    <div class="stat-label">반복 업무</div>
  </div>
  <div class="stat-card">
    <div class="stat-number" id="stat-new">-</div>
    <div class="stat-label">신규 제안</div>
  </div>
  <div class="stat-card">
    <div class="stat-number" id="stat-total">-</div>
    <div class="stat-label">전체 일정</div>
  </div>
</div>

<div class="calendar" id="calendar"></div>

<footer>
  F.A.R.M. — File-Analyzing &amp; Roadmap Maker &nbsp;|&nbsp; 분석 DB: {result["meta"]["source_db"]}
</footer>

<script>
const DATA = {data_json};

const MONTHS = ['1월','2월','3월','4월','5월','6월','7월','8월','9월','10월','11월','12월'];

function renderCalendar() {{
  const cal = document.getElementById('calendar');
  let totalEvents = 0;

  for (let m = 1; m <= 12; m++) {{
    const rec  = DATA.recurring.filter(r => r.month === m);
    const sugg = DATA.new_suggestions.filter(s => s.month === m);
    const total = rec.length + sugg.length;
    totalEvents += total;

    const card = document.createElement('div');
    card.className = 'month-card';

    card.innerHTML = `
      <div class="month-header">
        <span>${{MONTHS[m-1]}}</span>
        ${{total > 0 ? `<span class="count-badge">${{total}}건</span>` : ''}}
      </div>
      <div class="month-body">
        ${{renderEvents(rec, sugg)}}
      </div>
    `;
    cal.appendChild(card);
  }}

  document.getElementById('stat-recurring').textContent = DATA.recurring.length;
  document.getElementById('stat-new').textContent       = DATA.new_suggestions.length;
  document.getElementById('stat-total').textContent     = totalEvents;
}}

function renderEvents(recurring, suggestions) {{
  if (recurring.length === 0 && suggestions.length === 0) {{
    return '<div class="month-empty">예정 없음</div>';
  }}

  let html = '';

  for (const r of recurring) {{
    const isHigh = r.confidence === 'high';
    const cls    = isHigh ? 'event-high' : 'event-medium';
    const badge  = isHigh
      ? '<span class="badge badge-high">✓ ' + r.past_years.length + '년 반복</span>'
      : '<span class="badge badge-medium">✓ 2년 반복</span>';
    const years  = r.past_years ? r.past_years.join(', ') : '';
    const desc   = r.description || '';

    html += `
      <div class="event-item ${{cls}}">
        <div class="event-name">${{r.action_item}}</div>
        <div class="event-meta">
          ${{badge}}
          ${{years ? '<span style="font-size:10px;color:#a0aec0;">(' + years + ')</span>' : ''}}
        </div>
        ${{desc ? '<div class="event-desc">' + desc + '</div>' : ''}}
      </div>`;
  }}

  for (const s of suggestions) {{
    html += `
      <div class="event-item event-new">
        <div class="event-name">${{s.action_item}}</div>
        <div class="event-meta">
          <span class="badge badge-new">💡 AI 제안</span>
        </div>
        ${{s.reason ? '<div class="event-desc">' + s.reason + '</div>' : ''}}
      </div>`;
  }}

  return html;
}}

renderCalendar();
</script>
</body>
</html>"""


def main() -> None:
    parser = argparse.ArgumentParser(description="FARM Step 4 - HTML 대시보드 생성")
    parser.add_argument("--result", default="FARM_result.json", help="Step 3 결과 JSON")
    parser.add_argument("--output", default="FARM_dashboard.html", help="출력 HTML 경로")
    args = parser.parse_args()

    if not Path(args.result).exists():
        sys.exit(f"[ERROR] 결과 파일을 찾을 수 없습니다: {args.result}")

    with open(args.result, encoding="utf-8") as f:
        result = json.load(f)

    html = build_html(result)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(html)

    target_year = result["meta"]["target_year"]
    print(f"  → 대시보드 생성 완료: {args.output} ({target_year}년 캘린더)")


if __name__ == "__main__":
    main()
