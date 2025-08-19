# Work Notes Manager

A Flask web application for managing work notes with SQLite database and search functionality.

## Features

- Create, read, update, and delete notes
- Search notes by title or content
- Filter notes by category
- Responsive web interface with Tailwind CSS
- RESTful API for note management
- SQLite database for data persistence

## Prerequisites

- Python 3.6 or higher
- pip (Python package installer)

## Installation

1. Clone or download this repository
2. Navigate to the project directory:
   ```
   cd work_notes_app
   ```
3. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   ```
   On Windows:
   ```
   venv\Scripts\activate
   ```
   On macOS/Linux:
   ```
   source venv/bin/activate
   ```
4. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Run the Flask application:
   ```
   python app.py
   ```
2. Open your web browser and go to `http://127.0.0.1:5003`
3. Start managing your work notes!

## Access from Other Computers

To access the application from other computers on your local network:

1. Find your computer's IP address:
   - On Windows: Open Command Prompt and run `ipconfig`
   - On macOS/Linux: Open Terminal and run `ifconfig` or `ip addr`

2. Other computers on the same network can access the application using:
   ```
   http://YOUR_IP_ADDRESS:5003
   ```
   For example, if your IP address is `192.168.1.100`, they would go to `http://192.168.1.100:5003`

**Note:** Make sure your firewall allows connections on port 5003.

## API Endpoints

- `GET /` - Main page
- `GET /api/notes` - Retrieve all notes (with optional search and category filters)
- `POST /api/notes` - Add new note
- `PUT /api/notes/<id>` - Update existing note
- `DELETE /api/notes/<id>` - Delete note
- `GET /api/categories` - Retrieve all unique categories

## Search Functionality

- Search by title or content using the search bar
- Filter by category using the category dropdown
- Clear all filters with the clear button

## Database

The application uses SQLite for data storage. The database file (`notes.db`) will be automatically created when you run the application for the first time.

## Project Structure

```
work_notes_app/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── notes.db            # SQLite database (created automatically)
├── templates/
│   └── index.html      # Main HTML template
└── static/             # Static files (CSS, JS, images)
```

## License

This project is open source and available under the MIT License.