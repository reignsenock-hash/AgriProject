import sqlite3
import pdfkit
from flask import Flask, render_template, request, redirect, session, url_for, make_response

app = Flask(__name__)
app.secret_key = 'agri_pro_master_2026'

# --- 1. DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect('agri.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS harvests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_name TEXT NOT NULL,
            county TEXT NOT NULL,
            produce_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_price REAL NOT NULL,
            date_recorded TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- 2. AUTHENTICATION ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # admin / admin123
        if request.form['username'] == 'admin' and request.form['password'] == 'admin123':
            session['user'] = 'admin'
            return redirect(url_for('index'))
        return "Invalid login credentials."
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- 3. DASHBOARD ---
@app.route('/')
def index():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('agri.db')
    cursor = conn.cursor()
    
    # Table data
    cursor.execute("SELECT * FROM harvests ORDER BY id DESC")
    rows = cursor.fetchall()
    
    # Chart data
    cursor.execute("SELECT county, SUM(quantity) FROM harvests GROUP BY county")
    chart_data = cursor.fetchall()
    chart_labels = [str(row[0]) for row in chart_data]
    chart_values = [float(row[1]) for row in chart_data]
    
    # Totals
    # Ensure these lines use float() to convert text to numbers for the math
    total_val = sum(float(row[4]) * float(row[5]) for row in rows)
    total_qty = sum(float(row[4]) for row in rows)
    record_count = len(rows)
    conn.close()

# REMOVE THE QUOTES from the prices so they are numbers, not text
    m_prices = [
        {'crop': 'Maize', 'price': 52.20}, 
        {'crop': 'Wheat', 'price': 53.00},
        {'crop': 'Beans', 'price': 150.00}, 
        {'crop': 'Potatoes', 'price': 62.00},
        {'crop': 'Rice', 'price': 110.00}, 
        {'crop': 'Tea', 'price': 240.00},
        {'crop': 'Coffee', 'price': 400.00},
        {'crop': 'Sorghum', 'price': 45.00},
        {'crop': 'Millet', 'price': 70.00},
        {'crop': 'Avocados', 'price': 80.00}
    ]
    
    return render_template('index.html', harvests=rows, m_prices=m_prices, 
                           total_value=total_val, total_qty=total_qty,
                           record_count=record_count, chart_labels=chart_labels, 
                           chart_values=chart_values)

# --- 4. DATA ENTRY (FULL LISTS) ---
@app.route('/add', methods=['GET', 'POST'])
def add_harvest():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    # 47 Kenyan Counties
    counties = [
        "Baringo", "Bomet", "Bungoma", "Busia", "Elgeyo-Marakwet", "Embu", "Garissa", "Homa Bay", 
        "Isiolo", "Kajiado", "Kakamega", "Kericho", "Kiambu", "Kilifi", "Kirinyaga", "Kisii", 
        "Kisumu", "Kitui", "Kwale", "Laikipia", "Lamu", "Machakos", "Makueni", "Mandera", 
        "Marsabit", "Meru", "Migori", "Mombasa", "Murang'a", "Nairobi", "Nakuru", "Nandi", 
        "Narok", "Nyamira", "Nyandarua", "Nyeri", "Samburu", "Siaya", "Taita-Taveta", 
        "Tana River", "Tharaka-Nithi", "Trans Nzoia", "Turkana", "Uasin Gishu", "Vihiga", 
        "Wajir", "West Pokot"
    ]

    # Expanded Products List for Kenya
    products = [
        "Maize", "Wheat", "Beans", "Potatoes", "Rice", "Tea", "Coffee", 
        "Sorghum", "Millet", "Cabbages", "Tomatoes", "Onions", "Kales (Sukuma)", 
        "Bananas", "Mangoes", "Avocados", "Pineapples", "Watermelons", 
        "Macadamia", "Cashew Nuts", "Pyrethrum", "Cotton", "Sugarcane"
    ]
        
    if request.method == 'POST':
        conn = sqlite3.connect('agri.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO harvests (farmer_name, county, produce_type, quantity, unit_price)
            VALUES (?, ?, ?, ?, ?)
        ''', (request.form['farmer_name'], request.form['county'], 
              request.form['produce'], float(request.form['quantity']), 
              float(request.form['unit_price'])))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    
    return render_template('add_harvest.html', counties=counties, products=products)

# --- 5. PDF EXPORT ---
@app.route('/export_pdf')
def export_pdf():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('agri.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM harvests")
    rows = cursor.fetchall()
    conn.close()
    rendered = render_template('pdf_report.html', harvests=rows)
# 1. Set the correct path to the engine
    path_wkhtmltopdf = r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe'
    
    # 2. Create the configuration using that path
    config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)
    
    # 3. Generate the PDF
    pdf = pdfkit.from_string(rendered, False, configuration=config)
    
    
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=AgriPro_Report.pdf'
    return response

# --- 6. DELETE ---
@app.route('/delete/<int:id>')
def delete_harvest(id):
    if 'user' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('agri.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM harvests WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))
import os

if __name__ == '__main__':
    # Use the port assigned by the cloud provider (like Render), 
    # or default to 5000 for local testing.
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)