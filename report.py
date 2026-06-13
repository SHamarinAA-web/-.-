from pathlib import Path

from jinja2 import Template


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "output"


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Еженедельный отчет команды</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 40px;
            background: #f5f5f5;
            color: #222;
        }

        .container {
            background: white;
            padding: 32px;
            border-radius: 12px;
            max-width: 1200px;
            margin: auto;
        }

        h1, h2, h3 {
            color: #1f4e79;
        }

        .cards {
            display: flex;
            gap: 16px;
            flex-wrap: wrap;
        }

        .card {
            background: #eef5ff;
            padding: 16px;
            border-radius: 10px;
            width: 220px;
        }

        .metric {
            font-size: 28px;
            font-weight: bold;
        }

        table {
            border-collapse: collapse;
            width: 100%;
            margin-top: 12px;
            margin-bottom: 24px;
        }

        th, td {
            border: 1px solid #ddd;
            padding: 8px;
        }

        th {
            background: #1f4e79;
            color: white;
        }

        .risk {
            background: #ffecec;
            padding: 10px;
            margin: 6px 0;
            border-left: 4px solid #d9534f;
        }

        .recommendation {
            background: #ecfff1;
            padding: 12px;
            margin: 10px 0;
            border-left: 4px solid #3c9d5d;
        }

        .small {
            color: #666;
            font-size: 14px;
        }
    </style>
</head>
<body>
<div class="container">

<h1>Еженедельный отчет команды</h1>

<p>
    Период отчета:
    <strong>{{ request_metrics.current_week_start }}</strong>
    —
    <strong>{{ request_metrics.current_week_end }}</strong>
</p>

<p class="small">
    Отчет автоматически сформирован на основе CSV, XLSX и SQL-данных.
</p>

<h2>1. Executive summary</h2>

<ul>
{% for item in executive_summary %}
    <li>{{ item }}</li>
{% endfor %}
</ul>

<h2>2. Ключевые цифры недели</h2>

<div class="cards">
    <div class="card">
        <div>Обращения</div>
        <div class="metric">{{ request_metrics.requests_count }}</div>
    </div>

    <div class="card">
        <div>Динамика</div>
        <div class="metric">{{ request_metrics.dynamics_percent }}%</div>
    </div>

    <div class="card">
        <div>SLA нарушения</div>
        <div class="metric">{{ request_metrics.sla_breach_share }}%</div>
    </div>

    <div class="card">
        <div>Среднее время решения</div>
        <div class="metric">{{ request_metrics.avg_resolution_hours }} ч</div>
    </div>

    <div class="card">
        <div>Средняя оценка</div>
        <div class="metric">{{ request_metrics.avg_client_score }}</div>
    </div>
</div>

<h2>3. Динамика обращений</h2>

<p>
    За текущую неделю:
    <strong>{{ request_metrics.requests_count }}</strong>.
    За предыдущую неделю:
    <strong>{{ request_metrics.previous_requests_count }}</strong>.
    Изменение:
    <strong>{{ request_metrics.dynamics_percent }}%</strong>.
</p>

<h3>Топ-5 подразделений-инициаторов</h3>

<table>
    <tr>
        <th>Подразделение</th>
        <th>Количество обращений</th>
    </tr>

    {% for name, value in request_metrics.top_departments.items() %}
    <tr>
        <td>{{ name }}</td>
        <td>{{ value }}</td>
    </tr>
    {% endfor %}
</table>

<h3>Топ-5 типов обращений</h3>

<table>
    <tr>
        <th>Тип обращения</th>
        <th>Количество</th>
    </tr>

    {% for name, value in request_metrics.top_request_types.items() %}
    <tr>
        <td>{{ name }}</td>
        <td>{{ value }}</td>
    </tr>
    {% endfor %}
</table>

<h2>4. SLA и качество сервиса</h2>

<p>Доля нарушений SLA: <strong>{{ request_metrics.sla_breach_share }}%</strong></p>
<p>Среднее время решения: <strong>{{ request_metrics.avg_resolution_hours }} часов</strong></p>
<p>Повторно открытые обращения: <strong>{{ request_metrics.reopened_count }}</strong></p>
<p>Средняя оценка внутренних клиентов: <strong>{{ request_metrics.avg_client_score }}</strong></p>

<h3>Проблемные продуктовые области</h3>

<table>
    <tr>
        <th>Продуктовая область</th>
        <th>Количество SLA-нарушений</th>
    </tr>

    {% for name, value in request_metrics.problem_product_areas.items() %}
    <tr>
        <td>{{ name }}</td>
        <td>{{ value }}</td>
    </tr>
    {% endfor %}
</table>

<h2>5. Задачи команды</h2>

<div class="cards">
    <div class="card">
        <div>Задачи в спринте</div>
        <div class="metric">{{ task_metrics.current_sprint_tasks_count }}</div>
    </div>

    <div class="card">
        <div>Просроченные</div>
        <div class="metric">{{ task_metrics.overdue_tasks_count }}</div>
    </div>

    <div class="card">
        <div>Заблокированные</div>
        <div class="metric">{{ task_metrics.blocked_tasks_count }}</div>
    </div>

    <div class="card">
        <div>Без исполнителя</div>
        <div class="metric">{{ task_metrics.unassigned_tasks_count }}</div>
    </div>

    <div class="card">
        <div>Связаны с обращениями</div>
        <div class="metric">{{ task_metrics.linked_tasks_count }}</div>
    </div>
</div>

<h3>Распределение задач по типам</h3>

<table>
    <tr>
        <th>Тип задачи</th>
        <th>Количество</th>
    </tr>

    {% for name, value in task_metrics.task_type_distribution.items() %}
    <tr>
        <td>{{ name }}</td>
        <td>{{ value }}</td>
    </tr>
    {% endfor %}
</table>

<h2>6. Нагрузка команды</h2>

<table>
    <tr>
        <th>Участник</th>
        <th>Capacity</th>
        <th>Часы задач</th>
        <th>Загрузка</th>
        <th>Задачи</th>
        <th>Обращения</th>
        <th>Skills</th>
    </tr>

    {% for person in team_metrics %}
    <tr>
        <td>{{ person.person }}</td>
        <td>{{ person.capacity }}</td>
        <td>{{ person.total_estimate_hours }}</td>
        <td>{{ person.load_percent }}%</td>
        <td>{{ person.task_count }}</td>
        <td>{{ person.request_count }}</td>
        <td>{{ person.skills }}</td>
    </tr>
    {% endfor %}
</table>

<h2>7. Продуктовые SQL-метрики</h2>

<table>
    <tr>
        <th>Дата</th>
        <th>Продуктовая область</th>
        <th>Доступность</th>
        <th>Инциденты</th>
        <th>Бизнес-вес</th>
        <th>Критичность</th>
    </tr>

    {% for item in product_summary %}
    <tr>
        <td>{{ item.metric_date }}</td>
        <td>{{ item.product_area }}</td>
        <td>{{ item.availability }}%</td>
        <td>{{ item.incidents_count }}</td>
        <td>{{ item.business_weight }}</td>
        <td>{{ item.criticality }}</td>
    </tr>
    {% endfor %}
</table>

<h2>8. Проблемные зоны</h2>

{% for risk in risks %}
<div class="risk">
    {{ risk }}
</div>
{% endfor %}

<h2>9. Причины роста обращений</h2>

<ul>
{% for reason in growth_reasons %}
    <li>{{ reason }}</li>
{% endfor %}
</ul>

<h2>10. AI-анализ текстов обращений</h2>

<ul>
{% for topic in problem_topics %}
    <li>{{ topic }}</li>
{% endfor %}
</ul>

<h2>11. Рекомендации по перераспределению задач</h2>

{% for rec in recommendations %}
<div class="recommendation">
    <h3>{{ rec.title }}</h3>
    <p><strong>Причина:</strong> {{ rec.reason }}</p>
    <p><strong>Ожидаемый эффект:</strong> {{ rec.effect }}</p>
</div>
{% endfor %}

<h2>12. Список критичных действий на следующую неделю</h2>

<ol>
    <li>Разобрать все обращения с нарушенным SLA.</li>
    <li>Снять блокировки по задачам текущего спринта.</li>
    <li>Перераспределить задачи с перегруженных участников.</li>
    <li>Назначить владельцев на задачи без исполнителя.</li>
    <li>Проверить повторно открытые обращения и причины некачественного закрытия.</li>
</ol>

</div>
</body>
</html>
"""


def generate_html_report(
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

    template = Template(HTML_TEMPLATE)

    html = template.render(
        request_metrics=request_metrics,
        task_metrics=task_metrics,
        team_metrics=team_metrics,
        product_summary=product_summary,
        executive_summary=executive_summary,
        risks=risks,
        growth_reasons=growth_reasons,
        problem_topics=problem_topics,
        recommendations=recommendations,
    )

    output_path = OUTPUT_DIR / "weekly_report.html"
    output_path.write_text(html, encoding="utf-8")

    return output_path