# MCP Agent Hub: Deploying to Vercel

## 1. Prepare Your FastAPI App

- Entry point must be `main.py` with an `app` object.
- Agents are in the `agents/` folder.
- All dependencies listed in `requirements.txt`.

## 2. Vercel Configuration

The `vercel.json` file in your root directory contains:

```json
{
  "builds": [
    { "src": "main.py", "use": "@vercel/python" }
  ],
  "routes": [
    { "src": "/(.*)", "dest": "main.py" }
  ],
  "env": {
    "PYTHON_VERSION": "3.11"
  },
  "functions": {
    "main.py": {
      "maxDuration": 30
    }
  }
}
```

## 3. Environment Variables

Set your API keys in Vercel dashboard under **Environment Variables**:

### Required API Keys:
- `GROQ_API_KEY` - For GROQ LLM and STT services
- `ELEVENLABS_API_KEY` - For ElevenLabs TTS and voice cloning
- `PLAYAI_API_KEY` - For PlayAI TTS and voice cloning
- `OPENAI_API_KEY` - For OpenAI Whisper STT and GPT translation
- `DEEPL_API_KEY` - For DeepL translation services

### Database Connections:
- `NEON_CONNECTION_STRING` - For Neon PostgreSQL database
- `SUPABASE_URL` - For Supabase services
- `SUPABASE_KEY` - For Supabase authentication

### Optional:
- `SUPABASE_SERVICE_ROLE_KEY` - For admin operations

## 4. Deploy Steps

1. **Commit and push your repo to GitHub**:
   ```bash
   git add .
   git commit -m "Add MCP Agent Hub with voice processing"
   git push origin main
   ```

2. **Import in Vercel dashboard**:
   - Go to [vercel.com](https://vercel.com)
   - Click "New Project"
   - Import your GitHub repository
   - Vercel will auto-detect the FastAPI app

3. **Configure Environment Variables**:
   - In project settings, add all API keys listed above
   - Make sure to use the exact variable names

4. **Deploy**:
   - Click "Deploy"
   - Vercel will build and deploy your app
   - You'll get a live URL like `https://your-app.vercel.app`

## 5. Post-Deployment Testing

### Test Endpoints:
- `GET /` - Health check
- `GET /docs` - FastAPI documentation
- `GET /stt/health` - Speech-to-Text agent
- `GET /tts/health` - Text-to-Speech agent
- `GET /translate/health` - Translation agent
- `GET /voice/health` - Voice cloning agent

### Test Voice Processing Pipeline:
1. **STT**: Upload audio → `/stt/transcribe`
2. **Translation**: Translate text → `/translate/text`
3. **TTS**: Generate speech → `/tts/speak`
4. **Voice Clone**: Clone voice → `/voice/clone`

## 6. Tips for Production

### Performance:
- Use Vercel's serverless functions for agents needing extra scaling
- Consider caching for frequently used translations
- Optimize audio file handling for large uploads

### Storage:
- For persistent storage, connect to Neon or Supabase
- Add connection strings in Vercel environment variables
- Use Supabase Storage for audio file uploads

### Monitoring:
- Enable Vercel Analytics for performance monitoring
- Set up error tracking with Sentry (optional)
- Monitor API usage and rate limits

### Security:
- Never commit API keys to your repository
- Use environment variables for all sensitive data
- Consider implementing API rate limiting
- Add CORS configuration if needed for frontend access

## 7. Scaling Considerations

### Serverless Limitations:
- 30-second timeout for Vercel functions
- 50MB deployment size limit
- Consider chunking large audio files

### Database Scaling:
- Neon: Automatic scaling, connection pooling
- Supabase: Built-in scaling, real-time features

### API Rate Limits:
- ElevenLabs: Monitor character usage
- OpenAI: Track token consumption
- GROQ: Fast inference, check quotas
- DeepL: Character-based pricing

## 8. Troubleshooting

### Common Issues:
1. **Build Failures**: Check `requirements.txt` for correct versions
2. **API Errors**: Verify environment variables are set correctly
3. **Timeout Issues**: Optimize audio processing or use async operations
4. **Import Errors**: Ensure all dependencies are listed

### Debug Commands:
```bash
# Local testing
python -m uvicorn main:app --reload

# Check environment variables
vercel env ls

# View deployment logs
vercel logs
```

## 9. Next Steps After Deployment

1. **Frontend Integration**: Build a web interface to interact with agents
2. **Mobile App**: Create mobile apps using the API endpoints
3. **Webhooks**: Set up webhooks for real-time processing
4. **Analytics**: Implement usage tracking and analytics
5. **Custom Domains**: Add your custom domain in Vercel settings

---

**Your MCP Agent Hub is now ready for production! 🚀**

Access your deployed API at: `https://your-project.vercel.app/docs`