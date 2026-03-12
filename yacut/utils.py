import asyncio
import random
import urllib

import aiohttp
import string

from . import app
from .constants import (
    DOWNLOAD_LINK_URL,
    RANDOM_LEN_SHORT_LINK,
    REQUEST_UPLOAD_URL
)
from .models import URLMap

AUTH_HEADERS = {
    'Authorization': f'OAuth {app.config["DISK_TOKEN"]}'
}


def get_short_id():
    chars = string.digits + string.ascii_letters
    while True:
        short_id = ''.join(random.choices(chars, k=RANDOM_LEN_SHORT_LINK))
        if URLMap.query.filter_by(short=short_id).first() is not None:
            continue
        return short_id


async def async_upload_files_to_disk(files):
    if files:
        tasks = []
        async with aiohttp.ClientSession() as session:
            for file in files:
                tasks.append(
                    asyncio.ensure_future(
                        upload_file_and_get_url(session, file)
                    )
                )
            urls = await asyncio.gather(*tasks)
        return urls


async def upload_file_and_get_url(session, file):
    payload = {
        'path': f'app:/{file.filename}',  # noqa: E231
        'overwrite': 'True'
    }
    async with session.get(
        REQUEST_UPLOAD_URL,
        params=payload,
        headers=AUTH_HEADERS
    ) as response:
        data = await response.json()
        upload_url = data['href']
    loop = asyncio.get_event_loop()
    file_data = await loop.run_in_executor(None, file.stream.read)
    async with session.put(
        upload_url,
        data=file_data
    ) as response:
        location = response.headers['Location']
        location = urllib.parse.unquote(location)
        location = location.replace('/disk', '')
    async with session.get(
        DOWNLOAD_LINK_URL,
        params={'path': location},
        headers=AUTH_HEADERS
    ) as response:
        data = await response.json()
        link = data['href']
    return link
