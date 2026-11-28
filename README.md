# 📼 V/H/S Horror Anthology: ETL Pipeline & Mini-DWH

Сквозной учебный проект по инженерии данных: парсинг вложенных JSON-данных об антологии фильмов ужасов «ЗЛО» (V/H/S), проектирование нормализованной реляционной базы данных в PostgreSQL и построение аналитических витрин с помощью **dbt**.

---

## 🛠 Стек технологий

* **Язык и обработка данных:** Python 3, Pandas, SQLAlchemy, psycopg
* **База данных:** PostgreSQL (в контейнере Docker)
* **Аналитический слой (DWH):** dbt-core (`dbt-postgres`)
* **Инфраструктура и логирование:** Docker Compose, `python-dotenv`, стандартный модуль `logging`

---

## 🏗 Архитектура проекта

Пайплайн разделён на три логических уровня:

1. **Extract & Transform (`etl_pipeline.py`):**
   * Чтение вложенного JSON-файла (`source_data.json`) и разворачивание списков персонажей (`.explode()`).
   * Фильтрация данных, очистка от пропусков и дубликатов, сопоставление внешних ключей (`pd.merge()`).
   * Логирование всех этапов работы и перехват ошибок загрузки (`try / except`).
2. **Load & Storage (`init_db.py`, схема `public`):**
   * Автоматическое создание 4 нормализованных таблиц: `movie`, `segments`, `characters` и связующей таблицы `segment_characters` для реализации связи **Many-to-Many**.
   * Полная перезагрузка данных с каскадной очисткой и сбросом счётчиков (`TRUNCATE ... RESTART IDENTITY CASCADE`).
3. **Analytics Layer (`vhs_analytics/`, схема `marts`):**
   * Трансформация данных средствами **dbt** на чистом SQL.
   * Построение итоговой аналитической витрины `mart_movies_stats` с подсчётом количества сегментов и уникальных персонажей по каждому фильму.
     

<img width="550" height="327" alt="image" src="https://github.com/user-attachments/assets/16e813c7-5778-471d-a948-d96858353ca9" />


---

## 📂 Структура репозитория

```text
vhs-etl-dwh/
├── vhs_analytics/               # Проект dbt для построения витрин данных
│   ├── models/marts/
│   │   └── mart_movies_stats.sql # SQL-модель аналитической витрины
│   └── dbt_project.yml          # Конфигурация dbt
├── etl_pipeline.py              # Основной ETL-скрипт (Extract, Transform, Load)
├── init_db.py                   # Скрипт инициализации схемы БД в PostgreSQL
├── check_db.py                  # Проверочный скрипт с JOIN-выгрузкой в CSV
├── source_data.json             # Исходные данные об антологии
├── docker-compose.yaml          # Конфигурация контейнера PostgreSQL
├── Dockerfile                   # Образ для сборки среды выполнения
├── requirements.txt             # Зависимости Python
└── .env.example                 # Шаблон переменных окружения
```

---

## 🚀 Как запустить проект локально

### 1. Подготовка окружения
Клонируйте репозиторий, создайте виртуальное окружение и установите зависимости:
```bash
git clone https://github.com
cd vhs-etl-dwh

python -m venv .venv
# Активация в Windows (PowerShell):
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 2. Настройка переменных доступа
Создайте файл `.env` в корне проекта на основе шаблона `.env.example` и укажите строку подключения к базе данных:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/vhs_db
```

### 3. Запуск базы данных и ETL-пайплайна
```bash
# Поднимаем PostgreSQL в Docker
docker compose up -d

# Создаём таблицы в схеме public
python init_db.py

# Запускаем загрузку и нормализацию данных
python etl_pipeline.py
```

### 4. Сборка аналитической витрины (dbt)
```bash
cd vhs_analytics
dbt run
```
После выполнения в схеме `marts` базы данных `vhs_db` появится готовая таблица `mart_movies_stats`.
