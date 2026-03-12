from http import HTTPStatus

from flask import jsonify, request

from . import app, db
from .error_handlers import APIUsageError
from .models import URLMap
from .validators import validate_short_link
from .utils import get_short_id


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_original_link(short_id):
    url = URLMap.query.filter_by(short=short_id).first()
    if url is None:
        raise APIUsageError('Указанный id не найден', HTTPStatus.NOT_FOUND)
    return jsonify({'url': url.original}), HTTPStatus.OK


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)
    if data is None:
        raise APIUsageError(
            'Отсутствует тело запроса'
        )
    url = data.get('url')
    if not url:
        raise APIUsageError(
            '\"url\" является обязательным полем!'
        )
    short_link = data.get('short_link') or data.get('custom_id')
    if not short_link:
        short_link = get_short_id()
    else:
        try:
            validate_short_link(short_link)
        except Exception as e:
            raise APIUsageError(str(e))
    new_url = URLMap(
        original=url,
        short=short_link
    )
    db.session.add(new_url)
    db.session.commit()
    return jsonify(
        {'url': url, 'short_link': request.host_url + short_link}
    ), HTTPStatus.CREATED
