import os
from flask import Flask, render_template, request, send_file
import pandas as pd
import io

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    if file.filename == '':
        return 'Файл не выбран'
    
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    
    df = pd.read_csv(filepath)
    table_html = df.to_html(classes='table table-striped', index=False)
    
    return render_template('table.html', table=table_html, filename=file.filename, columns=df.columns.tolist())

@app.route('/filter', methods=['POST'])
def filter_data():
    filename = request.form['filename']
    column = request.form['column']
    value = request.form['value']
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    df = pd.read_csv(filepath)
    
    filtered_df = df[df[column].astype(str).str.contains(value, case=False, na=False)]
    table_html = filtered_df.to_html(classes='table table-striped', index=False)
    
    return render_template('table.html', table=table_html, filename=filename, columns=df.columns.tolist())

@app.route('/sort', methods=['POST'])
def sort_data():
    filename = request.form['filename']
    column = request.form['column']
    order = request.form['order']
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    df = pd.read_csv(filepath)
    
    ascending = (order == 'asc')
    sorted_df = df.sort_values(by=column, ascending=ascending)
    table_html = sorted_df.to_html(classes='table table-striped', index=False)
    
    return render_template('table.html', table=table_html, filename=filename, columns=df.columns.tolist())

@app.route('/export')
def export_data():
    filename = request.args.get('filename')
    format_type = request.args.get('format')
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    df = pd.read_csv(filepath)
    
    if format_type == 'json':
        result = df.to_json(orient='records')
        return result
    elif format_type == 'excel':
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False)
        output.seek(0)
        return send_file(output, download_name=f'{filename}.xlsx', as_attachment=True)
    else:
        return df.to_csv(index=False)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)