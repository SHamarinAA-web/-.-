from data_loader import load_requests, load_tasks, load_product_metrics

from metrics import (
    calculate_request_metrics,
    calculate_task_metrics,
    calculate_team_metrics,
    calculate_product_summary,
)

from ai import (
    generate_executive_summary,
    detect_risks,
    detect_growth_reasons,
    detect_problem_topics,
    generate_recommendations,
)

from report import generate_html_report
from report_pptx import generate_pptx_report


def main():
    print("Шаг 1. Загружаю обращения из CSV...")
    requests = load_requests()

    print("Шаг 2. Загружаю задачи из XLSX...")
    tasks = load_tasks()

    print("Шаг 3. Загружаю продуктовые метрики из SQL...")
    product_metrics = load_product_metrics()

    print("Шаг 4. Считаю метрики по обращениям...")
    request_metrics, requests_current, requests_previous = calculate_request_metrics(requests)

    print("Шаг 5. Считаю метрики по задачам...")
    task_metrics = calculate_task_metrics(
        tasks,
        request_metrics["current_week_end"]
    )

    print("Шаг 6. Считаю метрики по участникам команды...")
    team_metrics = calculate_team_metrics(
        requests_current,
        tasks
    )

    print("Шаг 7. Считаю SQL-метрики продукта...")
    product_summary = calculate_product_summary(product_metrics)

    print("Шаг 8. Генерирую executive summary...")
    executive_summary = generate_executive_summary(
        request_metrics,
        task_metrics,
        team_metrics
    )

    print("Шаг 9. Ищу риски...")
    risks = detect_risks(
        request_metrics,
        task_metrics,
        team_metrics
    )

    print("Шаг 10. Анализирую причины роста обращений...")
    growth_reasons = detect_growth_reasons(
        request_metrics,
        requests_current
    )

    print("Шаг 11. Анализирую тексты обращений...")
    problem_topics = detect_problem_topics(requests_current)

    print("Шаг 12. Генерирую рекомендации...")
    recommendations = generate_recommendations(
        request_metrics,
        task_metrics,
        team_metrics
    )

    print("Шаг 13. Генерирую HTML-отчет...")
    html_output_path = generate_html_report(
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

    print("Шаг 14. Генерирую PPTX-отчет...")
    pptx_output_path = generate_pptx_report(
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

    print("")
    print("ГОТОВО!")
    print(f"HTML-отчет сохранен сюда: {html_output_path}")
    print(f"PPTX-отчет сохранен сюда: {pptx_output_path}")


if __name__ == "__main__":
    main()