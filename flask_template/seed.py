"""Sample data for every page.

Run with `uv run flask --app flask_template seed-db` after `init-db`.
The data is fictional, but the people, places and skills are realistic for Dobrich.
"""

from datetime import date, timedelta

import click
from flask.cli import with_appcontext
from werkzeug.security import generate_password_hash

from .models import (
    categories,
    credits,
    events,
    groups,
    initiative_requests,
    lesson_requests,
    lessons,
    mentors,
    messages,
    offers,
    reports,
    reviews,
    threads,
    users,
)

PASSWORD = "Demo1234!"


def _future(days):
    return (date.today() + timedelta(days=days)).isoformat()


def _past(days):
    return (date.today() - timedelta(days=days)).isoformat()


def _add_user(first, last, email, *, password=PASSWORD, **extra):
    user_id = users.create(
        first,
        last,
        email,
        generate_password_hash(password),
        **extra,
    )
    if user_id:
        credits.grant_welcome(user_id)
    return user_id


def _add_offer(user_id, category_id, data):
    payload = {
        "kind": "teach",
        "title": "",
        "category_id": category_id,
        "description": "",
        "level": "beginner",
        "audience": "За всеки, който иска да научи.",
        "duration_minutes": 60,
        "format": "both",
        "availability": "По договаряне",
        "availability_slot": "flexible",
        "image_url": "",
        "initiative": "",
        "credit_cost": 0,
    }
    payload.update(data)
    return offers.create(user_id, payload)


def _complete(
    offer_id, teacher_id, student_id, day, time, *, format="online", place=""
):
    offer = offers.get_raw(offer_id)
    credit_cost = 0 if offer["initiative"] else offer["credit_cost"]
    request_id = lesson_requests.create(
        offer_id,
        student_id,
        teacher_id,
        {
            "message": "Демо заявка за проведено обучение.",
            "proposed_date": day,
            "proposed_time": time,
            "duration_minutes": 60,
            "format": format,
            "place": place,
            "credit_cost": credit_cost,
        },
    )
    lesson_id = lesson_requests.accept(request_id, teacher_id)
    if not lesson_id:
        return None
    result = lessons.complete(lesson_id, teacher_id)
    if result != "ok":
        return None
    return lesson_id


def _pending(offer_id, teacher_id, student_id, day, time, *, format="online", place=""):
    return lesson_requests.create(
        offer_id,
        student_id,
        teacher_id,
        {
            "message": "Здравей! Свободен ли си за обучение?",
            "proposed_date": day,
            "proposed_time": time,
            "duration_minutes": 60,
            "format": format,
            "place": place,
            "credit_cost": 1,
        },
    )


def seed():
    if users.count():
        return

    category_ids = {}
    for index, (name, slug, icon, description) in enumerate(
        (
            (
                "Чужди езици",
                "chuzhdi-ezitsi",
                "🌍",
                "Езици за пътуване, работа и разговор.",
            ),
            (
                "Технологии и програмиране",
                "tehnologii",
                "💻",
                "Компютри, код и дигитални умения.",
            ),
            ("Изкуство и дизайн", "izkustvo", "🎨", "Рисуване, дизайн и творчество."),
            ("Музика", "muzika", "🎵", "Инструменти, пеене и музикални срещи."),
            ("Фотография", "fotografia", "📷", "Светлина, кадър и обработка."),
            ("Готварство", "gotvarstvo", "🍲", "Домашни ястия и кухненски умения."),
            (
                "Практически умения",
                "prakticheski",
                "🛠️",
                "Шиене, градинарство и ремонти.",
            ),
            (
                "Професионално развитие",
                "profesionalno",
                "💼",
                "CV, интервю и работа в екип.",
            ),
            (
                "Спорт и движение",
                "sport",
                "🏃",
                "Движение, разходки и спорт за начинаещи.",
            ),
            (
                "Личностно развитие",
                "lichnostno",
                "🌱",
                "Навици, организация и увереност.",
            ),
        ),
        start=1,
    ):
        category_ids[slug] = categories.create(
            name,
            slug,
            icon,
            description,
            sort_order=index,
            image_url=f"img/categories/{slug}.jpg",
        )

    admin = _add_user(
        "Администратор",
        "Платформа",
        "admin@obmeni.bg",
        password="Admin1234!",
        bio="Поддържа правилата и помага на участниците.",
    )
    users.set_admin(admin, True)
    users.set_verified_adult(admin, True)

    maria = _add_user(
        "Мария",
        "Иванова",
        "maria@obmeni.bg",
        bio="Учителка по немски език. Обичам книгите, разходките и фотографията.",
        interests="езици, фотография, литература",
        preferred_format="both",
        availability="Делници след 18:00, събота сутрин",
        availability_slot="evenings",
        birth_year=1987,
    )
    georgi = _add_user(
        "Георги",
        "Петров",
        "georgi@obmeni.bg",
        bio="Фотограф на свободна практика. Искам да науча немски за работа.",
        interests="фотография, езици, пътувания",
        preferred_format="both",
        availability="Уикенди и вечер след 19:00",
        availability_slot="weekends",
        birth_year=1991,
    )
    elena = _add_user(
        "Елена",
        "Ковачева",
        "elena@obmeni.bg",
        bio="Пианистка и учител по музика. Търся разговорна практика по английски.",
        interests="музика, английски, изкуство",
        preferred_format="in_person",
        availability="Вторник и четвъртък след 17:00",
        availability_slot="weekdays",
        birth_year=1979,
    )
    ivan = _add_user(
        "Иван",
        "Стоянов",
        "ivan@obmeni.bg",
        bio="Програмист. Обичам да обяснявам сложни неща с прости думи.",
        interests="програмиране, китара, технологии",
        preferred_format="both",
        availability="Вечер след 18:00",
        availability_slot="evenings",
        birth_year=1994,
    )
    stefka = _add_user(
        "Стефка",
        "Тодорова",
        "stefka@obmeni.bg",
        bio="Пенсионерка. Искам да се науча да използвам Viber и видеоразговори.",
        interests="готвене, градинарство, семейство",
        preferred_format="in_person",
        availability="Делници преди обед",
        availability_slot="weekdays",
        birth_year=1954,
    )
    nina = _add_user(
        "Нина",
        "Димитрова",
        "nina@obmeni.bg",
        bio="Ученичка в 11 клас. Търся помощ с CV и подготовка за интервю.",
        interests="рисуване, английски, кариера",
        preferred_format="online",
        availability="След 16:00 в делници",
        availability_slot="weekdays",
        birth_year=2010,
        guardian_consent=True,
    )
    daniel = _add_user(
        "Даниел",
        "Колев",
        "mentor@obmeni.bg",
        bio="HR специалист. Доброволно помагам на млади хора с CV и интервю.",
        interests="кариера, HR, образование",
        preferred_format="both",
        availability="Събота сутрин",
        availability_slot="weekends",
        birth_year=1984,
    )

    for user_id in (maria, georgi, elena, daniel):
        users.set_verified_adult(user_id, True)

    offer_ids = {}
    offer_ids["german_teach"] = _add_offer(
        maria,
        category_ids["chuzhdi-ezitsi"],
        {
            "kind": "teach",
            "title": "Немски език за начинаещи",
            "description": (
                "Спокойни уроци по немски за начинаещи. Започваме с поздрави, "
                "представяне и ежедневни фрази. Подходящо за възрастни и ученици."
            ),
            "level": "beginner",
            "audience": "Начинаещи и хора, които са забравили основите.",
            "duration_minutes": 60,
            "format": "both",
            "availability": "Делници след 18:00, събота сутрин",
            "availability_slot": "evenings",
            "credit_cost": 1,
        },
    )
    offer_ids["german_learn"] = _add_offer(
        georgi,
        category_ids["chuzhdi-ezitsi"],
        {
            "kind": "learn",
            "title": "Искам да науча немски за работа",
            "description": (
                "Търся учител по немски за ниво А2. Искам да мога да водя кратки "
                "разговори с клиенти и да пиша имейли. Онлайн е удобно."
            ),
            "level": "beginner",
            "format": "online",
            "availability": "Уикенди и вечер",
            "availability_slot": "weekends",
            "credit_cost": 0,
        },
    )
    offer_ids["photo_teach"] = _add_offer(
        georgi,
        category_ids["fotografia"],
        {
            "kind": "teach",
            "title": "Фотография за начинаещи",
            "description": (
                "Ще покажа как работят светлината, композицията и настройките на "
                "фотоапарата или телефона. Може да снимаме в парка в Добрич."
            ),
            "level": "beginner",
            "audience": "Хора с телефон или фотоапарат без опит.",
            "duration_minutes": 90,
            "format": "in_person",
            "availability": "Събота сутрин",
            "availability_slot": "weekends",
            "credit_cost": 1,
        },
    )
    offer_ids["photo_learn"] = _add_offer(
        maria,
        category_ids["fotografia"],
        {
            "kind": "learn",
            "title": "Искам да снимам по-добре",
            "description": (
                "Търся помощ с композицията и обработката на снимки. Имам телефон "
                "и basic фотоапарат. Мога да преподавам немски в замяна."
            ),
            "level": "beginner",
            "format": "in_person",
            "availability": "Събота сутрин",
            "availability_slot": "weekends",
            "credit_cost": 0,
        },
    )
    offer_ids["piano"] = _add_offer(
        elena,
        category_ids["muzika"],
        {
            "kind": "teach",
            "title": "Пиано за начинаещи",
            "description": (
                "Първи стъпки при пианото: ноти, ритъм и прости песни. Имам "
                "електронно пиано, може да се срещнем в читалище."
            ),
            "level": "beginner",
            "format": "in_person",
            "availability": "Вторник и четвъртък след 17:00",
            "availability_slot": "weekdays",
            "credit_cost": 1,
        },
    )
    offer_ids["english_conversation"] = _add_offer(
        elena,
        category_ids["chuzhdi-ezitsi"],
        {
            "kind": "teach",
            "title": "Разговорен клуб по английски",
            "description": (
                "Малка група за разговорна практика по английски. Подходящо за "
                "ниво А2–B1. Ще говорим за ежедневие, пътувания и работа."
            ),
            "level": "intermediate",
            "audience": "Хора с основни познания по английски.",
            "duration_minutes": 90,
            "format": "in_person",
            "availability": "Сряда 18:00",
            "availability_slot": "evenings",
            "credit_cost": 1,
        },
    )
    offer_ids["programming"] = _add_offer(
        ivan,
        category_ids["tehnologii"],
        {
            "kind": "teach",
            "title": "Основи на програмирането",
            "description": (
                "Първи стъпки с Python: променливи, условия, цикли и малка програма. "
                "Част от „Първа възможност“ — напълно безплатно за ученици."
            ),
            "level": "beginner",
            "audience": "Ученици и студенти без опит.",
            "duration_minutes": 60,
            "format": "online",
            "availability": "Вечер след 18:00",
            "availability_slot": "evenings",
            "initiative": "first",
            "credit_cost": 0,
        },
    )
    offer_ids["guitar"] = _add_offer(
        ivan,
        category_ids["muzika"],
        {
            "kind": "learn",
            "title": "Искам да науча китара",
            "description": (
                "Търся човек, който да ми покаже основни акорди и ритъм. Имам "
                "акустична китара и мога да преподавам Python."
            ),
            "level": "beginner",
            "format": "in_person",
            "availability": "Вечер след 19:00",
            "availability_slot": "evenings",
            "credit_cost": 0,
        },
    )
    offer_ids["cooking"] = _add_offer(
        stefka,
        category_ids["gotvarstvo"],
        {
            "kind": "teach",
            "title": "Традиционни добруджански ястия",
            "description": (
                "Ще покажа как се приготвят домашни питки и традиционни ястия. "
                "Мога да преподавам в читалище, с продукти от участниците."
            ),
            "level": "beginner",
            "audience": "Всички, които обичат домашна кухня.",
            "duration_minutes": 120,
            "format": "in_person",
            "availability": "Събота преди обед",
            "availability_slot": "weekends",
            "credit_cost": 1,
        },
    )
    offer_ids["phone_help"] = _add_offer(
        maria,
        category_ids["tehnologii"],
        {
            "kind": "teach",
            "title": "Смартфон и Viber за възрастни",
            "description": (
                "Търпеливо обяснявам как се изпращат снимки, как се провежда "
                "видеоразговор и как да разпознаваме измамни съобщения."
            ),
            "level": "beginner",
            "audience": "Възрастни хора без опит със смартфон.",
            "duration_minutes": 60,
            "format": "in_person",
            "availability": "Понеделник и сряда преди обед",
            "availability_slot": "weekdays",
            "initiative": "connected",
            "credit_cost": 0,
        },
    )
    offer_ids["cv_help"] = _add_offer(
        daniel,
        category_ids["profesionalno"],
        {
            "kind": "teach",
            "title": "CV и подготовка за интервю",
            "description": (
                "Доброволна помощ с CV, мотивационно писмо и подготовка за "
                "интервю. Работя в HR и мога да дам конкретна обратна връзка."
            ),
            "level": "beginner",
            "audience": "Ученици, студенти и млади хора без опит.",
            "duration_minutes": 60,
            "format": "both",
            "availability": "Събота сутрин",
            "availability_slot": "weekends",
            "initiative": "first",
            "credit_cost": 0,
        },
    )
    offer_ids["drawing"] = _add_offer(
        elena,
        category_ids["izkustvo"],
        {
            "kind": "teach",
            "title": "Рисуване с молив за начинаещи",
            "description": (
                "Основи на формата, светлосенките и композицията. Подходящо за "
                "деца и възрастни. Материалите са прости — молив и хартия."
            ),
            "level": "beginner",
            "duration_minutes": 90,
            "format": "in_person",
            "availability": "Събота след обед",
            "availability_slot": "weekends",
            "initiative": "local",
            "credit_cost": 0,
        },
    )
    offer_ids["garden"] = _add_offer(
        stefka,
        category_ids["prakticheski"],
        {
            "kind": "teach",
            "title": "Градинарство на балкона",
            "description": (
                "Ще покажа как да отглеждаш подправки и домати в саксии. "
                "Подходящо за начинаещи без двор."
            ),
            "level": "beginner",
            "duration_minutes": 60,
            "format": "in_person",
            "availability": "Неделя преди обед",
            "availability_slot": "weekends",
            "credit_cost": 1,
        },
    )

    groups_ids = {}
    groups_ids["german"] = groups.create(
        maria,
        "Немски език за начинаещи",
        (
            "Група за хора, които започват с немски. "
            "Споделяме ресурси и се срещаме в библиотеката."
        ),
        category_ids["chuzhdi-ezitsi"],
        "Сряда 18:00, Регионална библиотека „Дора Габе“",
    )
    groups_ids["coders"] = groups.create(
        ivan,
        "Млади програмисти",
        "Ученици и студенти, които искат да учат програмиране заедно. Безплатни срещи.",
        category_ids["tehnologii"],
        "Събота 11:00, Младежки център",
    )
    groups_ids["photo"] = groups.create(
        georgi,
        "Любители на фотографията",
        "Разходки с фотоапарат из Добрич и обратна връзка за снимките.",
        category_ids["fotografia"],
        "Събота 9:00, парк „Свети Георги“",
    )
    groups_ids["garden"] = groups.create(
        stefka,
        "Градинарство за начинаещи",
        "Споделяме опит за балконски градини, подправки и сезонни цветя.",
        category_ids["prakticheski"],
        "Неделя 10:00, читалище",
    )
    groups_ids["creative"] = groups.create(
        elena,
        "Творческа работилница",
        "Рисуване, музика и малки творчески проекти за всички възрасти.",
        category_ids["izkustvo"],
        "Петък 17:30, културен център",
    )
    for group_id, member_ids in (
        (groups_ids["german"], (georgi, ivan)),
        (groups_ids["coders"], (nina, daniel)),
        (groups_ids["photo"], (maria, elena)),
        (groups_ids["garden"], (elena,)),
        (groups_ids["creative"], (nina, stefka)),
    ):
        for member_id in member_ids:
            groups.join(group_id, member_id)

    event_ids = {}
    event_ids["photo"] = events.create(
        georgi,
        {
            "title": "Безплатна фотографска работилница",
            "description": (
                "Разходка с фотоапарат или телефон из Добрич. Ще говорим за "
                "светлина, композиция и как да обработим снимките. За начинаещи."
            ),
            "category_id": category_ids["fotografia"],
            "group_id": groups_ids["photo"],
            "initiative": "local",
            "event_date": _future(5),
            "start_time": "10:00",
            "end_time": "12:00",
            "venue_type": "public_space",
            "venue_name": "Парк „Свети Георги“, Добрич",
            "capacity": 15,
            "is_free": True,
        },
    )
    event_ids["english"] = events.create(
        elena,
        {
            "title": "Разговорен клуб по английски",
            "description": (
                "Малка група за разговорна практика. Ще говорим за пътувания, "
                "храна и ежедневие. Ниво А2–B1, без такси."
            ),
            "category_id": category_ids["chuzhdi-ezitsi"],
            "group_id": None,
            "initiative": "local",
            "event_date": _future(8),
            "start_time": "18:00",
            "end_time": "19:30",
            "venue_type": "youth_center",
            "venue_name": "Младежки център, Добрич",
            "capacity": 20,
            "is_free": True,
        },
    )
    event_ids["code"] = events.create(
        ivan,
        {
            "title": "Въведение в програмирането",
            "description": (
                "Първи стъпки с Python на живо. Носи лаптоп, ако имаш. Ще "
                "направим малка програма и ще отговорим на въпроси."
            ),
            "category_id": category_ids["tehnologii"],
            "group_id": groups_ids["coders"],
            "initiative": "local",
            "event_date": _future(12),
            "start_time": "11:00",
            "end_time": "13:00",
            "venue_type": "school",
            "venue_name": "Профилирана гимназия, Добрич",
            "capacity": 18,
            "is_free": True,
        },
    )
    event_ids["digital"] = events.create(
        maria,
        {
            "title": "Дигитална помощ за възрастни хора",
            "description": (
                "Групова работилница за смартфон, Viber, видеоразговори и "
                "разпознаване на измами. Може да дойдеш с въпроси."
            ),
            "category_id": category_ids["tehnologii"],
            "group_id": None,
            "initiative": "connected",
            "event_date": _future(3),
            "start_time": "10:00",
            "end_time": "11:30",
            "venue_type": "library",
            "venue_name": "Регионална библиотека „Дора Габе“",
            "capacity": 12,
            "is_free": True,
        },
    )
    event_ids["career"] = events.create(
        daniel,
        {
            "title": "CV и кариерна работилница за ученици",
            "description": (
                "Как се пише CV без опит, какво да кажем на интервю и как да "
                "представим училищни проекти. Доброволческа работилница."
            ),
            "category_id": category_ids["profesionalno"],
            "group_id": None,
            "initiative": "first",
            "event_date": _future(10),
            "start_time": "17:00",
            "end_time": "18:30",
            "venue_type": "chitalishte",
            "venue_name": "Читалище „Йордан Йовков“, Добрич",
            "capacity": 25,
            "is_free": True,
        },
    )
    event_ids["past_drawing"] = events.create(
        elena,
        {
            "title": "Урок по рисуване за начинаещи",
            "description": (
                "Минала безплатна работилница за основни форми и светлосенки. "
                "Материалите бяха осигурени от участниците."
            ),
            "category_id": category_ids["izkustvo"],
            "group_id": groups_ids["creative"],
            "initiative": "local",
            "event_date": _past(7),
            "start_time": "17:00",
            "end_time": "19:00",
            "venue_type": "cultural_center",
            "venue_name": "Културен център, Добрич",
            "capacity": 10,
            "is_free": True,
        },
    )

    for event_id, user_id in (
        (event_ids["photo"], maria),
        (event_ids["photo"], elena),
        (event_ids["english"], georgi),
        (event_ids["code"], nina),
        (event_ids["digital"], stefka),
        (event_ids["career"], nina),
        (event_ids["career"], ivan),
    ):
        events.register(event_id, user_id)

    lesson_ids = []

    completed = [
        (offer_ids["german_teach"], maria, georgi, _past(21), "18:00", "online", ""),
        (
            offer_ids["photo_teach"],
            georgi,
            maria,
            _past(14),
            "10:00",
            "in_person",
            "Парк „Свети Георги“, Добрич",
        ),
        (offer_ids["programming"], ivan, nina, _past(10), "18:30", "online", ""),
        (
            offer_ids["piano"],
            elena,
            stefka,
            _past(6),
            "17:00",
            "in_person",
            "Читалище „Йордан Йовков“, Добрич",
        ),
    ]
    for offer_id, teacher_id, student_id, day, time, lesson_format, place in completed:
        lesson_id = _complete(
            offer_id,
            teacher_id,
            student_id,
            day,
            time,
            format=lesson_format,
            place=place,
        )
        if lesson_id:
            lesson_ids.append(lesson_id)

    if len(lesson_ids) >= 2:
        reviews.create(
            lesson_ids[0], georgi, 5, "Много ясно обяснение и спокойно темпо."
        )
        reviews.create(lesson_ids[0], maria, 5, "Сериозен ученик, дойде подготвен.")
        reviews.create(
            lesson_ids[1], maria, 5, "Научих много за светлината и композицията."
        )
        reviews.create(
            lesson_ids[1], georgi, 5, "Любознателна и точна. Готина разходка."
        )
    if len(lesson_ids) >= 3:
        reviews.create(lesson_ids[2], nina, 5, "Най-накрая разбрах циклите. Благодаря!")
        reviews.create(lesson_ids[2], ivan, 5, "Бързо схваща, задава добри въпроси.")
    if len(lesson_ids) >= 4:
        reviews.create(lesson_ids[3], stefka, 4, "Много търпелива и мила учителка.")
        reviews.create(lesson_ids[3], elena, 5, "Редовна и старателна ученичка.")

    upcoming_one = _pending(offer_ids["german_teach"], maria, ivan, _future(2), "18:00")
    if upcoming_one:
        lesson_requests.accept(upcoming_one, maria)
    upcoming_two = _pending(
        offer_ids["photo_teach"],
        georgi,
        elena,
        _future(4),
        "10:00",
        format="in_person",
        place="Парк „Свети Георги“, Добрич",
    )
    if upcoming_two:
        lesson_requests.accept(upcoming_two, georgi)

    _pending(
        offer_ids["english_conversation"],
        elena,
        nina,
        _future(6),
        "18:00",
        format="in_person",
        place="Младежки център, Добрич",
    )
    _pending(
        offer_ids["phone_help"],
        maria,
        stefka,
        _future(3),
        "10:00",
        format="in_person",
        place="Регионална библиотека „Дора Габе“",
    )
    _pending(
        offer_ids["cv_help"],
        daniel,
        nina,
        _future(9),
        "11:00",
        format="online",
        place="",
    )

    thread_one = threads.get_or_create(maria, georgi)
    messages.create(
        thread_one,
        georgi,
        (
            "Здравей, Мария! Видях обявата ти за немски. "
            "Мога ли да започнем с онлайн урок?"
        ),
    )
    messages.create(
        thread_one,
        maria,
        (
            "Здравей, Георги! Разбира се. Предлагам четвъртък след 18:00. "
            "Ще ти пратя темите предварително."
        ),
    )
    messages.create(
        thread_one,
        georgi,
        "Четвъртък е чудесно. Благодаря!",
    )
    threads.mark_read(thread_one, maria)

    thread_two = threads.get_or_create(maria, ivan)
    messages.create(
        thread_two,
        ivan,
        "Здравей! Потвърдих урока за немски. Може ли да е онлайн?",
    )
    messages.create(
        thread_two,
        maria,
        "Да, онлайн е удобно. До скоро!",
    )

    thread_three = threads.get_or_create(nina, daniel)
    messages.create(
        thread_three,
        nina,
        "Здравейте! Изпратих заявка за помощ с CV. Мога ли да прикача линк?",
    )

    initiative_requests.create(
        stefka,
        {
            "initiative": "connected",
            "request_type": "need_help",
            "topic": "Viber и видеоразговори",
            "details": (
                "Имам смартфон, но не знам как да изпращам снимки "
                "и да провеждам видеоразговор."
            ),
            "preferred_format": "in_person",
            "availability": "Делници преди обед",
            "on_behalf_name": "",
            "consent": False,
        },
    )
    initiative_requests.create(
        maria,
        {
            "initiative": "connected",
            "request_type": "volunteer",
            "topic": "Смартфон, Viber, електронна поща",
            "details": (
                "Мога да помагам в библиотеката в понеделник и сряда преди обед."
            ),
            "preferred_format": "in_person",
            "availability": "Понеделник и сряда 10:00–12:00",
            "on_behalf_name": "",
            "consent": False,
        },
    )
    initiative_requests.create(
        nina,
        {
            "initiative": "first",
            "request_type": "mentee",
            "topic": "CV за първа работа",
            "details": (
                "Нямам трудов опит. Искам помощ как да представя "
                "училищни проекти и доброволчество."
            ),
            "preferred_format": "online",
            "availability": "След 16:00",
            "attachment_url": "",
        },
    )
    initiative_requests.create(
        nina,
        {
            "initiative": "first",
            "request_type": "feedback",
            "topic": "Обратна връзка за портфолио",
            "details": "Правя портфолио с рисунки и искам да знам как да го подредя.",
            "preferred_format": "online",
            "availability": "След 16:00",
            "attachment_url": "",
        },
    )
    initiative_requests.create(
        daniel,
        {
            "initiative": "first",
            "request_type": "mentor",
            "topic": "Менторство в HR и интервю",
            "details": (
                "Осем години опит в подбор на хора. Мога да помагам събота сутрин."
            ),
            "preferred_format": "both",
            "availability": "Събота 9:00–12:00",
        },
    )
    initiative_requests.create(
        elena,
        {
            "initiative": "local",
            "request_type": "organizer",
            "topic": "Разговорен клуб по английски",
            "details": (
                "Искам да организирам малка група в младежкия център. "
                "Търся съорганизатор."
            ),
            "preferred_format": "in_person",
            "availability": "Сряда 18:00",
        },
    )
    initiative_requests.create(
        georgi,
        {
            "initiative": "local",
            "request_type": "volunteer",
            "topic": "Фотографска разходка",
            "details": "Мога да водя безплатна разходка с фотоапарат в парка.",
            "preferred_format": "in_person",
            "availability": "Събота сутрин",
        },
    )

    mentors.upsert(
        daniel,
        "HR специалист с 8 години опит",
        (
            "Работил съм по подбор на хора в производствени и технологични компании. "
            "Помагал съм на млади хора с първо CV и подготовка за интервю."
        ),
        "CV, мотивационно писмо, интервю, кариерна ориентация",
        "Бакалавър по управление на човешките ресурси; вътрешни обучения по интервюта.",
        "Събота 9:00–12:00",
    )
    mentors.set_verified(daniel, True)
    mentors.upsert(
        elena,
        "Учител по музика",
        (
            "Преподавам пиано и солфеж от 12 години. Мога да помогна с увереност "
            "при представяне и творческо портфолио."
        ),
        "Музика, сценично присъствие, творческо портфолио",
        "Магистър по музикална педагогика.",
        "Вторник и четвъртък след 17:00",
    )

    reports.create(
        ivan,
        "other",
        "Демо доклад за преглед на административния панел.",
        reported_offer_id=offer_ids["cooking"],
    )

    # The demo intentionally starts without blocked people.


@click.command("seed-db")
@with_appcontext
def seed_db_command():
    """Fill the database with sample data."""
    seed()
    click.echo("Added sample data.")


def init_app(app):
    app.cli.add_command(seed_db_command)
