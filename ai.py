def generate_executive_summary(request_metrics, task_metrics, team_metrics):
    summary = []

    summary.append(
        f"За последнюю неделю поступило {request_metrics['requests_count']} обращений, "
        f"изменение к предыдущей неделе составило {request_metrics['dynamics_percent']}%."
    )

    summary.append(
        f"Доля нарушений SLA составила {request_metrics['sla_breach_share']}%, "
        f"среднее время решения — {request_metrics['avg_resolution_hours']} часов."
    )

    summary.append(
        f"В текущем спринте находится {task_metrics['current_sprint_tasks_count']} задач, "
        f"из них просрочено {task_metrics['overdue_tasks_count']}, "
        f"заблокировано {task_metrics['blocked_tasks_count']}."
    )

    summary.append(
        f"Количество задач без исполнителя: {task_metrics['unassigned_tasks_count']}. "
        f"Количество задач, связанных с обращениями: {task_metrics['linked_tasks_count']}."
    )

    overloaded = [p for p in team_metrics if p["over_capacity"]]

    if overloaded:
        names = ", ".join([p["person"] for p in overloaded])
        summary.append(f"Обнаружена перегрузка участников команды: {names}.")
    else:
        summary.append("Критичной перегрузки участников команды не обнаружено.")

    if request_metrics["reopened_count"] > 0:
        summary.append(
            f"Повторно открыто {request_metrics['reopened_count']} обращений, "
            f"что может указывать на недостаточное качество первичного решения."
        )
    else:
        summary.append("Повторно открытых обращений за неделю не обнаружено.")

    if request_metrics["dynamics_percent"] > 0:
        summary.append(
            "Рост обращений требует проверки причин: возможны повторяющиеся дефекты, "
            "недостаточная документация или нехватка capacity на поддержку."
        )
    else:
        summary.append(
            "Роста обращений относительно предыдущей недели не наблюдается."
        )

    summary.append(
        "Основной фокус на следующую неделю — снижение SLA-нарушений, "
        "разбор заблокированных задач и перераспределение нагрузки."
    )

    return summary


def detect_risks(request_metrics, task_metrics, team_metrics):
    risks = []

    if request_metrics["dynamics_percent"] > 20:
        risks.append("Рост количества обращений более чем на 20% к прошлой неделе.")

    if request_metrics["sla_breach_share"] > 20:
        risks.append("Высокая доля нарушений SLA.")

    if request_metrics["reopened_count"] > 0:
        risks.append("Есть повторно открытые обращения.")

    if task_metrics["overdue_tasks_count"] > 0:
        risks.append("Есть просроченные задачи в текущем спринте.")

    if task_metrics["blocked_tasks_count"] > 0:
        risks.append("Есть заблокированные задачи, которые могут сорвать сроки.")

    if task_metrics["unassigned_tasks_count"] > 0:
        risks.append("Есть задачи без исполнителя.")

    for person in team_metrics:
        if person["over_capacity"]:
            risks.append(
                f"{person['person']} перегружен: загрузка {person['load_percent']}%."
            )

    if not risks:
        risks.append("Критичных рисков не выявлено.")

    return risks


def detect_growth_reasons(request_metrics, requests_current):
    reasons = []

    if request_metrics["dynamics_percent"] <= 0:
        reasons.append("Роста обращений относительно предыдущей недели нет.")
        return reasons

    top_types = request_metrics["top_request_types"]
    top_departments = request_metrics["top_departments"]

    if top_types:
        main_type = list(top_types.keys())[0]
        reasons.append(
            f"Основной вклад в обращения даёт тип: {main_type}."
        )

    if top_departments:
        main_department = list(top_departments.keys())[0]
        reasons.append(
            f"Больше всего обращений поступает от подразделения: {main_department}."
        )

    breached = requests_current[requests_current["sla_breached"] == True]

    if len(breached) > 0:
        reasons.append(
            "Часть роста может быть связана с накоплением сложных обращений, "
            "по которым уже есть SLA-нарушения."
        )

    if request_metrics["reopened_count"] > 0:
        reasons.append(
            "Повторные открытия могут увеличивать общий объём обращений и нагрузку."
        )

    return reasons


def detect_problem_topics(requests_current):
    text = " ".join(requests_current["text"].fillna("").astype(str)).lower()

    topics = []

    keywords = {
        "Отчетность / качество данных": [
            "отчет",
            "отчетность",
            "данные",
            "остатки",
            "не сходятся",
            "неверные"
        ],
        "Платежи": [
            "платеж",
            "платежи",
            "зависают",
            "проходит",
            "перевод"
        ],
        "KYC / комплаенс": [
            "kyc",
            "проверка",
            "комплаенс",
            "клиент"
        ],
        "Дашборды": [
            "дашборд",
            "витрина",
            "метрика",
            "показатель"
        ],
    }

    for topic, words in keywords.items():
        count = 0

        for word in words:
            if word in text:
                count += 1

        if count > 0:
            topics.append(topic)

    if not topics:
        topics.append("Явных повторяющихся тем не найдено.")

    return topics


def generate_recommendations(request_metrics, task_metrics, team_metrics):
    recommendations = []

    overloaded = [p for p in team_metrics if p["over_capacity"]]
    underloaded = [
        p for p in team_metrics
        if p["load_percent"] < 80 and p["person"] != "Не назначен"
    ]

    if overloaded and underloaded:
        from_person = overloaded[0]["person"]
        to_person = underloaded[0]["person"]

        recommendations.append({
            "title": f"Передать часть задач от {from_person} к {to_person}",
            "reason": (
                f"{from_person} загружен на {overloaded[0]['load_percent']}%, "
                f"а {to_person} загружен на {underloaded[0]['load_percent']}%."
            ),
            "effect": "Снижение риска просрочки и нарушения SLA."
        })

    if task_metrics["blocked_tasks_count"] > 0:
        recommendations.append({
            "title": "Разобрать заблокированные задачи",
            "reason": "Блокировки мешают закрытию задач текущего спринта.",
            "effect": "Повышение предсказуемости выполнения спринта."
        })

    if task_metrics["unassigned_tasks_count"] > 0:
        recommendations.append({
            "title": "Назначить исполнителей на задачи без владельца",
            "reason": "Задачи без исполнителя не имеют ответственного за результат.",
            "effect": "Снижение риска потери задач."
        })

    if request_metrics["sla_breach_share"] > 20:
        recommendations.append({
            "title": "Сфокусироваться на обращениях с высоким SLA-риском",
            "reason": "Доля нарушений SLA выше комфортного уровня.",
            "effect": "Улучшение качества сервиса для внутренних клиентов."
        })

    if request_metrics["reopened_count"] > 0:
        recommendations.append({
            "title": "Разобрать причины повторных открытий",
            "reason": "Повторные открытия могут означать, что обращения закрываются некачественно.",
            "effect": "Снижение повторной нагрузки на команду."
        })

    if not recommendations:
        recommendations.append({
            "title": "Продолжить мониторинг нагрузки и SLA",
            "reason": "Критичных отклонений не выявлено.",
            "effect": "Сохранение стабильности работы команды."
        })

    return recommendations