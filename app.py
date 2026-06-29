from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "cspm_secret"

# Create Database
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS assets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_name TEXT,
        asset_type TEXT,
        public_access TEXT,
        encryption TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route('/')
def home():
    return render_template('login.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == "srujan" and password == "bcacccs":
            session['user'] = username
            return redirect('/dashboard')

        return render_template('login.html', error='Invalid username or password')

    return render_template('login.html', error=None)


@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():

    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    if request.method == 'POST':

        asset_name = request.form['asset_name']
        asset_type = request.form['asset_type']
        public_access = request.form['public_access']
        encryption = request.form['encryption']

        cur.execute("""
        INSERT INTO assets
        (asset_name, asset_type, public_access, encryption)
        VALUES(?,?,?,?)
        """, (asset_name, asset_type, public_access, encryption))

        conn.commit()

    cur.execute("SELECT * FROM assets")
    assets = cur.fetchall()

    conn.close()

    return render_template('dashboard.html', assets=assets)


@app.route('/report')
def report():

    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM assets")
    assets = cur.fetchall()

    findings = []

    for asset in assets:
        risk = 0

        if asset[3] == "Yes":
            risk += 50

        if asset[4] == "No":
            risk += 50

        findings.append({
            "id": asset[0],
            "asset_name": asset[1],
            "asset_type": asset[2],
            "public_access": asset[3],
            "encryption": asset[4],
            "risk": risk
        })

    conn.close()

    return render_template("report.html", findings=findings)


@app.route('/asset/delete/<int:asset_id>')
def delete_asset(asset_id):
    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM assets WHERE id=?", (asset_id,))
    conn.commit()
    conn.close()
    return redirect('/report')


@app.route('/asset/edit/<int:asset_id>', methods=['GET', 'POST'])
def edit_asset(asset_id):
    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    if request.method == 'POST':
        asset_name = request.form['asset_name']
        asset_type = request.form['asset_type']
        public_access = request.form['public_access']
        encryption = request.form['encryption']

        cur.execute("""
        UPDATE assets
        SET asset_name=?, asset_type=?, public_access=?, encryption=?
        WHERE id=?
        """, (asset_name, asset_type, public_access, encryption, asset_id))

        conn.commit()
        conn.close()
        return redirect('/report')

    cur.execute("SELECT * FROM assets WHERE id=?", (asset_id,))
    asset = cur.fetchone()
    conn.close()

    if not asset:
        return redirect('/report')

    return render_template('edit_asset.html', asset=asset)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)