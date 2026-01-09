# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a FastAPI application built with the `nobs` framework - a declarative Python framework for building and deploying cloud-native applications. The project uses local editable dependencies (`nobs` and `htmlkit`) from sibling directories.

## Project Structure

- `goalkeeper/app.py` - Main FastAPI application with lifespan management
- `project.py` - nobs Project definition that wraps the FastAPI app for deployment

## Development Commands

### Package Management
This project uses `uv` as the package manager:
```bash
uv sync                    # Install/sync dependencies
uv add <package>           # Add a new dependency
uv pip install -e .        # Install project in editable mode
```

### Running the Application Locally
The application is managed through the `nobs` CLI:
```bash
nobs up # Run in development mode
```

The FastAPI app can also be run directly:
```bash
nobs up app # only running the app
```

### Deployment
Deploy to cloud environments using nobs:
```bash
nobs deploy --env <environment>
```
- `--env` specifies the environment (dev, test, prod)
- `--no-push` flag skips Docker image push
- `--create-resources` creates infrastructure resources

## Architecture

### nobs Framework Integration

The project follows the nobs pattern where:
1. The FastAPI app is defined in `goalkeeper/app.py`
2. The `project.py` defines the needed workers, infra and settings
3. The `Project` class declaratively configures deployment settings

**Key nobs concepts:**
- `Project` - Top-level container that defines name, components, shared secrets
- `FastAPIApp` - Defines how to configure a `FastAPI` app
- `NetworkApp` - Generic web application component (what `FastAPIApp` compiles to)
- Components are passed as kwargs to `Project` (e.g., `server=FastAPIApp(app)`)

### Adding New Components

To add additional services to the project, use nobs component types in `project.py`:

**FastAPI/Web apps:**
```python
server=FastAPIApp(app, port=8000, min_scale=0, max_scale=1)
```

**Scheduled jobs:**
```python
from nobs import Job
daily_task=Job(
    main_function=my_function,
    arguments=MyArgs(...),
    cron_schedule="0 0 * * *"
)
```

**Message subscribers (NATS):**
```python
from nobs import PubSub
event_stream = PubSub(content_type=MyEvent, subject="events.created")
handler=event_stream.subscriber(process_event)
```

**Queue workers (SQS):**
```python
from nobs import Worker
workers=[Worker(name="task-processor", broker_type="sqs")]
```

**Other services:**
- `StreamlitApp` - Streamlit dashboards
- `MlflowServer` - MLflow tracking server
- `UnleashServer` - Feature toggle service
- `LokiServer` - Logging service

### Configuration & Secrets

- Secrets are managed via Pydantic `BaseSettings` subclasses
- Pass settings classes to components via the `secrets` parameter
- nobs automatically extracts environment variables from settings definitions
- Settings support tags like `ResourceTags.nats_creds_file` for special handling
- Shared secrets across components: use `Project(shared_secrets=[...])`

## Database Management

This project uses `sqlmodel` as the ORM. However, there is a custom defined base class at `goalkeeper/db/models.py` which adds a primary key, created at, and a few conveniance methods. 

Here you can also find a dependency that creates a database session. `SessionDep` which FastAPI will automatically extract and manage.

All tables will be automatically created when starting the fastapi app.
