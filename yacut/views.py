from flask import flash, redirect, render_template

from . import app, db
from .forms import FilesForm, URLForm
from .models import URLMap
from .utils import async_upload_files_to_disk, get_short_id


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLForm()
    if form.validate_on_submit():
        original = form.original_link.data
        custom_id = form.custom_id.data
        if not custom_id:
            custom_id = get_short_id()
        elif (
            custom_id == 'files' or
            URLMap.query.filter_by(short=custom_id).first() is not None
        ):
            flash('Предложенный вариант короткой ссылки уже существует.')
            return render_template('index.html', form=form)
        url = URLMap(
            original=original,
            short=custom_id
        )
        db.session.add(url)
        db.session.commit()
        flash('Ваша новая ссылка готова!')
        return render_template('index.html', form=form, custom_id=custom_id)
    return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = FilesForm()
    results = []
    if form.validate_on_submit():
        uploaded_urls = await async_upload_files_to_disk(form.files.data)
        for file, url in zip(form.files.data, uploaded_urls):
            custom_id = get_short_id()
            while URLMap.query.filter_by(short=custom_id).first() is not None:
                custom_id = get_short_id()
            new_map = URLMap(
                original=url,
                short=custom_id
            )
            db.session.add(new_map)
            results.append({
                'filename': file.filename,
                'short_url': custom_id
            })
        db.session.commit()
    return render_template('add_files.html', form=form, results=results)


@app.route('/<string:short_id>')
def redirect_to_url(short_id):
    url = URLMap.query.filter_by(short=short_id).first_or_404()
    return redirect(url.original)


@app.context_processor
def inject_now():
    from datetime import datetime
    return {'now': datetime.now()}
