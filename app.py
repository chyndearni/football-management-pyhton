from flask import Flask, request, session, redirect
from functools import wraps
from mysql.connector import connect

app = Flask(__name__)
app.secret_key = 'rahasia_kelompok5_103072400049'

APP_USERS = {
    'admin': {'password': 'admin123', 'role': 'admin'},
    'editor': {'password': 'editor123', 'role': 'editor'},
    'viewer': {'password': 'viewer123', 'role': 'viewer'}
}

def get_db_connection():
    return connect(
        host='localhost',
        user='root',
        password='',
        database='manajemen_sepakbola'
    )

def require_role(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if 'user' not in session:
                return redirect('/login')
            if session['user']['role'] not in allowed_roles:
                return "<h1>403 Forbidden</h1><p>Anda tidak punya akses.</p>", 403
            return f(*args, **kwargs)
        return wrapped
    return decorator

def render_page(title, content, active_page=""):
    role = session.get('user', {}).get('role', 'guest')
    visible_menus = []
    visible_menus.append('<a href="/dashboard" style="text-decoration: none; color: #007bff; font-weight: bold;">Dashboard</a>' if active_page == 'dashboard' else '<a href="/dashboard" style="text-decoration: none; color: #666;">Dashboard</a>')
    visible_menus.append('<a href="/club" style="text-decoration: none; color: #007bff; font-weight: bold;">Club</a>' if active_page == 'club' else '<a href="/club" style="text-decoration: none; color: #666;">Club</a>')
    visible_menus.append('<a href="/pemain" style="text-decoration: none; color: #007bff; font-weight: bold;">Pemain</a>' if active_page == 'pemain' else '<a href="/pemain" style="text-decoration: none; color: #666;">Pemain</a>')
    visible_menus.append('<a href="/pertandingan" style="text-decoration: none; color: #007bff; font-weight: bold;">Pertandingan</a>' if active_page == 'pertandingan' else '<a href="/pertandingan" style="text-decoration: none; color: #666;">Pertandingan</a>')
    visible_menus.append('<a href="/penonton" style="text-decoration: none; color: #007bff; font-weight: bold;">Penonton</a>' if active_page == 'penonton' else '<a href="/penonton" style="text-decoration: none; color: #666;">Penonton</a>')
    visible_menus.append('<a href="/goal" style="text-decoration: none; color: #007bff; font-weight: bold;">Goal</a>' if active_page == 'goal' else '<a href="/goal" style="text-decoration: none; color: #666;">Goal</a>')
    if role == 'admin':
        visible_menus.append('<a href="/admin-only" style="text-decoration: none; color: #007bff; font-weight: bold;">Admin Only</a>')

    navbar = f"""
    <div style="background: #f8f9fa; padding: 15px 20px; border-bottom: 1px solid #dee2e6; display: flex; justify-content: space-between; align-items: center;">
        <div style="display: flex; gap: 20px;">
            <span style="font-weight: bold; color: #333;">Dashboard Sepak Bola</span>
        </div>
        <div style="display: flex; gap: 20px; font-size: 14px;">
            {''.join(visible_menus)}
        </div>
        <div style="position: relative; display: inline-block;">
            <span style="cursor: pointer; font-weight: bold; color: #333;">{role.capitalize()} ▼</span>
        </div>
    </div>
    """

    footer = """
    <div style="margin-top: 30px; text-align: center; font-size: 12px; color: #666;">
        © 2025 Kelompok 5 - Manajemen Data Sepak Bola
    </div>
    """

    html = f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <title>{title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background: #fff; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ padding: 12px; text-align: left; border: 1px solid #ddd; }}
            th {{ background-color: #f2f2f2; font-weight: bold; }}
            tr:nth-child(even) {{ background-color: #fafafa; }}
            .pagination {{ margin: 20px 0; text-align: center; }}
            .pagination a {{ margin: 0 5px; padding: 5px 10px; text-decoration: none; color: #007bff; border: 1px solid #ddd; border-radius: 3px; }}
            .pagination a:hover {{ background-color: #e9ecef; }}
            .btn-logout {{ margin-top: 10px; padding: 8px 16px; background: #dc3545; color: white; text-decoration: none; border-radius: 4px; }}
            .btn-logout:hover {{ background: #c82333; }}
        </style>
    </head>
    <body>
        {navbar}
        <div style="padding: 20px; max-width: 1200px; margin: 0 auto;">
            <h2 style="color: #333; margin-bottom: 20px;">{title}</h2>
            {content}
            <a href="/logout" class="btn-logout">Logout</a>
        </div>
        {footer}
    </body>
    </html>
    """
    return html

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = APP_USERS.get(username)
        if user and user['password'] == password:
            session['user'] = {'username': username, 'role': user['role']}
            return redirect('/dashboard')
        return "Login gagal! Coba lagi.", 401
    return '''
    <div style="max-width: 400px; margin: 50px auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px; background: #fff;">
        <h2 style="text-align: center; color: #333;">Login ke Dashboard Sepak Bola</h2>
        <form method="post" style="display: flex; flex-direction: column; gap: 15px;">
            <div>
                <label for="username" style="display: block; margin-bottom: 5px; font-weight: bold;">Username:</label>
                <input type="text" name="username" required style="width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: 4px;">
            </div>
            <div>
                <label for="password" style="display: block; margin-bottom: 5px; font-weight: bold;">Password:</label>
                <input type="password" name="password" required style="width: 100%; padding: 8px; border: 1px solid #ccc; border-radius: 4px;">
            </div>
            <button type="submit" style="padding: 10px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer;">Login</button>
        </form>
    </div>
    '''

@app.route('/dashboard')
@require_role('admin', 'editor', 'viewer')
def dashboard():
    role = session['user']['role']
    content = f'''
    <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; text-align: center;">
        <h3>Selamat datang, {role}!</h3>
        <p>Pilih menu di atas untuk melihat data.</p>
    </div>
    '''
    return render_page("Dashboard", content, "dashboard")

@app.route('/penonton')
@require_role('admin', 'editor', 'viewer')
def view_penonton():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    # Batasi hanya nilai yang diizinkan
    if per_page not in [10, 100, 1000]:
        per_page = 10

    offset = (page - 1) * per_page
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM Penonton")
    total = cursor.fetchone()['total']
    cursor.execute("SELECT penonton_id, nama_penonton, kota_asal FROM Penonton ORDER BY penonton_id LIMIT %s OFFSET %s", (per_page, offset))
    data = cursor.fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page

    table_html = "<table><thead><tr><th>ID</th><th>Nama</th><th>Kota Asal</th></tr></thead><tbody>"
    for row in data:
        table_html += f"<tr><td>{row['penonton_id']}</td><td>{row['nama_penonton']}</td><td>{row['kota_asal']}</td></tr>"
    table_html += "</tbody></table>"

    pagination_html = build_pagination_html(page, total_pages, "/penonton", per_page)
    content = f"<p>Total: {total} | Hal: {page}/{total_pages}</p>{table_html}{pagination_html}"
    return render_page("Data Penonton", content, "penonton")

@app.route('/club')
@require_role('admin', 'editor')
def view_club():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    if per_page not in [10, 100, 1000]:
        per_page = 10
    offset = (page - 1) * per_page
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM Club")
    total = cursor.fetchone()['total']
    cursor.execute("SELECT club_id, nama_club, kota_asal, tahun_berdiri FROM Club ORDER BY club_id LIMIT %s OFFSET %s", (per_page, offset))
    data = cursor.fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page

    table_html = "<table><thead><tr><th>ID</th><th>Nama Klub</th><th>Kota Asal</th><th>Tahun Berdiri</th></tr></thead><tbody>"
    for r in data:
        table_html += f"<tr><td>{r['club_id']}</td><td>{r['nama_club']}</td><td>{r['kota_asal']}</td><td>{r['tahun_berdiri']}</td></tr>"
    table_html += "</tbody></table>"

    pagination_html = build_pagination_html(page, total_pages, "/club", per_page)
    content = f"<p>Total: {total} | Hal: {page}/{total_pages}</p>{table_html}{pagination_html}"
    return render_page("Daftar Klub", content, "club")
@app.route('/pemain')
@require_role('admin', 'editor')
def view_pemain():
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM Pemain")
    total = cursor.fetchone()['total']
    cursor.execute("""
        SELECT p.pemain_id, p.nama_pemain, p.posisi, p.nomor_punggung, c.nama_club
        FROM Pemain p
        JOIN Club c ON p.club_id = c.club_id
        ORDER BY p.pemain_id
        LIMIT %s OFFSET %s
    """, (per_page, offset))
    data = cursor.fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page
    table_html = "<table><thead><tr><th>ID</th><th>Nama</th><th>Posisi</th><th>No</th><th>Klub</th></tr></thead><tbody>"
    for r in data:
        table_html += f"<tr><td>{r['pemain_id']}</td><td>{r['nama_pemain']}</td><td>{r['posisi']}</td><td>{r['nomor_punggung']}</td><td>{r['nama_club']}</td></tr>"
    table_html += "</tbody></table>"
    nav = ""
    if page > 1:
        nav += f'<a href="/pemain?page={page-1}">« Sebelumnya</a> '
    if page < total_pages:
        nav += f'<a href="/pemain?page={page+1}">Berikutnya »</a>'
    content = f"<p>Total: {total} | Hal: {page}/{total_pages}</p>{table_html}<div class='pagination'>{nav}</div>"
    return render_page("Daftar Pemain", content, "pemain")

@app.route('/pertandingan')
@require_role('admin', 'editor')
def view_pertandingan():
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM Pertandingan")
    total = cursor.fetchone()['total']
    cursor.execute("""
        SELECT p.pertandingan_id, p.tanggal_pertandingan,
               c1.nama_club AS home,
               c2.nama_club AS away,
               p.skor_home, p.skor_away
        FROM Pertandingan p
        JOIN Club c1 ON p.club_home = c1.club_id
        JOIN Club c2 ON p.club_away = c2.club_id
        ORDER BY p.pertandingan_id
        LIMIT %s OFFSET %s
    """, (per_page, offset))
    data = cursor.fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page
    table_html = "<table><thead><tr><th>ID</th><th>Tanggal</th><th>Home</th><th>Away</th><th>Skor</th></tr></thead><tbody>"
    for r in data:
        skor = f"{r['skor_home']} - {r['skor_away']}"
        table_html += f"<tr><td>{r['pertandingan_id']}</td><td>{r['tanggal_pertandingan']}</td><td>{r['home']}</td><td>{r['away']}</td><td>{skor}</td></tr>"
    table_html += "</tbody></table>"
    nav = ""
    if page > 1:
        nav += f'<a href="/pertandingan?page={page-1}">« Sebelumnya</a> '
    if page < total_pages:
        nav += f'<a href="/pertandingan?page={page+1}">Berikutnya »</a>'
    content = f"<p>Total: {total} | Hal: {page}/{total_pages}</p>{table_html}<div class='pagination'>{nav}</div>"
    return render_page("Daftar Pertandingan", content, "pertandingan")

@app.route('/goal')
@require_role('admin')
def view_goal():
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM Goal")
    total = cursor.fetchone()['total']
    cursor.execute("""
        SELECT g.goal_id, g.menit_ke,
               p.nama_pemain,
               pert.tanggal_pertandingan
        FROM Goal g
        JOIN Pemain p ON g.pemain_id = p.pemain_id
        JOIN Pertandingan pert ON g.pertandingan_id = pert.pertandingan_id
        ORDER BY g.goal_id
        LIMIT %s OFFSET %s
    """, (per_page, offset))
    data = cursor.fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page
    table_html = "<table><thead><tr><th>ID</th><th>Menit</th><th>Pemain</th><th>Tanggal</th></tr></thead><tbody>"
    for r in data:
        table_html += f"<tr><td>{r['goal_id']}</td><td>{r['menit_ke']}</td><td>{r['nama_pemain']}</td><td>{r['tanggal_pertandingan']}</td></tr>"
    table_html += "</tbody></table>"
    nav = ""
    if page > 1:
        nav += f'<a href="/goal?page={page-1}">« Sebelumnya</a> '
    if page < total_pages:
        nav += f'<a href="/goal?page={page+1}">Berikutnya »</a>'
    content = f"<p>Total: {total} | Hal: {page}/{total_pages}</p>{table_html}<div class='pagination'>{nav}</div>"
    return render_page("Daftar Gol", content, "goal")

@app.route('/admin-only')
@require_role('admin')
def admin_only():
    content = '''
    <div style="background: #e9ecef; padding: 20px; border-radius: 8px; text-align: center;">
        <h3>🔒 Halaman Khusus Admin</h3>
        <p>Selamat! Anda memiliki akses penuh.</p>
    </div>
    '''
    return render_page("Halaman Admin Saja", content, "admin-only")

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

@app.route('/')
def index():
    return redirect('/login')

# === ENDPOINT NON-PAGINATION (TANPA PAGINATION) ===
@app.route('/api/penonton/full')
@require_role('admin', 'editor', 'viewer')
def api_full():
    return "OK: 500000 records"

@app.route('/api/penonton/paginated')
@require_role('admin', 'editor', 'viewer')

def build_pagination_html(current_page, total_pages, base_url, per_page):
    nav = ""
    if current_page > 1:
        nav += f'<a href="{base_url}?page={current_page - 1}&per_page={per_page}">« Sebelumnya</a> '
    if current_page < total_pages:
        nav += f'<a href="{base_url}?page={current_page + 1}&per_page={per_page}">Berikutnya »</a>'

    # Pilihan jumlah per halaman
    options = [10, 100, 1000]
    per_page_choices = " | ".join(
        f'<a href="{base_url}?page=1&per_page={opt}" style="color: #007bff; font-weight: {"bold" if opt == per_page else "normal"};">{opt}</a>'
        for opt in options
    )
    return f'<div class="pagination">{nav}</div><div style="margin-top:10px; font-size:14px;">Baris per halaman: {per_page_choices}</div>'

def api_paginated():
    last_id = request.args.get('last_id', 0, type=int)
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT penonton_id, nama_penonton, kota_asal 
        FROM Penonton 
        WHERE penonton_id > %s
        ORDER BY penonton_id 
        LIMIT 10
    """, (last_id,))
    data = cursor.fetchall()
    conn.close()
    return f"OK: {len(data)} records"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)  # <-- debug=False


    