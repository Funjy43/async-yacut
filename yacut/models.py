from datetime import datetime
from http import HTTPStatus

from yacut import db

from .constants import MAX_LEN_ORIG_LINK, MAX_LEN_SHORT_LINK
from .exceptions import APIUsageError
from .validators import validate_short_link
from .utils import get_short_id


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(
        db.String(MAX_LEN_ORIG_LINK),
        nullable=False,
        index=True
    )
    short = db.Column(
        db.String(MAX_LEN_SHORT_LINK),
        nullable=False,
        unique=True
    )
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    @classmethod
    def get_by_short_id(cls, short_id):
        url = cls.query.filter_by(short=short_id).first()
        if url is None:
            raise APIUsageError('Указанный id не найден', HTTPStatus.NOT_FOUND)
        return url

    @classmethod
    def is_short_id_unique(cls, short_id):
        return cls.query.filter_by(short=short_id).first() is None

    @classmethod
    def generate_unique_short_id(cls):
        while True:
            short_id = get_short_id()
            if cls.is_short_id_unique(short_id):
                return short_id

    @classmethod
    def create(cls, original, custom_id=None):
        if not original:
            raise APIUsageError('"url" является обязательным полем!')
        if custom_id:
            try:
                validate_short_link(custom_id)
            except Exception as e:
                raise APIUsageError(str(e))
            if not cls.is_short_id_unique(custom_id):
                raise APIUsageError(
                    'Предложенный вариант короткой ссылки уже существует.'
                )
            short_id = custom_id
        else:
            short_id = cls.generate_unique_short_id()
        url = cls(original=original, short=short_id)
        db.session.add(url)
        db.session.commit()
        return url

    @classmethod
    def create_from_dict(cls, data):
        if data is None:
            raise APIUsageError('Отсутствует тело запроса')
        original = data.get('url')
        custom_id = data.get('short_link') or data.get('custom_id')
        return cls.create(original, custom_id)
