from flask import Flask, render_template, request, redirect, url_for, send_file
import os
import gzip
import shutil

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
COMPRESSED_FOLDER = 'compressed'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compressed/', methods=['POST'])
def compress():
    file = request.files['file']

    if file:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        compressed_filename = file.filename + '.gz'
        compressed_path = os.path.join(COMPRESSED_FOLDER, compressed_filename)

        # compress
        with open(filepath, 'rb') as f_in:
            with gzip.open(compressed_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)

        # ukuran file
        original_size = os.path.getsize(filepath)
        compressed_size = os.path.getsize(compressed_path)

        # hitung rasio
        ratio = round((1 - (compressed_size / original_size)) * 100, 2)

        return redirect(url_for(
            'result',
            filename=compressed_filename,
            original=original_size,
            compressed=compressed_size,
            ratio=ratio
        ))

    return "No file uploaded"

@app.route('/result/<filename>')
def result(filename):
    original = request.args.get('original')
    compressed = request.args.get('compressed')
    ratio = request.args.get('ratio')

    # ambil semua file history
    history = os.listdir(COMPRESSED_FOLDER)

    return render_template(
        'result.html',
        filename=filename,
        original=original,
        compressed=compressed,
        ratio=ratio,
        history=history
    )

@app.route('/download/<filename>')
def download(filename):
    path = os.path.join(COMPRESSED_FOLDER, filename)
    return send_file(path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)