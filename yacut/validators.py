import re

from wtforms.validators import ValidationError

from .constants import MAX_LEN_ORIG_LINK, MAX_LEN_SHORT_LINK


def is_valid_short_id(short_id):
    pattern = r'^[A-Za-z0-9]+$'
    return bool(re.fullmatch(pattern, short_id))


def validate_orig_link(form, field):
    if len(field.data) > MAX_LEN_ORIG_LINK:
        raise ValidationError(
            f'Длина оригинальной ссылки не более {MAX_LEN_ORIG_LINK} символов.'
        )


def validate_custom_id(form, field):
    return validate_short_link(field.data)


def validate_short_link(custom_id):
    if not custom_id:
        return
    if len(custom_id) > MAX_LEN_SHORT_LINK or not is_valid_short_id(custom_id):
        raise ValidationError('Указано недопустимое имя для короткой ссылки')
    from .models import URLMap
    if (
        custom_id == 'files'
        or URLMap.query.filter_by(short=custom_id).first() is not None
    ):
        raise ValidationError(
            'Предложенный вариант короткой ссылки уже существует.'
        )
