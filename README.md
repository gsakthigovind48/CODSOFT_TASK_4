# Cloud Backup & Restore System

## Project Overview

The Cloud Backup & Restore System is a Python-based application developed as part of the CODSOFT Cloud Computing Internship – Task 4.

This project helps users create compressed backups of local files, maintain backup history, and restore files from previously created backups. It also supports scheduled backups and synchronization of backup files through OneDrive.

## Features

- Automatic file backup
- ZIP file compression
- Scheduled backups
- File restoration
- Backup history management
- SQLite database integration
- OneDrive cloud synchronization
- User-friendly web interface

## Technologies Used

- Python
- Flask
- SQLite
- APScheduler
- ZIP Compression
- HTML and CSS
- Microsoft OneDrive

## Project Structure

```text
CODSOFT_TASK4/
├── app.py
├── requirements.txt
├── local_files/
├── restored_files/
└── backups/
```

## Installation

1. Clone this repository.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python app.py
```

4. Open your browser and visit:

```text
http://127.0.0.1:5000
```

## How It Works

1. Add files to the local_files folder.
2. Click the Create Backup button.
3. Files are compressed into ZIP format.
4. Backup history is stored in SQLite.
5. Select a previous backup and click Restore.
6. Backup ZIP files can be synchronized to OneDrive.

## Internship Details

**Organization:** CODSOFT  
**Domain:** Cloud Computing  
**Task:** Task 4 – Cloud Backup & Restore System

## Conclusion

This project demonstrates file backup, compression, restoration, scheduling, and cloud synchronization using Python-based technologies. It provides practical experience in developing a file management and backup application.
