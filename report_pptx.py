from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "output"


def add_title(slide, title, subtitle=None):
    title_box = slide.shapes.add_textbox(
        Inches(0.5),
        Inches(0.3),
        Inches(9),
        Inches(0.6)
    )
    title_frame = title_box.text_frame
    title_frame.text = title

    title_paragraph = title_frame.paragraphs[0]
    title_paragraph.font.size = Pt(28)
    title_paragraph.font.bold = True

    if subtitle:
        subtitle_box = slide.shapes.add_textbox(
            Inches(0.5),
            Inches(0.95),
            Inches(9),
            Inches(0.4)
        )
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.text = subtitle
        subtitle_frame.paragraphs[0].font.size = Pt(14)


def add_bullets(slide, items, left=0.7, top=1.4, width=8.5, height=5.0):
    box = slide.shapes.add_textbox(
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height)
    )

    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()

    for index, item in enumerate(items):
        if index == 0:
            paragraph = frame.paragraphs[0]
        else:
            paragraph = frame.add_paragraph()

        paragraph.text = str(item)
        paragraph.level = 0
        paragraph.font.size = Pt(16)


def add_metric_card(slide, title, value, left, top):
    box = slide.shapes.add_textbox(
        Inches(left),
        Inches(top),
        Inches(2.2),
        Inches(1.0)
    )

    frame = box.text_frame
    frame.clear()

    p1 = frame.paragraphs[0]
    p1.text = title
    p1.font.size = Pt(12)
    p1.alignment = PP_ALIGN.CENTER

    p2 = frame.add_paragraph()
    p2.text = str(value)
    p2.font.size = Pt(24)
    p2.font.bold = True
    p2.alignment = PP_ALIGN.CENTER


def add_simple_table(slide, headers, rows, left=0.5, top=1.4, width=9.0, height=4.5):
    table_shape = slide.shapes.add_table(
        len(rows) + 1,
        len(headers),
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height)
    )

    table = table_shape.table

    for col_index, header in enumerate(headers):
        cell = table.cell(0, col_index)
        cell.text = str(header)
        cell.text_frame.paragraphs[0].font.bold = True
        cell.text_frame.paragraphs[0].font.size = Pt(11)

    for row_index, row in enumerate(rows, start=1):
        for col_index, value in enumerate(row):
            cell = table.cell(row_index, col_index)
            cell.text = str(value)
            cell.text_frame.paragraphs[0].font.size = Pt(10)


def generate_pptx_report(
    request_metrics,
    task_metrics,
    team_metrics,
    product_summary,
    executive_summary,
    risks,
    growth_reasons,
    problem_topics,
    recommendations
):
    OUTPUT_DIR.mkdir(exist_ok=True)

    prs = Presentation()

    # Слайд 1 — титульный
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(
        slide,
        "Еженедельный отчет команды",
        f"Период: {request_metrics['current_week_start']} — {request_metrics['current_week_end']}"
    )

    add_bullets(
        slide,
        [
            "Автоматический отчет по обращениям, задачам и SQL-метрикам.",
            "Формат: PowerPoint PPTX.",
            "Цель: быстро показать руководителю состояние недели, риски и действия."
        ],
        top=1.7
    )

    # Слайд 2 — ключевые цифры
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Ключевые цифры недели")

    add_metric_card(slide, "Обращения", request_metrics["requests_count"], 0.7, 1.5)
    add_metric_card(slide, "Динамика", f'{request_metrics["dynamics_percent"]}%', 3.0, 1.5)
    add_metric_card(slide, "SLA нарушения", f'{request_metrics["sla_breach_share"]}%', 5.3, 1.5)
    add_metric_card(slide, "Среднее решение", f'{request_metrics["avg_resolution_hours"]} ч', 7.6, 1.5)

    add_metric_card(slide, "Повторные", request_metrics["reopened_count"], 1.8, 3.2)
    add_metric_card(slide, "Оценка клиентов", request_metrics["avg_client_score"], 4.1, 3.2)
    add_metric_card(slide, "Задачи в спринте", task_metrics["current_sprint_tasks_count"], 6.4, 3.2)

    # Слайд 3 — executive summary
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Executive summary")
    add_bullets(slide, executive_summary)

    # Слайд 4 — динамика и топы обращений
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Динамика обращений и основные источники")

    rows = []

    for name, value in request_metrics["top_departments"].items():
        rows.append(["Подразделение", name, value])

    for name, value in request_metrics["top_request_types"].items():
        rows.append(["Тип обращения", name, value])

    add_simple_table(
        slide,
        ["Категория", "Название", "Количество"],
        rows
    )

    # Слайд 5 — SLA и проблемные области
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "SLA и проблемные продуктовые области")

    rows = []

    for area, breaches in request_metrics["problem_product_areas"].items():
        rows.append([area, breaches])

    add_simple_table(
        slide,
        ["Продуктовая область", "SLA-нарушения"],
        rows
    )

    # Слайд 6 — задачи команды
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Состояние задач команды")

    add_metric_card(slide, "В спринте", task_metrics["current_sprint_tasks_count"], 0.8, 1.4)
    add_metric_card(slide, "Просрочено", task_metrics["overdue_tasks_count"], 3.1, 1.4)
    add_metric_card(slide, "Заблокировано", task_metrics["blocked_tasks_count"], 5.4, 1.4)
    add_metric_card(slide, "Без исполнителя", task_metrics["unassigned_tasks_count"], 7.7, 1.4)

    rows = []

    for task_type, count in task_metrics["task_type_distribution"].items():
        rows.append([task_type, count])

    add_simple_table(
        slide,
        ["Тип задачи", "Количество"],
        rows,
        top=3.0,
        height=2.5
    )

    # Слайд 7 — нагрузка команды
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Нагрузка команды")

    rows = []

    for person in team_metrics:
        rows.append([
            person["person"],
            person["capacity"],
            person["total_estimate_hours"],
            f'{person["load_percent"]}%',
            person["task_count"],
            person["request_count"]
        ])

    add_simple_table(
        slide,
        ["Участник", "Capacity", "Часы", "Загрузка", "Задачи", "Обращения"],
        rows
    )

    # Слайд 8 — SQL-метрики
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Продуктовые SQL-метрики")

    rows = []

    for item in product_summary:
        rows.append([
            item["metric_date"],
            item["product_area"],
            f'{item["availability"]}%',
            item["incidents_count"],
            item["business_weight"],
            item["criticality"]
        ])

    add_simple_table(
        slide,
        ["Дата", "Область", "Доступность", "Инциденты", "Бизнес-вес", "Критичность"],
        rows
    )

    # Слайд 9 — риски
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Основные риски недели")
    add_bullets(slide, risks)

    # Слайд 10 — причины роста
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Причины роста обращений")
    add_bullets(slide, growth_reasons)

    # Слайд 11 — AI-анализ текстов
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "AI-анализ текстов обращений")
    add_bullets(slide, problem_topics)

    # Слайд 12 — рекомендации
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Рекомендации руководителю")

    recommendation_items = []

    for rec in recommendations:
        recommendation_items.append(
            f"{rec['title']}. Причина: {rec['reason']} Эффект: {rec['effect']}"
        )

    add_bullets(slide, recommendation_items)

    # Слайд 13 — критичные действия
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "Критичные действия на следующую неделю")

    add_bullets(
        slide,
        [
            "Разобрать все обращения с нарушенным SLA.",
            "Снять блокировки по задачам текущего спринта.",
            "Перераспределить задачи с перегруженных участников.",
            "Назначить владельцев на задачи без исполнителя.",
            "Проверить повторно открытые обращения и причины некачественного закрытия."
        ]
    )

    output_path = OUTPUT_DIR / "weekly_report.pptx"
    prs.save(output_path)

    return output_path