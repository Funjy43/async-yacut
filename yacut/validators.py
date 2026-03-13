import re

from wtforms.validators import URL, ValidationError

from .constants import MAX_LEN_ORIG_LINK, MAX_LEN_SHORT_LINK


def is_valid_short_id(short_id):
    pattern = r'^[A-Za-z0-9]+$'
    return bool(re.fullmatch(pattern, short_id))


def validate_url_format(url):
    validator = URL(require_tld=True, message='Некорректный формат URL')

    class FakeField:
        def __init__(self, data):
            self.data = data

    try:
        validator(None, FakeField(url))
        return True
    except ValidationError:
        return False


def validate_api_request(data):
    if data is None:
        return {'message': 'Отсутствует тело запроса'}
    if 'url' not in data:
        return {'message': '"url" является обязательным полем!'}
    url = data['url']
    if not url or not isinstance(url, str):
        return {'message': '"url" является обязательным полем!'}
    if (
        not validate_url_format(url)
        or len(url) > MAX_LEN_ORIG_LINK
    ):
        return {'message': 'Некорректный формат URL'}
    custom_id = data.get('short_link') or data.get('custom_id')
    if custom_id is not None and custom_id != '':
        if (
            not isinstance(custom_id, str)
            or len(custom_id) > MAX_LEN_SHORT_LINK
            or not is_valid_short_id(custom_id)
        ):
            return {'message': 'Указано недопустимое имя для короткой ссылки'}
        if custom_id == 'files':
            return {
                'message': (
                    'Предложенный вариант короткой ссылки уже существует.'
                )
            }
    return None


def validate_orig_link(form, field):
    if len(field.data) > MAX_LEN_ORIG_LINK:
        raise ValidationError(
            f'Длина оригинальной ссылки не более {MAX_LEN_ORIG_LINK} символов.'
        )


def validate_custom_id(form, field):
    if not field.data:
        return
    if (
        len(field.data) > MAX_LEN_SHORT_LINK
        or not is_valid_short_id(field.data)
    ):
        raise ValidationError('Указано недопустимое имя для короткой ссылки')
    if field.data == 'files':
        raise ValidationError(
            'Предложенный вариант короткой ссылки уже существует.'
        )
    from .models import URLMap
    if URLMap.query.filter_by(short=field.data).first() is not None:
        raise ValidationError(
            'Предложенный вариант короткой ссылки уже существует.'
        )
