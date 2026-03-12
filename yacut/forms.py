from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import SubmitField, URLField
from wtforms.validators import DataRequired, Optional, URL

from .validators import validate_orig_link, validate_custom_id


class URLForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            DataRequired(message='Обязательное поле'),
            URL(message='Некорректный адрес', require_tld=True),
            validate_orig_link
        ]
    )
    custom_id = URLField(
        'Ваш вариант короткой ссылки',
        validators=[
            Optional(),
            validate_custom_id
        ]
    )
    submit = SubmitField('Сгенерировать')


class FilesForm(FlaskForm):
    files = MultipleFileField(
        'Файл(ы) не выбран(ы)',
        validators=[
            DataRequired(message='Выберите файл(ы)'),
        ]
    )
    submit = SubmitField('Загрузить')
