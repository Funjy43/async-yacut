from flask import flash, redirect, render_template

from . import app
from .forms import FilesForm, URLForm
from .models import URLMap
from .utils import async_upload_files_to_disk
from .exceptions import APIUsageError


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLForm()
    if form.validate_on_submit():
        original = form.original_link.data
        custom_id = form.custom_id.data
        try:
            url = URLMap.create(original, custom_id)
            flash('Ваша новая ссылка готова!')
            return render_template(
                'index.html', form=form, custom_id=url.short
            )
        except APIUsageError as e:
            flash(str(e))
            return render_template('index.html', form=form)
        except Exception:
            flash('Произошла ошибка при создании ссылки')
            return render_template('index.html', form=form)
    return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = FilesForm()
    results = []
    if form.validate_on_submit():
        try:
            uploaded_urls = await async_upload_files_to_disk(form.files.data)
            for file, url in zip(form.files.data, uploaded_urls):
                try:
                    new_map = URLMap.create(url, None)
                    results.append({
                        'filename': file.filename,
                        'short_url': new_map.short
                    })
                except APIUsageError as e:
                    flash(f'Ошибка для файла {file.filename}: {str(e)}')
                except Exception:
                    flash(f'Неожиданная ошибка для файла {file.filename}')
            if results:
                flash(f'Успешно загружено {len(results)} файлов')
        except Exception:
            flash('Ошибка при загрузке файлов на диск')
    return render_template('add_files.html', form=form, results=results)


@app.route('/<string:short_id>')
def redirect_to_url(short_id):
    url = URLMap.query.filter_by(short=short_id).first_or_404()
    return redirect(url.original)


@app.context_processor
def inject_now():
    from datetime import datetime
    return {'now': datetime.now()}
