# Cloud Integrations for MCP Agent Hub

This document outlines the cloud services integrated with the MCP Agent Server, including setup instructions and configuration details.

## Vercel
- **Used for**: FastAPI backend deployment, frontend hosting
- **Link**: https://vercel.com
- **Purpose**: Deploy and host the MCP Agent Server with automatic scaling and global CDN
- **Setup**:
  1. Install Vercel CLI: `npm i -g vercel`
  2. Login: `vercel login`
  3. Deploy: `vercel --prod`
- **Environment Variables**: Set API keys in Vercel dashboard

## Neon Database
- **Used for**: Serverless Postgres (persistent memory, logs, agent data)
- **Link**: https://neon.tech
- **Purpose**: Serverless PostgreSQL database for storing agent memory, conversation logs, and persistent data
- **Connection string**: `postgresql://username:password@ep-xxx.us-east-2.aws.neon.tech/dbname`
- **Features**:
  - Automatic scaling to zero
  - Branching for development/staging
  - Built-in connection pooling
- **Setup**:
  1. Create account at neon.tech
  2. Create new project
  3. Copy connection string to `api_keys.json`

## Supabase
- **Used for**: Auth, Realtime, Storage, Database
- **Link**: https://supabase.com
- **Purpose**: Backend-as-a-Service for authentication, real-time subscriptions, file storage
- **Connection string**: `postgresql://postgres:[password]@db.[project-ref].supabase.co:5432/postgres`
- **Features**:
  - Built-in authentication
  - Real-time subscriptions
  - File storage with CDN
  - Auto-generated APIs
- **Setup**:
  1. Create account at supabase.com
  2. Create new project
  3. Get API keys from project settings
  4. Configure authentication providers

## Configuration

### Environment Variables
For production deployment, use environment variables instead of `api_keys.json`:

```bash
# Vercel
VERCEL_TOKEN=your_vercel_token

# Neon
NEON_DATABASE_URL=postgresql://username:password@ep-xxx.us-east-2.aws.neon.tech/dbname

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
```

### Database Schema
For persistent storage, create these tables:

```sql
-- Memory storage
CREATE TABLE agent_memory (
  id SERIAL PRIMARY KEY,
  agent_id VARCHAR(255),
  content JSONB,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Conversation logs
CREATE TABLE conversation_logs (
  id SERIAL PRIMARY KEY,
  session_id VARCHAR(255),
  message JSONB,
  timestamp TIMESTAMP DEFAULT NOW()
);
```

## Security Notes

⚠️ **IMPORTANT**:
- Never commit API keys to version control
- Use environment variables in production
- Rotate keys regularly
- Enable IP restrictions where possible
- Use least-privilege access principles

## Deployment Checklist

- [ ] Set up Vercel project
- [ ] Configure Neon database
- [ ] Set up Supabase project
- [ ] Add environment variables
- [ ] Test database connections
- [ ] Configure CORS settings
- [ ] Set up monitoring and logging