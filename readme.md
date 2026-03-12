# YaCut
#### Проект YaCut — это сервис для укорачивания ссылок, то есть по замене длинных ссылок на короткие и хранение их в базе Ссылку можно генерировать автоматически на сайте, либо вводить вручную.
#### Дополнительная функция YaCut — загрузка одного или нескольких файлов на Яндекс Диск в асинхронном режиме и предоставление коротких ссылок пользователю для скачивания этих файлов.

## Используемые технологии
* Python 3.13: Основной язык для разработки.
* Фреймворк: Flask.
* База данных: SQLAlchemy(ORM), Flask-Migrate (Alembic) для миграций.
* Асинхронность: aiohttp (для работы с внешними API), asyncio.
* Валидация данных: Flask-WTF / WTForms.
* Тестирование: Pytest (pytest-asyncio, pytest-aiohttp).
* Линтинг: Flake8.
### Как запустить проект Yacut:

Клонировать репозиторий и перейти в него в командной строке:

```
git clone 
```

```
cd yacut
```

Cоздать и активировать виртуальное окружение:

```
python3 -m venv venv
```

* Если у вас Linux/macOS

    ```
    source venv/bin/activate
    ```

* Если у вас windows

    ```
    source venv/scripts/activate
    ```

Установить зависимости из файла requirements.txt:

```
python3 -m pip install --upgrade pip
```

```
pip install -r requirements.txt
```

Создать в директории проекта файл .env с четыремя статичными переменными окружения и одной переменной-токеном для доступа к Yandex Disc:

```
FLASK_APP=yacut
FLASK_ENV=development
SECRET_KEY=your_secret_key
DB=sqlite:///db.sqlite3
DISK_TOKEN=.....
```

Создать базу данных и применить миграции:

```
flask db init
flask db migrate -m "first"
flask db upgrade
```

Запустить проект:

```
flask run
```
###  API Эндпоинты
* /api/id/ — POST-запрос на создание новой короткой ссылки.
* /api/id/<short_id>/ — GET-запрос на получение исходной ссылки по указанному короткому идентификатору.

## Автор: Федоров Антон
