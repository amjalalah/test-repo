import os
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import uuid

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['CACHE_FOLDER'] = 'cache'
app.config['SECRET_KEY'] = 'supersecretkey'

def clear_temp_files(clear_all=False):
    """Clears temporary directories."""
    folders_to_clear = [os.path.join('static', 'images')]
    if clear_all:
        folders_to_clear.extend([app.config['UPLOAD_FOLDER'], app.config['CACHE_FOLDER']])

    for folder in folders_to_clear:
        if not os.path.exists(folder):
            os.makedirs(folder)
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
            except Exception as e:
                print(f'Failed to delete {file_path}. Reason: {e}')

def generate_plot(df, x_col, y_col):
    """Generates a bar plot and returns the path."""
    if not x_col or not y_col or x_col not in df.columns or y_col not in df.columns:
        return None

    try:
        plt.figure(figsize=(10, 6))
        plt.bar(df[x_col], df[y_col])
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        plt.title(f'{y_col} by {x_col}')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        plot_filename = f"{uuid.uuid4()}.png"
        plot_path = os.path.join('static', 'images', plot_filename)
        plt.savefig(plot_path)
        plt.close()
        return plot_path
    except Exception as e:
        print(f"Could not generate plot: {e}")
        return None

@app.route('/')
def index():
    clear_temp_files(clear_all=True)
    session.clear()
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    files = request.files.getlist('files[]')

    if not files or all(f.filename == '' for f in files):
        return redirect(request.url)

    filepaths = []
    for file in files:
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            filepaths.append(filepath)

    if not filepaths:
        return "No files were uploaded."

    try:
        dataframes = [pd.read_excel(fp) for fp in filepaths]
        common_columns = list(set.intersection(*(set(df.columns) for df in dataframes)))

        if not common_columns:
            return "No common columns found among the uploaded files."

        merged_df = dataframes[0]
        for i in range(1, len(dataframes)):
            merged_df = pd.merge(merged_df, dataframes[i], on=common_columns, how='outer')

        cache_filename = f"{uuid.uuid4()}.pkl"
        cache_path = os.path.join(app.config['CACHE_FOLDER'], cache_filename)
        merged_df.to_pickle(cache_path)
        session['cache_path'] = cache_path

        return redirect(url_for('show_results'))
    except Exception as e:
        return render_template('index.html', error=f"An error occurred during file processing: {e}")

@app.route('/results')
def show_results():
    cache_path = session.get('cache_path')
    if not cache_path or not os.path.exists(cache_path):
        return redirect(url_for('index'))

    df = pd.read_pickle(cache_path)

    # Filtering
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    date_col = next((col for col in df.columns if 'date' in col.lower()), None)

    if date_col and (start_date or end_date):
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        if start_date:
            df = df[df[date_col] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df[date_col] <= pd.to_datetime(end_date)]

    # Plotting
    clear_temp_files() # Clear old plots
    x_col_selected = request.args.get('x_col')
    y_col_selected = request.args.get('y_col')

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    non_numeric_cols = df.select_dtypes(exclude=['number']).columns.tolist()

    if not x_col_selected:
        x_col_selected = non_numeric_cols[0] if non_numeric_cols else numeric_cols[0] if numeric_cols else None

    if not y_col_selected:
        if numeric_cols:
            y_col_selected = numeric_cols[0] if x_col_selected not in numeric_cols else numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]

    plot_url = generate_plot(df, x_col_selected, y_col_selected)

    return render_template('results.html',
                           table=df.to_html(classes='data', header="true"),
                           plot_url=plot_url,
                           columns=df.columns.tolist(),
                           numeric_columns=numeric_cols,
                           non_numeric_columns=non_numeric_cols,
                           x_col_selected=x_col_selected,
                           y_col_selected=y_col_selected,
                           start_date=start_date,
                           end_date=end_date)


if __name__ == '__main__':
    app.run(debug=True)