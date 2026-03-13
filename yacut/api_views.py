from http import HTTPStatus

from flask import jsonify, request

from . import app
from .error_handlers import APIUsageError
from .models import URLMap


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_original_link(short_id):
    """
    Использование async и await вызывает ошибку тестов и требует включения
    асинхронности для get_by_short_id, но это также вызывает еще больше ошибок
    тестов, судя по интернету здесь по-хорошему нужен либо FastApi, либо
    асинхронный SQLAlchemy.
    Замена ключа 'url' на 'url_map' вызывает ошибку тестов вида
    'ключ должен быть именно url'
    """
    try:
        url = URLMap.get_by_short_id(short_id)
        return jsonify({'url': url.original}), HTTPStatus.OK
    except APIUsageError as e:
        raise e


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)
    try:
        url = URLMap.create_from_dict(data)
        return jsonify(
            {'url': url.original, 'short_link': request.host_url + url.short}
        ), HTTPStatus.CREATED
    except APIUsageError as e:
        raise e
