# Excel Data Analyzer

This web application allows you to upload multiple Excel files, merges them based on common fields, and provides tools for data analysis and visualization.

## Features

- **File Upload**: Upload one or more Excel files (`.xlsx`).
- **Data Merging**: Automatically identifies common columns and merges the files.
- **Data Display**: Shows the merged data in a sortable and searchable table.
- **Time-Based Filtering**: Filter the data by a date range.
- **Data Visualization**: Generate bar plots by selecting columns for the X and Y axes.

## How to Use

### 1. Setup

Clone the repository and install the dependencies:

```bash
git clone <repository-url>
cd <repository-name>
pip install -r requirements.txt
```

### 2. Running the Application

Start the Flask server:

```bash
python app.py
```

The application will be available at `http://127.0.0.1:5000`.

### 3. Uploading Files

- Open the application in your web browser.
- Click "Choose Files" and select the Excel files you want to analyze.
- Click "Upload".

### 4. Analyzing Data

- The merged data will be displayed in a table.
- Use the date filters to narrow down the data to a specific time period.
- Select columns for the X and Y axes and click "Generate Plot" to create a visualization.

## Project Structure

- `app.py`: The main Flask application file.
- `requirements.txt`: A list of the Python packages required for the project.
- `templates/`: Contains the HTML templates for the web interface.
  - `index.html`: The main page with the file upload form.
  - `results.html`: The page that displays the merged data, filters, and plots.
- `uploads/`: A temporary directory for storing uploaded Excel files.
- `static/images/`: A temporary directory for storing generated plot images.