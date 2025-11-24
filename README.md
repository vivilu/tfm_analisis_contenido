# YTResume

A project to summarize YouTube videos using Streamlit.

## Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/yourusername/ytresume.git
   cd ytresume
   ```

2. **Create and activate a virtual environment (optional but recommended):**

   Using `venv`:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   Or using `conda`:

   ```bash
   conda create -n ytresume python=3.10
   conda activate ytresume
   ```

3. **Install requirements:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Copy `.env.sample` to `.env`, then modify `LLAMA_API_URL` based on llama url**

5. **Add access key and read from `keys.csv`**
   ```
   python keys.py add
   ```

## Running the Streamlit App

Start the Streamlit app:

```bash
streamlit run app.py
```

## Llama container required

`llama/docker-compose.yml` is required to define and configure the multi-container Docker application for the Llama project. It specifies the services, networks, and volumes needed to run the Llama application stack.

### Running Docker Compose

To start the services defined in `llama/docker-compose.yml`, run the following command from the `llama` directory:

```bash
cd llama
docker compose up
```

This will build and launch all containers in the background. To stop the services, use:

```bash
docker compose down
```

`llama/demo.py` provides example code demonstrating how to interact with the Llama service. You can use this script to test the containerized Llama API or as a starting point for your own integrations. Make sure the Docker containers are running before executing the demo script:

```bash
python demo.py
```

# KEYS MANAGEMENT

## Usage

This module provides command-line interface for managing API keys or authentication keys with the following operations:

- **add**: Add a new key with an optional comment
- **ban**: Ban/disable an existing key with an optional reason
- **unban**: Unban/re-enable a previously banned key with an optional comment
- **list**: Display all existing keys and their status

### Command Syntax

```bash
python keys.py add [comment]
python keys.py ban <key> [reason]
python keys.py unban <key> [comment]
python keys.py list
```
