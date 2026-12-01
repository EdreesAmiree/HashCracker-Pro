<div align="center">

# 🛡️ Professional Hash Cracker

**A modern, high-performance, multithreaded hash cracking tool for educational purposes and security auditing.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Vite](https://img.shields.io/badge/Vite-5.0%2B-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

<br />

[Features](#-features) • [Tech Stack](#-tech-stack) • [Installation](#-getting-started) • [Usage](#-usage) • [API Reference](#-api-endpoints) • [Contributing](#-contributing)

</div>

---

## 📖 Overview

**Professional Hash Cracker** is a powerful dictionary-attack tool designed to test password strength across multiple hashing algorithms. It leverages Python's `concurrent.futures` for multithreading, ensuring blazing-fast processing while keeping the frontend UI responsive with real-time progress updates via a sleek, modern interface.

> **⚠️ Disclaimer:** This tool is created strictly for **educational purposes** and for testing the strength of your own passwords. Do not use this tool against systems you do not own or have explicit permission to test. The authors assume no liability for misuse.

---

## ✨ Features

- 🚀 **Multiple Hash Algorithms:** Supports MD5, SHA1, SHA224, SHA256, SHA384, SHA512, NTLM, and MD4.
- ⚡ **High Performance:** Multithreaded engine (up to 16 threads) for blazing-fast cracking.
- 📊 **Real-Time Progress:** Dynamic progress bar showing hashes tested, speed (H/s), and estimated time remaining.
- 🎨 **Modern UI:** Clean, dark-themed, responsive interface built with Vite and TypeScript.
- 📁 **Large File Support:** Handles wordlists up to 500MB efficiently.
- 🔧 **Auto-Install:** Automatically installs required dependencies (like `pycryptodome`) if missing.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, Flask, Flask-CORS, PyCryptodome |
| **Frontend** | HTML5, CSS3, JavaScript/TypeScript (Vite) |
| **Concurrency** | Python `threading` & `ThreadPoolExecutor` |

---

## 🚀 Getting Started

Follow these steps to set up the project locally on your machine.

### Prerequisites

Ensure you have the following installed:
- [Python 3.8+](https://www.python.org/downloads/)
- [Node.js & npm](https://nodejs.org/)
- [Git](https://git-scm.com/)

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/Hash-Cracker.git
cd Hash-Cracker
2. Backend Setup
Create a virtual environment and install Python dependencies:

Windows:

bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Mac/Linux:

bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
Start the Flask backend:

bash
python app.py
The backend will run on http://127.0.0.1:5000

3. Frontend Setup
Open a new terminal window (keep the backend running) and install Node dependencies:

bash
npm install
Build the frontend or run in development mode:

bash
# For production
npm run build

# For development (with hot reload)
npm run dev
4. Usage
Open your browser and navigate to the frontend URL (usually http://localhost:5173 in dev mode).

Step 1: Enter the target hash you want to crack.

Step 2: Select the correct Hash Type (e.g., MD5, SHA256).

Step 3: Upload your wordlist file (.txt format).

Step 4: Select the number of threads (higher = faster).

Click Start Cracking and watch the real-time progress bar!

📂 Project Structure
text
Hash-Cracker/
│
├── app.py                 # Main Flask Application entry point
├── hash_engine.py         # Core logic for hashing algorithms
├── requirements.txt       # Python dependencies
├── package.json           # Node.js dependencies
├── .gitignore             # Git ignore file
│
├── src/                   # Frontend source code (React/TS)
│   ├── components/
│   └── main.tsx
│
├── static/                # Compiled CSS/JS
├── templates/             # HTML templates
└── uploads/               # Temporary folder for wordlists (ignored by git)
⚙️ API Endpoints
The Flask backend exposes the following REST API endpoints:

Method	Endpoint	Description
POST	/api/test-hash	Generates hashes for a given plaintext string.
POST	/api/start-cracking	Starts the cracking process with a wordlist.
POST	/api/stop	Stops the current cracking process.
GET	/api/status	Returns real-time progress and status.
🤝 Contributing
Contributions are always welcome! Please feel free to open an issue or submit a Pull Request.

Fork the Project

Create your Feature Branch (git checkout -b feature/AmazingFeature)

Commit your Changes (git commit -m 'Add some AmazingFeature')

Push to the Branch (git push origin feature/AmazingFeature)

Open a Pull Request

📝 License
This project is licensed under the MIT License - see the LICENSE file for details.

<div align="center"> <br /> <i>Built with ❤️ for the cybersecurity community.</i> </div> ```