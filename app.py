
import os
import zipfile
import sqlite3
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)

# Folder setup
SOURCE_FOLDER = "local_files"
BACKUP_FOLDER = "backups"
RESTORE_FOLDER = "restored_files"

for folder in [SOURCE_FOLDER, BACKUP_FOLDER, RESTORE_FOLDER]:
    os.makedirs(folder, exist_ok=True)


# Database setup
def setup_database():
    conn = sqlite3.connect("backup_history.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            date TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


# Save backup history
def save_history(filename, status):
    conn = sqlite3.connect("backup_history.db")
    conn.execute(
        "INSERT INTO history (filename, date, status) VALUES (?, ?, ?)",
        (filename, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), status)
    )
    conn.commit()
    conn.close()


# Create backup
def create_backup():
    files_found = False
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"backup_{timestamp}.zip"
    filepath = os.path.join(BACKUP_FOLDER, filename)

    try:
        with zipfile.ZipFile(filepath, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for root, dirs, files in os.walk(SOURCE_FOLDER):
                for file in files:
                    full_path = os.path.join(root, file)
                    arc_name = os.path.relpath(full_path, SOURCE_FOLDER)
                    zip_file.write(full_path, arc_name)
                    files_found = True

        if not files_found:
            os.remove(filepath)
            save_history(filename, "Failed - No files")
            return False

        save_history(filename, "Success")
        return True

    except Exception as error:
        print("Backup error:", error)
        save_history(filename, "Failed")
        return False


# Restore backup
def restore_backup(filename):
    filepath = os.path.join(BACKUP_FOLDER, filename)

    try:
        if os.path.basename(filename) != filename or not os.path.isfile(filepath):
            return False

        with zipfile.ZipFile(filepath, "r") as zip_file:
            for member in zip_file.namelist():
                destination = os.path.realpath(
                    os.path.join(RESTORE_FOLDER, member)
                )
                if not destination.startswith(
                    os.path.realpath(RESTORE_FOLDER) + os.sep
                ):
                    raise ValueError("Invalid backup path")

            zip_file.extractall(RESTORE_FOLDER)

        save_history(filename, "Restored")
        return True

    except Exception as error:
        print("Restore error:", error)
        return False


# Read backup history
def get_history():
    conn = sqlite3.connect("backup_history.db")
    rows = conn.execute(
        "SELECT * FROM history ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


# Web page
HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Cloud Backup and Restore System</title>
<style>
body {
    font-family: Arial;
    background: #eef2f7;
    text-align: center;
    padding: 30px;
}
.container {
    background: white;
    padding: 25px;
    border-radius: 12px;
    max-width: 900px;
    margin: auto;
}
button {
    background: #2563eb;
    color: white;
    padding: 12px;
    border: none;
    border-radius: 6px;
    cursor: pointer;
}
table {
    width: 100%;
    margin-top: 25px;
    border-collapse: collapse;
}
td, th {
    border: 1px solid #ddd;
    padding: 12px;
}
th {
    background: #2563eb;
    color: white;
}
</style>
</head>
<body>
<div class="container">
<h1>Cloud Backup & Restore System</h1>
<p>Secure File Backup Management</p>

<h3>Backup Files</h3>
<p>Add files to the local_files folder first.</p>

<form action="/backup" method="POST">
<button>Create Backup</button>
</form>

<h3>Available Backups</h3>
<table>
<tr>
<th>Backup File</th>
<th>Action</th>
</tr>
{% for file in backups %}
<tr>
<td>{{ file }}</td>
<td>
<form action="/restore/{{ file }}" method="POST">
<button>Restore</button>
</form>
</td>
</tr>
{% endfor %}
</table>

<h3>Backup History</h3>
<table>
<tr>
<th>ID</th>
<th>Filename</th>
<th>Date</th>
<th>Status</th>
</tr>
{% for item in history %}
<tr>
<td>{{ item[0] }}</td>
<td>{{ item[1] }}</td>
<td>{{ item[2] }}</td>
<td>{{ item[3] }}</td>
</tr>
{% endfor %}
</table>
</div>
</body>
</html>
"""


@app.route("/")
def home():
    backups = sorted(
        [f for f in os.listdir(BACKUP_FOLDER) if f.endswith(".zip")],
        reverse=True
    )
    return render_template_string(
        HTML, history=get_history(), backups=backups
    )


@app.route("/backup", methods=["POST"])
def backup():
    create_backup()
    return redirect(url_for("home"))


@app.route("/restore/<filename>", methods=["POST"])
def restore(filename):
    restore_backup(filename)
    return redirect(url_for("home"))


# Automatic backup every 24 hours
scheduler = BackgroundScheduler()
scheduler.add_job(create_backup, "interval", minutes=1)
scheduler.start()

setup_database()


if __name__ == "__main__":
    try:
        app.run(debug=False, use_reloader=False)
    finally:
        scheduler.shutdown()
