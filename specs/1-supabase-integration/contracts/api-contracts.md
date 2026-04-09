# API Contracts: Supabase Database Integration

## Authentication Service Contract

### Login Endpoint
```
POST /auth/login
```

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (Success)**:
```json
{
  "status": "success",
  "data": {
    "session": {
      "access_token": "jwt_access_token",
      "refresh_token": "jwt_refresh_token",
      "user": {
        "id": "user-uuid",
        "email": "user@example.com",
        "created_at": "2026-04-05T10:00:00Z"
      }
    }
  }
}
```

**Response (Error)**:
```json
{
  "status": "error",
  "message": "Invalid credentials"
}
```

## Data Service Contract

### Get User Data
```
GET /data/{data_type}
```

**Path Parameters**:
- `data_type`: Type of data to retrieve (e.g., "transactions", "notes")

**Headers**:
- `Authorization`: Bearer {access_token}

**Response (Success)**:
```json
{
  "status": "success",
  "data": [
    {
      "id": "data-item-uuid",
      "type": "transaction",
      "content": {
        "amount": 100,
        "category": "food",
        "date": "2026-04-05"
      },
      "created_at": "2026-04-05T10:00:00Z",
      "updated_at": "2026-04-05T10:00:00Z"
    }
  ]
}
```

### Create Data Item
```
POST /data/{data_type}
```

**Path Parameters**:
- `data_type`: Type of data to create

**Headers**:
- `Authorization`: Bearer {access_token}

**Request Body**:
```json
{
  "content": {
    "amount": 100,
    "category": "food",
    "date": "2026-04-05"
  }
}
```

**Response (Success)**:
```json
{
  "status": "success",
  "data": {
    "id": "new-data-item-uuid",
    "type": "transaction",
    "content": {
      "amount": 100,
      "category": "food",
      "date": "2026-04-05"
    },
    "created_at": "2026-04-05T10:00:00Z",
    "updated_at": "2026-04-05T10:00:00Z"
  }
}
```

### Update Data Item
```
PUT /data/{data_type}/{item_id}
```

**Path Parameters**:
- `data_type`: Type of data to update
- `item_id`: ID of the data item to update

**Headers**:
- `Authorization`: Bearer {access_token}

**Request Body**:
```json
{
  "content": {
    "amount": 150,
    "category": "food",
    "date": "2026-04-05"
  }
}
```

**Response (Success)**:
```json
{
  "status": "success",
  "data": {
    "id": "existing-data-item-uuid",
    "type": "transaction",
    "content": {
      "amount": 150,
      "category": "food",
      "date": "2026-04-05"
    },
    "created_at": "2026-04-05T10:00:00Z",
    "updated_at": "2026-04-05T11:00:00Z"
  }
}
```

### Delete Data Item
```
DELETE /data/{data_type}/{item_id}
```

**Path Parameters**:
- `data_type`: Type of data to delete
- `item_id`: ID of the data item to delete

**Headers**:
- `Authorization`: Bearer {access_token}

**Response (Success)**:
```json
{
  "status": "success",
  "message": "Data item deleted successfully"
}
```

## Sync Service Contract

### Get Sync Status
```
GET /sync/status
```

**Headers**:
- `Authorization`: Bearer {access_token}

**Response**:
```json
{
  "status": "success",
  "data": {
    "pending_operations": 3,
    "last_sync_time": "2026-04-05T09:30:00Z",
    "is_online": true
  }
}
```

### Execute Sync
```
POST /sync/execute
```

**Headers**:
- `Authorization`: Bearer {access_token}

**Response**:
```json
{
  "status": "success",
  "data": {
    "operations_processed": 3,
    "successful_operations": 3,
    "failed_operations": 0,
    "sync_time": "2026-04-05T10:00:00Z"
  }
}
```