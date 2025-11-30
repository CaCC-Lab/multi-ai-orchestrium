# Prototyping Feasibility API

This document outlines the implementation of the simple API design for prototyping feasibility testing in the Multi-AI Orchestrium.

## Overview

The Prototyping Feasibility API enables rapid prototyping and feasibility testing for new features and services. It provides endpoints to create, manage, and evaluate experimental prototypes with minimal setup required.

## API Endpoints

### Prototypes

#### Create Prototype
- **POST** `/prototypes/`
- Creates a new prototype for feasibility testing
- Request Body:
```json
{
  "name": "string",
  "description": "string",
  "config": "object"
}
```
- Response: 201 Created with Prototype object

#### Get Prototype
- **GET** `/prototypes/{id}`
- Response: 200 OK with Prototype object

#### List Prototypes
- **GET** `/prototypes`
- Query Parameters: `status`, `limit`, `offset`
- Response: 200 OK with array of Prototype objects

#### Update Prototype
- **PUT** `/prototypes/{id}`
- Request Body: Prototype object with updated fields
- Response: 200 OK with updated Prototype object

#### Delete Prototype
- **DELETE** `/prototypes/{id}`
- Response: 204 No Content (requires ADMIN role)

### Experiments

#### Create Experiment for Prototype
- **POST** `/prototypes/{prototype_id}/experiments`
- Request Body:
```json
{
  "name": "string",
  "parameters": "object"
}
```
- Response: 201 Created with Experiment object

#### Get Experiment
- **GET** `/experiments/{id}`
- Response: 200 OK with Experiment object

#### List Experiments for Prototype
- **GET** `/prototypes/{prototype_id}/experiments`
- Response: 200 OK with array of Experiment objects

#### Update Experiment Status
- **PUT** `/experiments/{id}/status`
- Request Body:
```json
{
  "status": "running | completed | failed"
}
```
- Response: 200 OK with updated Experiment object

### Results

#### Create Result for Experiment
- **POST** `/experiments/{experiment_id}/results`
- Request Body: Result object
- Response: 201 Created with Result object

#### Get Result
- **GET** `/results/{id}`
- Response: 200 OK with Result object

#### List Results for Experiment
- **GET** `/experiments/{experiment_id}/results`
- Response: 200 OK with array of Result objects

#### Get Feasibility Report
- **GET** `/prototypes/{prototype_id}/feasibility-report`
- Response: 200 OK with aggregated feasibility report

## Data Models

### Prototype
```json
{
  "id": "string",
  "name": "string",
  "description": "string",
  "status": "pending | in_progress | completed | failed",
  "created_at": "datetime",
  "updated_at": "datetime",
  "config": "object"
}
```

### Experiment
```json
{
  "id": "string",
  "prototype_id": "string",
  "name": "string",
  "parameters": "object",
  "status": "pending | running | completed | failed",
  "created_at": "datetime",
  "started_at": "datetime",
  "completed_at": "datetime"
}
```

### Result
```json
{
  "id": "string",
  "experiment_id": "string",
  "metrics": {
    "performance": "object",
    "accuracy": "object",
    "resource_usage": "object"
  },
  "feasibility_score": "float",
  "notes": "string",
  "created_at": "datetime"
}
```

## Authentication

The API uses JWT token authentication via header:
```
Authorization: Bearer {jwt_token}
```

## Usage Example

```python
import requests

# Register and login to get a token
response = requests.post("http://localhost:8000/register", json={
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepassword"
})

response = requests.post("http://localhost:8000/login", json={
    "username": "testuser",
    "password": "securepassword"
})
token = response.json()["access_token"]

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# Create a prototype
prototype_data = {
    "name": "New Feature Prototype",
    "description": "Testing feasibility of new feature",
    "config": {"param1": "value1"}
}

response = requests.post("http://localhost:8000/prototypes/", 
                        json=prototype_data, headers=headers)
prototype = response.json()

# Create an experiment for the prototype
experiment_data = {
    "name": "Test Experiment",
    "parameters": {"test_var": "test_value"}
}

response = requests.post(f"http://localhost:8000/prototypes/{prototype['id']}/experiments",
                        json=experiment_data, headers=headers)
experiment = response.json()

# Create a result for the experiment
result_data = {
    "metrics": {
        "performance": {"latency": 0.5, "throughput": 100}
    },
    "feasibility_score": 0.85,
    "notes": "Initial tests show promising results"
}

response = requests.post(f"http://localhost:8000/experiments/{experiment['id']}/results",
                        json=result_data, headers=headers)
result = response.json()

# Get the feasibility report
response = requests.get(f"http://localhost:8000/prototypes/{prototype['id']}/feasibility-report",
                       headers=headers)
report = response.json()
print(f"Feasibility score: {report['overall_feasibility_score']}")
```

## Implementation Details

- Uses in-memory storage for prototyping (would use database in production)
- Follows RESTful API principles
- Supports filtering, pagination, and sorting where appropriate
- All endpoints require authentication except health/root endpoints