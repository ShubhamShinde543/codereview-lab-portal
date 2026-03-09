# 📋 CodeReview — College Lab Submission Portal

> A lightweight, fully offline web platform for paperless lab assignment submission and teacher review — built for college computer labs running on a LAN.

---

## 🖥️ What is this?

CodeReview replaces the traditional paper-based lab submission system in college computer labs.

- **Students** upload their code files and output screenshots from any PC in the lab
- **Teachers** review submissions, give verdicts (Complete / Incomplete), add remarks, and sign digitally
- **Admin** manages data, takes backups, and resets data at semester end
- Everything runs **100% offline** on your local network — no internet needed

---

## ✨ Features

### Student
- Login with class password + name + roll number
- Upload code file (`.py`, `.c`, `.cpp`, `.java`, `.js`, `.sql`, `.html`, `.txt`)
- Upload output screenshot or text file
- View submission history with review results and teacher signature

### Teacher
- Secure login with Teacher ID + password
- View all 6 classes with pending submission counts
- Search and filter submissions by name, roll, subject
- Review code + output in browser
- Give verdict (Complete / Incomplete), add remarks, sign with mouse/touch
- Auto-refresh every 15 seconds

### Admin
- Class-wise submission statistics
- Full backup — downloads all data as ZIP
- Clear one class (auto-backup before delete)
- Semester reset — clear all data (auto-backup before delete)

---

## 🏗️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3 (stdlib only — no pip install needed) |
| Frontend | Vanilla HTML + CSS + JavaScript (single file) |
| Storage | JSON flat file + local filesystem |
| Network | LAN HTTP server |

**Zero external dependencies.** Just Python 3 and a browser.

---

## 🚀 Quick Start

### Requirements
- Python 3.x
- A browser (Chrome, Firefox, Edge)

### Run on Linux / Ubuntu
```bash
git clone https://github.com/ShubhamShinde543/codereview-lab-portal.git
cd codereview-lab-portal
python3 server.py
```

### Run on Windows
```cmd
git clone https://github.com/ShubhamShinde543/codereview-lab-portal.git
cd codereview-lab-portal
python server.py
```

Open browser and go to:
```
http://localhost:8080
```

For LAN access from other PCs:
```
http://YOUR_IP_ADDRESS:8080
```

---

## 🎓 RHCSA / RHEL Production Deployment

This project was deployed on **Rocky Linux 9** (RHEL-compatible) as a production LAN service using real enterprise Linux skills covered in RHCSA.

### Skills demonstrated in this deployment:

| RHCSA Topic | What I did |
|-------------|-----------|
| `systemd` unit files | Created a service to auto-start CodeReview on boot |
| `firewall-cmd` | Opened port 8080 permanently using firewalld |
| `SELinux` + `semanage` | Fixed SELinux port labeling for custom port 8080 |
| `dnf` package manager | Installed Python 3, firewalld, policycoreutils |
| `useradd -r` | Created a dedicated system user for the service |
| `chown` / `chmod` | Set correct file ownership and permissions |
| `journalctl` | Monitored and debugged service logs in real time |
| FHS standard `/opt` | Deployed app correctly under `/opt/codereview/` |
| `ss` / `ip addr` | Verified port binding and found LAN IP address |

---

### Step-by-step: Deploy on Rocky Linux 9 / RHEL 9

**1. Install dependencies**
```bash
sudo dnf install python3 firewalld policycoreutils-python-utils -y
```

**2. Set up application directory**
```bash
sudo mkdir -p /opt/codereview
sudo useradd -r -s /sbin/nologin codereview
sudo cp server.py index.html /opt/codereview/
sudo chown -R codereview:codereview /opt/codereview
sudo chmod 755 /opt/codereview
```

**3. Create systemd service**
```bash
sudo nano /etc/systemd/system/codereview.service
```

```ini
[Unit]
Description=CodeReview College Lab Portal
After=network.target

[Service]
Type=simple
User=codereview
WorkingDirectory=/opt/codereview
ExecStart=/usr/bin/python3 /opt/codereview/server.py
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

**4. Enable and start the service**
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now codereview
sudo systemctl status codereview
```

**5. Open firewall port**
```bash
sudo systemctl enable --now firewalld
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --reload
```

**6. Fix SELinux port labeling**
```bash
sudo semanage port -a -t http_port_t -p tcp 8080
getenforce
```

**7. Verify everything is running**
```bash
sudo systemctl status codereview
sudo journalctl -u codereview -f
ss -tlnp | grep 8080
```

> 💡 Without `semanage`, SELinux blocks the service from binding to port 8080. This was a real issue I hit during deployment — `journalctl` showed the error and `semanage` fixed it.

---

## 🔑 Default Credentials

### Student Class Passwords
| Class | Password |
|-------|----------|
| FYBCS-A | `fybcs-a` |
| FYBCS-B | `fybcs-b` |
| SYBCS-A | `sybcs-a` |
| SYBCS-B | `sybcs-b` |
| TYBCS-A | `tybcs-a` |
| TYBCS-B | `tybcs-b` |

### Teacher Accounts
| ID | Password |
|----|----------|
| teacher01 | modern01 |
| teacher02 | modern02 |
| ... | ... |
| teacher10 | modern10 |

### Admin
| Field | Value |
|-------|-------|
| Full Name | `modern` |
| Username | `cs` |
| Password | `cslab` |

> ⚠️ Change default passwords before deploying in production.

---

## 📁 Project Structure

```
codereview-lab-portal/
├── server.py          # Python backend — HTTP server + API
├── index.html         # Full frontend — UI + JS logic
├── README.md
└── data/              # Auto-created on first run
    ├── submissions.json
    ├── uploads/
    │   └── {submission_id}/
    │       ├── code.py
    │       ├── output.png
    │       └── signature.png
    └── backups/
```

---

## 📸 Screenshots

> Add screenshots here after running the project locally.

---

## 🤝 Contributing

Pull requests are welcome! If you find a bug or want to add a feature, feel free to open an issue.

1. Fork the repo
2. Create your branch: `git checkout -b feature/your-feature`
3. Commit: `git commit -m "Add your feature"`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👨‍💻 Author

<p align="left">
  <img src="https://github.com/ShubhamShinde543.png" width="80" height="80" style="border-radius:50%" alt="Shubham Shinde"/>
  &nbsp;&nbsp;&nbsp;
  <strong>Shubham Shinde</strong><br><br>
  &nbsp;&nbsp;&nbsp;BCS Student &nbsp;·&nbsp; Linux Enthusiast &nbsp;·&nbsp; RHCSA Learner<br><br>
  &nbsp;&nbsp;&nbsp;<a href="https://github.com/ShubhamShinde543">🔗 github.com/ShubhamShinde543</a>
</p>

<br>

Built for real college lab use. Deployed on Rocky Linux 9 using RHCSA skills — systemd, firewalld, SELinux.

Feel free to use this in your college — just give a ⭐ if it helped!
