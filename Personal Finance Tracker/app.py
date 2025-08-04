# Import necessary libraries
from flask import Flask, request, render_template  # Flask handles web routes, file uploads, templates
import pandas as pd                                # Pandas handles CSV parsing and data wrangling
import os                                           # For file and path operations

# Initialize the Flask app
app = Flask(__name__)

# Define where uploaded files will be stored
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Define a mapping of keywords to spending categories
CATEGORY_MAP = {
    'tesco': 'Groceries',
    'sainsbury': 'Groceries',
    'netflix': 'Entertainment',
    'amazon': 'Shopping',
    'uber': 'Transport',
    'shell': 'Fuel',
    'vodafone': 'Utilities',
}

# Define the route for the home page
@app.route('/', methods=['GET', 'POST'])
def index():
    # If the user submitted a file via POST
    if request.method == 'POST':
        file = request.files['file']  # Get the uploaded file
        if file:
            # Save the file to the uploads folder
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)

            # Read the uploaded CSV file into a DataFrame
            df = pd.read_csv(filepath)

            # Normalize text to lowercase for matching
            df['Description'] = df['Description'].str.lower()

            # Apply categorisation function to each transaction
            df['Category'] = df['Description'].apply(categorise_transaction)

            # Group by category and sum the amounts spent
            category_summary = df.groupby('Category')['Amount'].sum().sort_values(ascending=False)

            # Calculate total spent across all categories
            total_spent = df['Amount'].sum()

            # Render results on dashboard.html with summary and first 5 rows
            return render_template('dashboard.html',
                                   tables=[df.head().to_html(classes='table')],
                                   summary=category_summary.to_dict(),
                                   total=total_spent)

    # If GET request (user visits page), show the upload form
    return render_template('index.html')

# Function to categorise a transaction based on its description
def categorise_transaction(description):
    for keyword, category in CATEGORY_MAP.items():
        if keyword in description:
            return category
    return 'Other'  # Default category if no match found

# Run the app locally on port 5000
if __name__ == '__main__':
    app.run(debug=True)
