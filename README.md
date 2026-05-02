digital_card/
├── .github/
│   └── workflows/
│       └── deploy.yml          # GitHub Actions workflow
├── .dockerignore
├── Dockerfile
├── app.py
├── database.py
├── requirements.txt
├── templates/
│   ├── student_form.html
│   ├── student_card.html
│   ├── principal_dashboard.html
│   └── admin_login.html
└── static/
    ├── qrcodes/
    ├── cards/
    ├── uploads/
    └── backups/

    # ghcr.io/YOUR_GITHUB_USERNAME/digital-card-app:latest 

    # On your server, pull and run
# docker pull ghcr.io/YOUR_GITHUB_USERNAME/digital-card-app:latest
# docker run -d -p 80:8000 --name digital-card ghcr.io/YOUR_GITHUB_USERNAME/digital-card-app:latest