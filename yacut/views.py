from flask import flash, redirect, render_template

from . import app, db
from .forms import FilesForm, URLForm
from .models import URLMap
from .utils import async_upload_files_to_disk, get_short_id
from .validators import validate_short_link


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLForm()
    if form.validate_on_submit():
        original = form.original_link.data
        custom_id = form.custom_id.data
        if custom_id:
            error = validate_short_link(custom_id)
            if error:
                flash(error)
                return render_template('index.html', form=form)
            short_link = custom_id
        else:
            short_link = get_short_id()
        url = URLMap(
            original=original,
            short=short_link
        )
        db.session.add(url)
        db.session.commit()
        flash('Ваша новая ссылка готова!')
        return render_template('index.html', form=form, custom_id=short_link)
    return render_template('index.html', form=form)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = FilesForm()
    results = []
    if form.validate_on_submit():
        uploaded_urls = await async_upload_files_to_disk(form.files.data)
        for file, url in zip(form.files.data, uploaded_urls):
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
