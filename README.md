# Limiter

A Windows desktop application for managing tasks, schedules, reminders, and blocking distracting websites or applications.

## Download

[**Download the latest version of Limiter (Windows)**](https://github.com/NeitTien/todo-tracker-app/releases/tag/v1.0.1)

[**View all the release versions here**](https://github.com/NeitTien/todo-tracker-app/releases)

## Requirements

- Windows 10/11

## Installation

### Option 1: Run the Executable

1. Download the latest release.
2. Extract the downloaded files if necessary.
3. Run the `.exe` file.

No Python installation is required.

### Option 2: Run from Source

Requires Python 3 with Tkinter.

1. Clone or download this repository.
2. Install the required dependencies:

   ```bash
   py -m pip install -r requirements.txt
   ```

3. Run the application:

   ```bash
   py main.py
   ```

## Features

### Calendar

- Add and manage tasks on specific dates.
- View and navigate between months.
- Navigate to previous and upcoming months.

### Dashboard

- Display calendar tasks in a vertical layout.
- Only displays tasks with deadlines within 30 days of the current date.

### Task Management

- Add tasks by selecting a date and entering a task description.
- Press Enter or click the Add button to create a task.
- Assign difficulty levels to tasks.
- Sort tasks by difficulty.
- Customize the reminder system through Settings.

### Blocker

- Block access to selected websites and applications.
- Website blocking modifies the Windows `hosts` file and requires administrator privileges.
- Application blocking does not require administrator privileges under normal circumstances.
- Blocking can be disabled through the application.

## Development

To run the application from source:

```bash
py main.py
```

To run with administrator privileges (required for website blocking):

1. Open Command Prompt or PowerShell as administrator.
2. Navigate to the project directory.
3. Execute:

   ```bash
   py main.py
   ```

## License
This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.
