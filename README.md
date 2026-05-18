## Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=postgres://postgres:postgres@db:5432/travel_planner

POSTGRES_DB=travel_planner
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

DB_HOST=db
DB_PORT=5432
DB_NAME=travel_planner
DB_USER=postgres
DB_PASSWORD=postgres

ARTIC_BASE_URL=https://api.artic.edu/api/v1
CACHE_TIMEOUT_SECONDS=3600
```


## Build with Docker
```docker compose up --build -d```

## Run migrations
```docker compose exec web python manage.py migrate```

## Create superuser
Set username, email (optional) and password
```docker compose exec web python manage.py createsuperuser```

## Authentication
This API uses Basic Auth, so in Postman you should ```Authorization → Basic Auth```
And set credentials for user created in previous step.
Without authentication, API endpoints return 401 Unauthorized.


## Example request

### Create project
```POST /api/projects/```
```
{
  "name": "First Trip",
  "description": "Places I want to visit",
  "start_date": "2026-06-01",
}
```

### Create project with places
```POST /api/projects/```
```
{
  "name": "Trip with places",
  "description": "Places I want to visit",
  "start_date": "2026-06-01",
  "places": [33508]
}
```

### Add place to existing project
```POST /api/projects/1/places/```
```
{
  "external_id": 33519
}
```


### Mark Place as Visited
```PATCH /api/projects/1/places/1/```
```
{
  "is_visited": true
}
```


## Pagination and Filtering

Project listing supports pagination, search, filtering and ordering.

Examples
```GET /api/projects/?page=1
GET /api/projects/?is_completed=false
GET /api/projects/?search=trip
GET /api/projects/?ordering=-created_at
```


Project places listing also supports pagination, search, filtering and ordering.
Examples
```
GET /api/projects/1/places/?page=1
GET /api/projects/1/places/?is_visited=true
GET /api/projects/1/places/?search=museum
GET /api/projects/1/places/?ordering=title
```


## Bonus Features

Implemented bonus features:

- Docker setup with Docker Compose
- Basic Authentication using Django REST Framework
- Pagination and filtering for listing endpoints
- Caching for Art Institute of Chicago API responses


## Postman Collection

[Open Postman Collection](https://www.postman.com/workspace/My-Workspace~779f85cc-4bd3-40f5-8365-2c6fb519990c/collection/37122142-f5433833-25c9-48a0-917e-b7a8a81f9398?action=share&creator=37122142)