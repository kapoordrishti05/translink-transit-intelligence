# TransLink Transit Intelligence Dashboard

**Individual Continuation Project · INFO 4190 · Kwantlen Polytechnic University**

A GTFS-based transit intelligence dashboard that analyzes scheduled TransLink service and presents route, stop, frequency, headway, and peak/off-peak service information through an interactive web application.

## 1. Project Overview

The TransLink Transit Intelligence Dashboard processes scheduled transit data from TransLink's General Transit Feed Specification (GTFS) dataset. It allows users to select a route, direction, stop, day, and time range to examine scheduled service frequency and headway patterns.

The project combines PostgreSQL database storage, Python data processing, a Flask REST API, and an interactive JavaScript dashboard.

The primary demonstration route is **Route 401 — Brighouse Station/One Road**.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend processing and GTFS data handling |
| Flask | REST API and web application |
| Pandas | Data loading and processing |
| PostgreSQL | GTFS data storage |
| psycopg2 | Python-to-PostgreSQL connection |
| python-dotenv | Environment variable management |
| HTML | Dashboard structure |
| CSS | Dashboard styling and responsive layout |
| JavaScript | User interactions and analysis |
| Chart.js | Data visualization |
| Git and GitHub | Version control and project hosting |
| GitHub Actions | Scheduled GTFS update automation |
| Gunicorn | Production application server |

Python dependencies are listed in `requirements.txt`.

## 3. System Architecture

The system follows this data-processing workflow:

```text
TransLink Static GTFS Feed
          |
          v
GitHub Actions Scheduled Workflow
          |
          v
GTFS Download and Validation
          |
          v
Python GTFS Importer
          |
          v
PostgreSQL Database
          |
          v
Flask REST API
          |
          v
JavaScript Frontend
          |
          v
Frequency, Headway and Service Analysis
          |
          v
Dashboard Visualizations
```

The automated update process checks the latest GTFS feed and uses a SHA-256 hash to identify whether the feed has changed.

When a new feed is detected, the importer loads the data into PostgreSQL. If the feed is unchanged, the database import is skipped.

The Flask backend retrieves information from PostgreSQL and provides it to the frontend through REST API endpoints. JavaScript processes and displays the results.

## 4. Dashboard Features

Users can select:

- Transit mode
- Route
- Direction
- Stop
- Day of the week
- Optional specific service date
- Start time
- End time

The dashboard provides:

- Scheduled departure count
- Average headway
- Median headway
- Shortest gap between departures
- Longest gap between departures
- Individual departure times
- Individual headway intervals
- Long service-gap warnings
- Service intensity in buses per hour
- Peak and off-peak service-period summaries
- Route information, including stop and trip counts

The dashboard also displays the GTFS feed version and service period, along with a scheduled-service disclaimer.

## 5. Peak and Off-Peak Analysis

The dashboard categorizes scheduled departures into five service periods:

1. **Early Morning:** Before 7:00 AM
2. **Morning Peak:** 7:00 AM–9:00 AM
3. **Midday Off-Peak:** 9:00 AM–3:00 PM
4. **Evening Peak:** 3:00 PM–6:00 PM
5. **Evening Off-Peak:** 6:00 PM onward

For each period, the dashboard calculates:

- Number of scheduled departures
- Average headway
- Service intensity in buses per hour

The service-period analysis uses full-day departure data returned by the backend. It is therefore separate from the selected time-range summary.

## 6. Database Design

The PostgreSQL database stores the GTFS information in six main tables:

| Table | Purpose |
|---|---|
| `routes` | Route identifiers, names and transit types |
| `trips` | Trips associated with routes and service IDs |
| `stops` | Stop names, identifiers and location information |
| `stop_times` | Scheduled arrival and departure times |
| `calendar` | Regular weekly service schedules |
| `calendar_dates` | Service exceptions for specific dates |

The `stop_times` table contains approximately **1.85 million records**.

GTFS time values are handled with support for times beyond `24:00:00`, which can represent service continuing after midnight.

Database credentials are configured through environment variables rather than being hardcoded in the application.

## 7. Flask REST API

The Flask backend provides endpoints for route, direction, stop, summary, feed-information and frequency data.

Main endpoints include:

```text
GET /api/feed-info

GET /api/routes

GET /api/routes/<route>/directions

GET /api/routes/<route>/stops?direction=<direction>

GET /api/routes/<route>/summary

GET /api/routes/<route>/frequency

GET /api/stops/<stop_id>
```

The frequency endpoint receives the selected stop, day, direction, mode, time range and optional service date. It retrieves the relevant scheduled departures from PostgreSQL and returns the analysis data as JSON.

The frontend uses these API responses to display the selected route's results.

## 8. GTFS Update Automation

The project includes a GitHub Actions workflow named **Weekly TransLink GTFS Update**.

The workflow is configured to:

1. Run automatically every Sunday.
2. Allow manual execution through GitHub Actions.
3. Check out the project repository.
4. Restore the previous GTFS feed hash cache.
5. Set up Python 3.11.
6. Install dependencies from `requirements.txt`.
7. Run `backend.update_gtfs`.
8. Save the updated feed hash after a successful run.

The update script checks whether the downloaded GTFS feed has changed. If a new feed is available, it triggers the importer to update PostgreSQL.

A GitHub Actions execution was verified successfully: workflow run #3 completed with a successful status in 48 seconds.

## 9. Demonstration Results

The following examples were obtained from the dashboard during Route 401 testing.

### Example A: Direction 0 — Morning

**Configuration**

- Route: 401 — Brighouse Station/One Road
- Direction: 0 — 401 Brighouse Station
- Stop: Steveston Exchange @ Bay 2
- Day: Monday
- Time range: 7:00 AM–9:00 AM

**Results**

| Metric | Result |
|---|---:|
| Scheduled departures | 8 |
| Average headway | 14.57 minutes |
| Median headway | 15 minutes |
| Shortest gap | 10 minutes |
| Longest gap | 17 minutes |

### Example B: Direction 1 — Morning

**Configuration**

- Route: 401
- Direction: 1 — 401 One Road
- Stop: Southbound Buswell St @ Cook Rd
- Day: Monday
- Time range: 7:00 AM–9:00 AM

**Results**

| Metric | Result |
|---|---:|
| Scheduled departures | 8 |
| Average headway | 15.29 minutes |
| Median headway | 15 minutes |
| Shortest gap | 14 minutes |
| Longest gap | 17 minutes |

### Example C: Direction 1 — Evening

**Configuration**

- Route: 401
- Direction: 1 — 401 One Road
- Stop: Southbound Buswell St @ Cook Rd
- Day: Monday
- Time range: 5:00 PM–7:00 PM

**Results**

| Metric | Result |
|---|---:|
| Scheduled departures | 8 |
| Average headway | 15.29 minutes |
| Median headway | 15 minutes |
| Shortest gap | 15 minutes |
| Longest gap | 16 minutes |

The morning and evening examples for Direction 1 show the same average scheduled headway at the selected stop. The evening intervals in this example are slightly more consistent.

These are scheduled-service examples, not measurements of actual vehicle performance.

## 10. Testing and Validation

The dashboard has been exercised using Route 401, including morning and evening time ranges and both directions.

The demonstrated calculations include:

- Counting scheduled departures within a selected time range.
- Calculating average and median headways.
- Identifying shortest and longest departure intervals.
- Displaying departure times and individual intervals.
- Analyzing service periods using full-day departure data.
- Displaying scheduled-service information and feed details.

Additional edge cases to validate and document include:

- A time range with no scheduled departures.
- A time range with only one scheduled departure.
- Multiple departures with different headway intervals.
- A long interval between scheduled departures.
- Invalid or incomplete user selections.

Only test cases that have been executed and verified should be reported as successfully passed.

## 11. Data Source and Current Feed

The project uses TransLink Open Data's static GTFS scheduled transit feed.

**Current dashboard feed information**

| Field | Value |
|---|---|
| Feed version | `26SEP_20261120` |
| Service period start | September 7, 2026 |
| Service period end | January 3, 2027 |
| Data type | Static scheduled GTFS |

The dashboard displays the feed version and service period so users can understand which schedule dataset is being analyzed.

## 12. Data Limitations

This project analyzes scheduled GTFS information. It does not provide:

- Real-time vehicle locations
- Real-time delays
- Actual vehicle arrival performance
- Ridership information
- Passenger demand
- Passenger crowding

The results represent planned scheduled service rather than real-time transit conditions.

## 13. Project Structure

```text
translink-transit-intelligence/
│
├── .github/
│   └── workflows/
│       └── update-gtfs.yml
│
├── Design Docs/
│
├── Tests_Run_on_Data/
│
├── backend/
│   ├── app.py
│   ├── db.py
│   ├── gtfs_processor.py
│   ├── gtfs_importer.py
│   ├── postgres_processor.py
│   ├── update_gtfs.py
│   └── test_gtfs.py
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
│
├── .gitignore
├── README.md
└── requirements.txt
```

## 14. Running the Project Locally

### Prerequisites

- Python installed
- PostgreSQL installed and running
- Project database and GTFS tables configured
- Required environment variables configured

### Install dependencies

From the project root directory:

```cmd
py -m pip install -r requirements.txt
```

### Configure database access

The backend supports a `DATABASE_URL` environment variable. Alternatively, it can use individual database settings:

```text
DB_HOST
DB_PORT
DB_NAME
DB_USER
DB_PASSWORD
```

Keep database credentials private and do not commit `.env` files or database passwords to GitHub.

### Start the Flask application

From the project root directory:

```cmd
py backend\app.py
```

Open the dashboard in a browser:

```text
http://127.0.0.1:5000
```

The PostgreSQL database must be accessible before using the dashboard.

## 15. Project Status

The project includes the following implemented components:

- GTFS data download and validation
- PostgreSQL database integration
- Python GTFS processing
- Automated GTFS import workflow
- Flask REST API
- Interactive JavaScript dashboard
- Route, direction and stop selection
- Frequency and headway calculations
- Peak and off-peak service analysis
- Long service-gap detection
- Chart.js visualization
- GitHub version control

The dashboard is mainly prepared for demonstration and technical evaluation. Testing claims and final documentation should reflect the actual executed results.
