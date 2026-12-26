# Network Monitoring Tool

A Python-based network monitoring application that measures network connectivity, latency and packet loss. It stores monitoring results in a local SQLite database and provides a Streamlit dashboard for analysing network performance.

## Features

- Monitor IP addresses and domain names.
- Configure the number of ping requests.
- Measure average, minimum and maximum latency.
- Calculate packet loss and success rate.
- Store monitoring sessions using SQLite.
- View historical monitoring sessions and individual ping results.
- Compare network performance across destinations.
- Filter monitoring history by date.
- Display network health indicators.

## Dashboard Preview

The Network Monitoring Tool includes an interactive Streamlit dashboard for monitoring network performance, reviewing historical results and comparing destinations.

The screenshots below use fictional sample data.

### Dashboard Overview

![Dashboard overview showing network health and performance metrics](screenshots/dashboard.png)

### Historical Analysis

![Historical latency chart and monitoring session history](screenshots/historical-analysis.png)

## Technologies Used

- Python
- SQLite
- Streamlit
- Pandas
- Git and GitHub

## Project Structure

```text
Network-Monitor/
├── screenshots/
│   ├── dashboard.png
│   └── historical-analysis.png
├── main.py
├── network_monitor.py
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Requirements

- Python 3.14 or a compatible Python version.
- Windows operating system.
- Network access to the destination for ping tests.

## Installation

In PowerShell, clone the repository and enter the project directory.

```powershell
git clone https://github.com/Thato-J4/Network-Monitor.git
cd Network-Monitor
```

Create and activate a virtual environment.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install the dependencies.

```powershell
python -m pip install -r requirements.txt
```

## Usage

From the project directory, run the monitoring program.

```powershell
python network_monitor.py
```

Enter a destination IP address or domain name and the number of ping requests. Press Enter to accept the defaults. The program creates the local SQLite database and stores the results.

Launch the dashboard from the same directory.

```powershell
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## Database

The application uses SQLite to store monitoring sessions and individual ping results. The database is created locally when the monitoring program runs and is excluded from Git.

## Limitations

- The current ping implementation uses Windows ping command options.
- Ping results may be affected by firewalls, network filtering and temporary connectivity issues.
- Network health classifications use project-defined packet-loss thresholds.

## Author

Thato J4

GitHub: https://github.com/Thato-J4
