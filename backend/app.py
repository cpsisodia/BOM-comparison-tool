import os
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from database import db, Comparison
from parser import parse_bom
from compare import compare_boms
import json

# Get the absolute path to the directory containing app.py
basedir = os.path.abspath(os.path.dirname(__file__))

# Set the template folder to be one level up from the backend directory
app = Flask(__name__, template_folder=os.path.join(basedir, '..', 'templates'), static_folder=os.path.join(basedir, '..', 'static'))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///../database/bom_comparison.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = '../uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload size

db.init_app(app)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Create tables within the application context
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'master_file' not in request.files or not request.files.getlist('target_files'):
        return jsonify({'error': 'No master file or target files provided'}), 400

    master_file = request.files['master_file']
    target_files = request.files.getlist('target_files')

    if master_file.filename == '':
        return jsonify({'error': 'No selected master file'}), 400

    if not target_files or all(f.filename == '' for f in target_files):
        return jsonify({'error': 'No selected target files'}), 400

    # Save master file
    master_filename = secure_filename(master_file.filename)
    master_filepath = os.path.join(app.config['UPLOAD_FOLDER'], master_filename)
    master_file.save(master_filepath)

    # Save target files
    target_filepaths = []
    for file in target_files:
        if file.filename != '':
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            target_filepaths.append((filename, filepath)) # Store filename and path

    return jsonify({
        'master_file_path': master_filepath,
        'target_files_info': [{'filename': f, 'filepath': p} for f, p in target_filepaths]
    }), 200

@app.route('/compare', methods=['POST'])
def compare_boms_endpoint():
    data = request.get_json()
    master_file_path = data.get('master_file_path')
    target_files_info = data.get('target_files_info')

    if not master_file_path or not target_files_info:
        return jsonify({'error': 'Missing master file path or target files info'}), 400

    try:
        master_df = parse_bom(master_file_path)
        if master_df is None:
            return jsonify({'error': f'Failed to parse master BOM file: {os.path.basename(master_file_path)}. Please check the file format and content.'}), 400
        
        target_dfs_data = []
        for info in target_files_info:
            filename = info['filename']
            filepath = info['filepath']
            target_df = parse_bom(filepath)
            if target_df is None:
                return jsonify({'error': f'Failed to parse target BOM file: {filename}. Please check the file format and content.'}), 400
            target_dfs_data.append((filename, target_df))

        comparison_result = compare_boms(master_df, target_dfs_data)

        # Store comparison in DB
        target_filenames_str = ",".join([info['filename'] for info in target_files_info])
        new_comparison = Comparison(
            master_file=os.path.basename(master_file_path),
            target_file=target_filenames_str,
            comparison_json=json.dumps(comparison_result)
        )
        db.session.add(new_comparison)
        db.session.commit()

        return jsonify({'comparison_id': new_comparison.id, 'result': comparison_result}), 200

    except Exception as e:
        app.logger.error(f"Error during comparison: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download/<int:comparison_id>', methods=['GET'])
def download_comparison(comparison_id):
    comparison = Comparison.query.get_or_404(comparison_id)
    
    # Create a downloadable JSON file
    response = jsonify(json.loads(comparison.comparison_json))
    response.headers["Content-Disposition"] = f"attachment; filename=comparison_{comparison_id}.json"
    return response

if __name__ == '__main__':
    app.run(debug=True)