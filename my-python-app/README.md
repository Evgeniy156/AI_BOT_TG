# My Python App

This project is a Python application that utilizes the Telegram Bot API to handle incoming messages and perform various tasks. 

## Project Structure

```
my-python-app
├── src
│   └── main.py
├── requirements.txt
├── Dockerfile
└── README.md
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd my-python-app
   ```

2. **Install dependencies:**
   You can install the required dependencies using pip. Make sure you have Python 3.11 installed.
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Variables:**
   Create a `.env` file in the root directory and add your environment variables as needed.

## Usage

To run the application, execute the following command:
```bash
python src/main.py
```

## Docker

To build and run the application using Docker, follow these steps:

1. **Build the Docker image:**
   ```bash
   docker build -t my-python-app .
   ```

2. **Run the Docker container:**
   ```bash
   docker run -d my-python-app
   ```

## Contributing

Feel free to submit issues or pull requests for any improvements or bug fixes.

## License

This project is licensed under the MIT License.