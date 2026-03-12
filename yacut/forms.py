from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, Regexp, URL

from .constants import MAX_LEN_ORIG_LINK, MAX_LEN_SHORT_LINK
# from .validators import ValidateShortURL


class URLForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            Length(
                max=MAX_LEN_ORIG_LINK,
                message='Слишком длинная ссылка'
            ),
            DataRequired(message='Обязательное поле'),
            URL(message='Некорректный адрес', require_tld=True)
        ]
    )
    custom_id = URLField(
        'Ваш вариант короткой ссылки',
        validators=[
            Length(1, MAX_LEN_SHORT_LINK),
            Optional(),
            Regexp(
                r'^[A-Za-z0-9]+$',
                message='Допустимы только латинские буквы и цифры'
            )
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
