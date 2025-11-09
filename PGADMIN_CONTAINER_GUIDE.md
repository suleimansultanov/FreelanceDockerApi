# pgAdmin in Docker Container - Setup Guide

## Overview

pgAdmin is now running inside a Docker container alongside your PostgreSQL database. This allows you to manage your database through a web interface.

## Quick Start

### 1. Start pgAdmin Container

```bash
# Start all services (including pgAdmin)
docker-compose up -d

# Or start just pgAdmin if other services are already running
docker-compose up -d pgadmin
```

### 2. Access pgAdmin Web Interface

Open your browser and navigate to:
```
http://localhost:5050
```

### 3. Login to pgAdmin

**Default Credentials:**
- **Email**: `admin@admin.com`
- **Password**: `admin`

⚠️ **Security Note**: Change these credentials in production!

## Configuring pgAdmin Connection to PostgreSQL

### Step 1: Add Server

1. Once logged in, right-click on **Servers** in the left sidebar
2. Select **Register** → **Server...**

### Step 2: General Tab

- **Name**: `FreelanceApp Database` (or any name you prefer)

### Step 3: Connection Tab

**Important**: Use the container name `db` as the host, not `localhost`!

- **Host name/address**: `db` (this is the PostgreSQL container name)
- **Port**: `5432` (internal container port, not 5433)
- **Maintenance database**: `freelanceDb`
- **Username**: `postgres` (from your .env file)
- **Password**: `postgres` (from your .env file)
- ✅ **Save password** (optional)

### Step 4: Advanced Tab (Optional)

- **DB restriction**: `freelanceDb` (to show only this database)

### Step 5: Save and Connect

Click **Save** and pgAdmin will connect to your PostgreSQL database.

## Customizing pgAdmin Credentials

To change the default pgAdmin login credentials, add these to your `.env` file:

```env
PGADMIN_EMAIL=your-email@example.com
PGADMIN_PASSWORD=your-secure-password
```

Then restart the pgAdmin container:
```bash
docker-compose up -d pgadmin
```

## Useful pgAdmin Features

### View Tables

1. Expand: **Servers** → **FreelanceApp Database** → **Databases** → **freelanceDb** → **Schemas** → **public** → **Tables**
2. Right-click on any table → **View/Edit Data** → **All Rows**

### Run SQL Queries

1. Right-click on **freelanceDb** database
2. Select **Query Tool**
3. Write your SQL query
4. Click the execute button (▶) or press F5

### Example Queries

```sql
-- View all users
SELECT * FROM users;

-- View all tasks
SELECT * FROM tasks ORDER BY create_date DESC;

-- View all messages
SELECT * FROM messages ORDER BY timestamp DESC;

-- Count records
SELECT 
    (SELECT COUNT(*) FROM users) as users_count,
    (SELECT COUNT(*) FROM tasks) as tasks_count,
    (SELECT COUNT(*) FROM messages) as messages_count;
```

## Managing Containers

### Check pgAdmin Status

```bash
docker-compose ps pgadmin
```

### View pgAdmin Logs

```bash
docker-compose logs pgadmin
```

### Restart pgAdmin

```bash
docker-compose restart pgadmin
```

### Stop pgAdmin

```bash
docker-compose stop pgadmin
```

### Remove pgAdmin (keeps data)

```bash
docker-compose stop pgadmin
docker-compose rm pgadmin
```

### Remove pgAdmin and Data

```bash
docker-compose down -v pgadmin
```

## Troubleshooting

### Cannot Connect to Database

**Problem**: pgAdmin can't connect to PostgreSQL

**Solution**: 
- Make sure both containers are on the same network (`app-network`)
- Use `db` as the hostname (not `localhost`)
- Use port `5432` (internal port, not `5433`)
- Check that the PostgreSQL container is running: `docker-compose ps db`

### pgAdmin Login Fails

**Problem**: Cannot login to pgAdmin

**Solution**:
- Default credentials are `admin@admin.com` / `admin`
- Check logs: `docker-compose logs pgadmin`
- Reset by removing pgAdmin volume: `docker volume rm freelanceappapi_pgadmin_data`

### Port 5050 Already in Use

**Problem**: Port 5050 is already occupied

**Solution**: Change the port in `docker-compose.yml`:
```yaml
pgadmin:
  ports:
    - "8080:80"  # Change 5050 to any available port
```

## Access from Different Machines

If you want to access pgAdmin from other machines on your network:

1. Find your Mac's IP address:
   ```bash
   ifconfig | grep "inet " | grep -v 127.0.0.1
   ```

2. Access from another machine:
   ```
   http://YOUR_MAC_IP:5050
   ```

⚠️ **Security Warning**: This exposes pgAdmin to your network. Only do this on trusted networks!

## Persistent Storage

pgAdmin settings and server configurations are stored in a Docker volume (`pgadmin_data`), so they persist even if you remove and recreate the container.

## Comparison: Container vs Desktop pgAdmin

| Feature | Container pgAdmin | Desktop pgAdmin |
|---------|------------------|-----------------|
| Access | Web browser | Desktop app |
| Setup | Automatic with Docker | Manual installation |
| Updates | Container image update | App update |
| Portability | Works on any machine | OS-specific |
| Resource Usage | Shared with containers | Separate process |

## Summary

✅ pgAdmin is now running at: `http://localhost:5050`
✅ Default login: `admin@admin.com` / `admin`
✅ Connect to database using host: `db` (not `localhost`)
✅ Database port: `5432` (internal, not 5433)
✅ All configurations persist in Docker volume

Happy database managing! 🎉

