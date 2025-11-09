# Connecting to PostgreSQL Database with pgAdmin

## Connection Details

Based on your Docker setup, use these connection settings:

### Basic Connection Information

- **Host**: `localhost` (or `127.0.0.1`)
- **Port**: `5433` (mapped from container's 5432)
- **Database**: `freelanceDb`
- **Username**: `postgres`
- **Password**: `postgres`

## Step-by-Step pgAdmin Connection

### 1. Open pgAdmin

Launch pgAdmin on your Mac.

### 2. Add New Server

1. Right-click on **Servers** in the left panel
2. Select **Register** → **Server...**

### 3. General Tab

- **Name**: `FreelanceApp DB` (or any name you prefer)

### 4. Connection Tab

Fill in the following:

- **Host name/address**: `localhost`
- **Port**: `5433`
- **Maintenance database**: `freelanceDb`
- **Username**: `postgres`
- **Password**: `postgres`
- ✅ **Save password** (optional, for convenience)

### 5. Advanced Tab (Optional)

- **DB restriction**: `freelanceDb` (to show only this database)

### 6. Save and Connect

Click **Save** and pgAdmin will connect to your database.

## Verify Connection

Once connected, you should see:
- `freelanceDb` database
- Tables: `users`, `tasks`, `messages`
- Other PostgreSQL system databases

## Useful Queries in pgAdmin

### View all tables
```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public';
```

### View all users
```sql
SELECT id, name, balance, tasks_created, tasks_completed, is_verified, rating, create_date
FROM users;
```

### View all tasks
```sql
SELECT id, title, price, category, status, user_id, create_date
FROM tasks
ORDER BY create_date DESC;
```

### View all messages
```sql
SELECT id, sender_id, receiver_id, content, timestamp
FROM messages
ORDER BY timestamp DESC;
```

### Count records
```sql
SELECT 
    (SELECT COUNT(*) FROM users) as users_count,
    (SELECT COUNT(*) FROM tasks) as tasks_count,
    (SELECT COUNT(*) FROM messages) as messages_count;
```

## Alternative: Using psql Command Line

You can also connect directly from terminal:

```bash
# Connect using docker-compose
docker-compose exec db psql -U postgres -d freelanceDb

# Or connect from host (if you have psql installed)
psql -h localhost -p 5433 -U postgres -d freelanceDb
```

Once connected, you can run SQL queries:
```sql
-- List all tables
\dt

-- Describe a table
\d users

-- Query data
SELECT * FROM users;

-- Exit
\q
```

## Troubleshooting

### Connection Refused
- Make sure Docker containers are running: `docker-compose ps`
- Check if port 5433 is available: `lsof -i :5433`

### Authentication Failed
- Verify credentials in `.env` file
- Check docker-compose.yml environment variables

### Cannot Find Database
- The database should be created automatically on first run
- Check logs: `docker-compose logs db`

## Security Note

⚠️ **Important**: The default credentials (`postgres/postgres`) are for development only. 
For production, change the password in your `.env` file and update docker-compose.yml.

