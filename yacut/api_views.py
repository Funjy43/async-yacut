from http import HTTPStatus

from flask import jsonify, request

from . import app, db
from .models import URLMap
from .validators import validate_api_request
from .exceptions import APIUsageError


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_original_link(short_id):
    try:
        url_map = URLMap.get_by_short_id(short_id)
        return jsonify({'url': url_map.original}), HTTPStatus.OK
    except APIUsageError as e:
        return jsonify({'message': e.message}), e.status_code
    except Exception:
        return jsonify(
            {'message': 'Внутренняя ошибка сервера'}
        ), HTTPStatus.INTERNAL_SERVER_ERROR


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)
    error_response = validate_api_request(data)
    if error_response:
        return jsonify(error_response), HTTPStatus.BAD_REQUEST
    custom_id = data.get('short_link') or data.get('custom_id')
    if custom_id == '':
        custom_id = None
    api_data = {
        'url': data['url'],
        'custom_id': custom_id
    }
    try:
        url = URLMap.create_from_dict(api_data)
        return jsonify({
            'url': url.original,
            'short_link': request.host_url + url.short
        }), HTTPStatus.CREATED
    except APIUsageError as e:
        return jsonify({'message': e.message}), e.status_code
    except Exception:
        db.session.rollback()
        return jsonify(
            {'message': 'Внутренняя ошибка сервера'}
        ), HTTPStatus.INTERNAL_SERVER_ERROR
